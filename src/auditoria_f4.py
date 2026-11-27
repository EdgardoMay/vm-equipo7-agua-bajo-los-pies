"""Comprobaciones del paquete con biblioteca estándar, sin acceso al laboratorio."""
import csv
import fnmatch
import hashlib
import math
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

REPO = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def tabla(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f,strict=True))


def ignorado(ruta):
    """Interpreta las reglas sencillas del .gitignore del proyecto, en orden."""
    ruta=Path(ruta).as_posix()
    if '.git' in ruta.split('/'):
        return True
    estado=False
    for original in (REPO/'.gitignore').read_text().splitlines():
        if not original or original.startswith('#'):
            continue
        negar=original.startswith('!')
        patron=original[1:] if negar else original
        anclado=patron.startswith('/')
        patron=patron.lstrip('/')
        directorio=patron.endswith('/')
        patron=patron.rstrip('/')
        partes=ruta.split('/')
        if anclado or '/' in patron:
            coincide=fnmatch.fnmatchcase(ruta,patron) or (directorio and ruta.startswith(patron+'/'))
        else:
            coincide=any(fnmatch.fnmatchcase(p,patron) for p in (partes[:-1] if directorio else partes))
        if coincide:
            estado=not negar
    return estado


def archivos():
    return sorted(p for p in REPO.rglob('*') if p.is_file() and not ignorado(p.relative_to(REPO)))


def cifras():
    c1,c2,c3=[tabla(REPO/f'booklet/datos/escena-{n}.csv') for n in (1,2,3)]
    f=next(r for r in c1 if r['codigo_territorial']=='31' and r['destino_drenaje']=='fosa_tanque_septico')
    p=max((r for r in c3 if r['indicador']=='pozos_con_lectura'),key=lambda r:int(r['anio']))
    if 'lectura_disponible' in c2[0]:
        segunda=100*sum(r['lectura_disponible']=='si' for r in c2)/len(c2)
    else:
        z=next(r for r in c2 if r['clase_original']=='ZU')
        segunda=100*float(z['area_km2'])/float(z['area_ambito_km2'])
    return [100*int(f['viviendas'])/int(f['viviendas_total']),segunda,100*float(p['valor'])/int(p['universo_pozos'])]


class Referencias(HTMLParser):
    def __init__(self):
        super().__init__()
        self.recursos=[]
        self.lang=None

    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='html':self.lang=a.get('lang')
        if tag in ('script','img','link'):
            for k in ('src','href'):
                if k in a:self.recursos.append(a[k])
        if 'data-csv' in a:self.recursos.append(a['data-csv'])


def dependencias():
    resultado=[]
    for carpeta in ('booklet','visor_lidar'):
        for p in sorted((REPO/carpeta).rglob('*')):
            if p.suffix=='.html':
                parser=Referencias();parser.feed(p.read_text())
                assert parser.lang=='es',p.name
                rutas=parser.recursos
            elif p.suffix=='.css':
                rutas=re.findall(r'url\([\'"]?([^\)\'"\s]+)',p.read_text())
            elif p.suffix=='.js' and p.name!='d3-7.9.0.min.js':
                rutas=re.findall(r'(?:from\s*|fetch\(\s*)[\'"]([^\'"]+)[\'"]',p.read_text())
            else:
                continue
            for ruta in rutas:
                u=urlsplit(ruta)
                assert not u.scheme and not u.netloc and not ruta.startswith('/'),(p.name,ruta)
                destino=(p.parent/unquote(u.path)).resolve()
                assert destino.is_relative_to(REPO) and destino.is_file(),(p.name,ruta)
                assert not ignorado(destino.relative_to(REPO)),ruta
                resultado.append({'archivo':str(p.relative_to(REPO)),'recurso':ruta,'resuelto':str(destino.relative_to(REPO))})
    return resultado


def hallazgos():
    """Detección heurística: reporta ubicación y tipo, nunca el valor sensible."""
    salida=[]
    patrones={
        'ruta_absoluta_privada':re.compile(r'(?:/(?:home|Users|mnt/[a-z])/[A-Za-z0-9_.-]+/|[A-Za-z]:[\\/](?:Users|home)[\\/])'),
        'clave_privada':re.compile('-----BEGIN '+r'(?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
        'token_github':re.compile('gh'+r'[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}'),
        'clave_aws':re.compile('AK'+'IA'+r'[0-9A-Z]{16}'),
        'credencial_url':re.compile(r'https?://[^/\s:@]+:[^/\s@]+@'),
    }
    for p in archivos():
        if p.is_symlink():salida.append({'archivo':str(p.relative_to(REPO)),'tipo':'enlace_simbolico'})
        if p.stat().st_size>=100*1024*1024:salida.append({'archivo':str(p.relative_to(REPO)),'tipo':'supera_100_MiB'})
        try:s=p.read_text(encoding='utf-8')
        except UnicodeDecodeError:continue
        for tipo,patron in patrones.items():
            for m in patron.finditer(s):
                salida.append({'archivo':str(p.relative_to(REPO)),'tipo':tipo,'linea':s.count('\n',0,m.start())+1})
    return salida
