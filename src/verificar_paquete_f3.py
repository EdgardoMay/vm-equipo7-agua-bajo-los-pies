"""Comprueba congelación, aristas F3 y enlaces locales de todos los HTML."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from comun import RAIZ, REPO, LAB, tabla, sha


class Recursos(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rutas=[]

    def handle_starttag(self, tag, attrs):
        for k,v in attrs:
            if k in ('src','href','data-csv') and v:
                self.rutas.append(v)


def main():
    manifest=tabla(REPO/'docs/manifest_entrega_f3.csv')
    presentes={str(p.relative_to(REPO)) for c in ('booklet','visor_lidar') for p in (REPO/c).rglob('*') if p.is_file()}
    assert presentes=={r['ruta'] for r in manifest}
    for r in manifest:
        p=REPO/r['ruta']
        assert p.stat().st_size==int(r['bytes']) and sha(p)==r['sha256'],r['ruta']
    aristas=[r for r in tabla(REPO/'docs/linaje_datos.csv') if r['ejecucion_id'].startswith('F3-')]
    assert aristas
    for r in aristas:
        assert sha(RAIZ/r['dataset_entrada'])==r['sha256_entrada']
        assert sha(RAIZ/r['dataset_salida'])==r['sha256_salida']
        assert sha(RAIZ/r['script_transformacion'])==r['version_codigo']
    enlaces=0
    for p in (REPO/'booklet').rglob('*.html'):
        parser=Recursos();parser.feed(p.read_text())
        for ruta in parser.rutas:
            u=urlsplit(ruta)
            assert u.scheme not in ('file',) and not ruta.startswith('/'),ruta
            if not u.scheme and u.path:
                destino=(p.parent/unquote(u.path)).resolve()
                assert destino.is_relative_to(REPO/'booklet') and destino.exists(),(p,ruta)
                enlaces+=1
    for n in (1,2,3):
        ruta=f'repo_publicable/booklet/datos/escena-{n}.csv'
        assert any(r['dataset_salida']==ruta for r in aristas)
    resultado=f'APROBADO: {len(manifest)} archivos congelados, {len(aristas)} aristas F3, {enlaces} enlaces HTML locales; hashes íntegros.\n'
    (LAB/'logs/f3/prueba_paquete.txt').write_text(resultado)
    print(resultado,end='')


if __name__=='__main__':main()
