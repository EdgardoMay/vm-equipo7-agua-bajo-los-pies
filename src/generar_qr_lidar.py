"""F5-B: QR únicamente para una URL HTTPS pública confirmada del visor real."""
import argparse
from datetime import datetime,timezone
import hashlib
import io
import ipaddress
import json
from pathlib import Path
import socket
import urllib.parse
import urllib.request
import segno

REPO=Path(__file__).resolve().parents[1]
TAMANO_MM=30
MARGEN_MODULOS=4


def validar_url(url):
    u=urllib.parse.urlsplit(url)
    host=u.hostname or ''
    if u.scheme!='https' or not host or u.username or u.password or u.port not in (None,443) or u.query or u.fragment:
        raise ValueError('Se requiere URL HTTPS pública sin credenciales, query o fragmento.')
    if any(x in url for x in ('<','>','{','}')) or urllib.parse.unquote(u.path)!=u.path:
        raise ValueError('No se aceptan marcadores o rutas codificadas.')
    if host in ('localhost','example.com','example.org','example.net','github.io') or host.endswith(('.localhost','.local','.invalid','.test')) or '.' not in host:
        raise ValueError('No se acepta un destino local, de ejemplo o hipotético.')
    try:
        if not ipaddress.ip_address(host).is_global:raise ValueError('La dirección IP no es pública.')
    except ValueError as e:
        if 'dirección IP' in str(e):raise
    if not u.path.endswith('/visor_lidar/'):
        raise ValueError('El QR principal debe apuntar directamente a /visor_lidar/.')
    return url


def svg_qr(contenido):
    qr=segno.make_qr(contenido,error='m',boost_error=False)
    lado=qr.symbol_size(border=MARGEN_MODULOS)[0]
    simbolo_mm=TAMANO_MM*len(qr.matrix)/lado
    assert simbolo_mm>=20
    out=io.BytesIO()
    qr.save(out,kind='svg',scale=TAMANO_MM/lado,unit='mm',border=MARGEN_MODULOS,dark='black',light='white',title='Visor LiDAR real · Equipo 7')
    # Fondo blanco completo, incluso con redondeos del serializador al escalar en mm.
    datos=out.getvalue().replace(b'<g ',b'<rect width="100%" height="100%" fill="white"/><g ',1)
    return datos,dict(tamano_mm=TAMANO_MM,margen_modulos=MARGEN_MODULOS,simbolo_mm=simbolo_mm,version=qr.version,correccion='M')


def comprobar_publicacion(url):
    validar_url(url)
    host=urllib.parse.urlsplit(url).hostname
    for r in socket.getaddrinfo(host,443,type=socket.SOCK_STREAM):
        if not ipaddress.ip_address(r[4][0]).is_global:raise ValueError('DNS resolvió una dirección no pública.')
    def leer(destino,maximo):
        with urllib.request.urlopen(urllib.request.Request(destino,headers={'User-Agent':'UPY-Equipo7-validacion-QR'}),timeout=30) as r:
            if r.status!=200 or r.geturl()!=destino:raise ValueError('Se requiere URL estable, HTTP 200 y sin redirección.')
            data=r.read(maximo+1)
            if len(data)>maximo:raise ValueError('Respuesta supera límite de validación.')
            return data
    html=leer(url,150000).decode('utf-8')
    if 'id="nube"' not in html:raise ValueError('La URL no corresponde al visor esperado.')
    meta=json.loads(leer(url+'metadatos.json',20000))
    puntos=leer(url+'puntos.bin',1024*1024)
    local=REPO/'visor_lidar/puntos.bin';digest=hashlib.sha256(puntos).hexdigest()
    if digest!=hashlib.sha256(local.read_bytes()).hexdigest() or digest!=meta['sha256']:
        raise ValueError('La nube publicada no coincide con la versión validada.')
    return digest


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--url',required=True);p.add_argument('--confirmar-publicacion',action='store_true')
    args=p.parse_args()
    if not args.confirmar_publicacion:p.error('Se requiere confirmación de URL pública estable; reservado a F5-B.')
    digest=comprobar_publicacion(args.url)
    datos,meta=svg_qr(args.url)
    qr=REPO/'booklet/img/qr-lidar.svg'
    if qr.exists():raise FileExistsError('Ya existe un QR: revisar la versión antes de reemplazarlo.')
    qr.write_bytes(datos)
    config=REPO/'booklet/assets/qr-config.js'
    config.write_text('window.configuracionQRLidar='+json.dumps(dict(url=args.url,imagen_relativa='img/qr-lidar.svg'),ensure_ascii=False)+';\n')
    index=REPO/'booklet/index.html';s=index.read_text()
    s=s.replace('<script src="assets/qr-lidar.js">','<script src="assets/qr-config.js"></script><script src="assets/qr-lidar.js">')
    index.write_text(s)
    resultado=dict(fecha_utc=datetime.now(timezone.utc).isoformat(),url=args.url,qr_sha256=hashlib.sha256(datos).hexdigest(),nube_publica_sha256=digest,segno=segno.__version__,**meta)
    (REPO/'docs/qr_lidar_confirmado.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(resultado,ensure_ascii=False,indent=2))
    print('Falta revalidar navegador, PDF, tamaño impreso y escaneo físico; actualizar manifiesto de F5-B.')


if __name__=='__main__':main()
