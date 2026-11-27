"""QA HTTP/Chromium sin servicios externos; captura de la nube real e impresión."""
import functools
import http.server
import json
import threading
from pypdf import PdfReader
from playwright.sync_api import sync_playwright
from comun import REPO, LAB, sha, tabla


class Silencioso(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    destino = LAB/'logs/f3'
    destino.mkdir(parents=True, exist_ok=True)
    imagen = REPO/'booklet/img/relieve-lidar.png'
    imagen.parent.mkdir(exist_ok=True)
    servidor = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Silencioso, directory=str(REPO)))
    hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
    hilo.start()
    base = f'http://127.0.0.1:{servidor.server_port}'
    errores, fallos_http, externos, escenas = [], [], [], []
    cifras = json.loads((destino/'cifras_principales.json').read_text())
    try:
        with sync_playwright() as p:
            navegador = p.chromium.launch(headless=True, args=['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
            pagina = navegador.new_page(viewport={'width':1280, 'height':1000})
            pagina.on('pageerror', lambda e: errores.append(str(e)))
            pagina.on('response', lambda r: fallos_http.append({'url':r.url,'status':r.status}) if r.status >= 400 else None)
            def ruta(r):
                if r.request.url.startswith(base+'/'):
                    r.continue_()
                else:
                    externos.append(r.request.url)
                    r.abort()
            pagina.route('**/*', ruta)
            assert pagina.goto(base+'/visor_lidar/').status == 200
            pagina.wait_for_function('window.estadoVisor?.cargado')
            estado = pagina.evaluate('window.estadoVisor')
            meta = json.loads((REPO/'visor_lidar/metadatos.json').read_text())
            assert estado['puntos'] == meta['puntos_publicables']
            assert estado['errorWebGL'] == 0 and estado['exageracion'] == 1
            assert sha(REPO/'visor_lidar/puntos.bin') == meta['sha256']
            pagina.locator('canvas').screenshot(path=str(imagen))
            pagina.screenshot(path=str(destino/'visor-lidar.png'), full_page=True)
            for numero in (1,2,3):
                url = f'/booklet/graficas/escena-{numero}.html'
                assert pagina.goto(base+url).status == 200
                pagina.wait_for_selector('[data-estado="lista"]')
                pagina.evaluate("document.fonts.load('20px Outfit')")
                evidencia = pagina.evaluate(f'window.evidenciaBooklet[{numero}]')
                assert abs(evidencia['cifra']-cifras[numero-1]['valor']) < 1e-10
                assert evidencia['d3'] == '7.9.0'
                assert evidencia['filas'] == [12,17,65][numero-1]
                filas = tabla(REPO/f'booklet/datos/escena-{numero}.csv')
                if numero == 1:
                    grupos = [('red_publica',),('fosa_tanque_septico',),('sin_drenaje',),('barranca_grieta','rio_lago_mar','no_especificado')]
                    esperados = []
                    for grupo in grupos:
                        for codigo in ('31','00'):
                            sub = [r for r in filas if r['codigo_territorial']==codigo and r['destino_drenaje'] in grupo]
                            esperados.append(100*sum(int(r['viviendas']) for r in sub)/int(sub[0]['viviendas_total']))
                    observados = [r['porcentaje'] for r in evidencia['marcas']]
                elif numero == 2:
                    esperados = [float(next(r for r in filas if r['clase_original']==k)['area_km2']) for k in ('ZU','AH')]
                    observados = [r['area_km2'] for r in evidencia['marcas']]
                else:
                    esperados = [float(r['valor']) for r in sorted((r for r in filas if r['indicador']=='pozos_con_lectura'),key=lambda r:int(r['anio']))]
                    observados = [r['valor'] for r in evidencia['serie']]
                    for b in evidencia['balance']:
                        assert b['v'] == float(next(r for r in filas if r['indicador']==b['k'])['valor'])
                assert len(esperados)==len(observados)
                assert all(abs(a-b)<1e-9 for a,b in zip(esperados,observados))
                dibujados = pagina.locator('svg .marca').evaluate_all("els=>els.map(e=>({k:e.dataset.clave,v:Number(e.dataset.valor)}))")
                if numero == 1:
                    assert all(abs(a-b['v'])<1e-9 for a,b in zip(esperados,dibujados))
                elif numero == 2:
                    assert all(abs(a-b['v'])<1e-9 for a,b in zip(esperados,dibujados[:2]))
                else:
                    assert [r['v'] for r in dibujados[:2]] == [evidencia['pozos_sin_lectura'],evidencia['pozos_con_lectura']]
                    assert [r['v'] for r in dibujados[2:]] == [r['v'] for r in evidencia['balance']]
                    assert pagina.locator('circle.lectura').evaluate_all('els=>els.map(e=>Number(e.dataset.valor))') == esperados
                assert evidencia['cifra_formateada'] in pagina.locator('body').inner_text()
                assert pagina.locator('svg').get_attribute('viewBox')
                # Toda etiqueta del SVG debe quedar dentro de su viewBox.
                fuera = pagina.locator('svg').evaluate("""s=>{let v=s.viewBox.baseVal;return [...s.querySelectorAll('text')].filter(t=>{let b=t.getBBox(),m=s.getCTM().inverse().multiply(t.getCTM()),p=new DOMPoint(b.x,b.y).matrixTransform(m),q=new DOMPoint(b.x+b.width,b.y+b.height).matrixTransform(m);return p.x<-.5||p.y<-.5||q.x>v.width+.5||q.y>v.height+.5}).map(t=>t.textContent)}""")
                assert not fuera, (numero, fuera)
                cruces = pagina.locator('svg').evaluate("""s=>{const t=[...s.querySelectorAll('text')],out=[];for(let i=0;i<t.length;i++)for(let j=i+1;j<t.length;j++){const a=t[i].getBoundingClientRect(),b=t[j].getBoundingClientRect();if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1)out.push([t[i].textContent,t[j].textContent]);}return out;}""")
                assert not cruces, (numero, cruces)
                assert pagina.locator('p.lectura').inner_text().strip()
                pagina.screenshot(path=str(destino/f'escena-{numero}-escritorio.png'), full_page=True)
                pagina.emulate_media(media='print')
                pagina.pdf(path=str(destino/f'escena-{numero}.pdf'), prefer_css_page_size=True, print_background=True)
                pdf = PdfReader(destino/f'escena-{numero}.pdf')
                assert len(pdf.pages) == 1, (numero,len(pdf.pages))
                assert evidencia['cifra_formateada'] in ''.join(x.extract_text() for x in pdf.pages)
                pagina.screenshot(path=str(destino/f'escena-{numero}-impresion.png'), full_page=True)
                pagina.emulate_media(media='screen')
                pagina.set_viewport_size({'width':390,'height':844})
                assert pagina.evaluate('document.documentElement.scrollWidth<=innerWidth')
                pagina.screenshot(path=str(destino/f'escena-{numero}-movil.png'), full_page=True)
                pagina.set_viewport_size({'width':1280,'height':1000})
                escenas.append(evidencia)
            assert pagina.goto(base+'/booklet/').status == 200
            pagina.wait_for_function("document.documentElement.dataset.listo==='si'")
            pagina.evaluate("document.fonts.load('20px Outfit')")
            assert pagina.locator('img').evaluate('(i)=>i.complete&&i.naturalWidth>0')
            pagina.screenshot(path=str(destino/'booklet-escritorio.png'), full_page=True)
            pagina.emulate_media(media='print')
            pagina.pdf(path=str(destino/'booklet-impresion.pdf'), prefer_css_page_size=True, print_background=True)
            pdf = PdfReader(destino/'booklet-impresion.pdf')
            assert len(pdf.pages) == 4, len(pdf.pages)
            texto = ''.join(p.extract_text() for p in pdf.pages)
            for c in cifras:
                assert c['presentacion'] in texto
            pagina.emulate_media(media='screen')
            pagina.set_viewport_size({'width':390,'height':844})
            assert pagina.evaluate('document.documentElement.scrollWidth<=innerWidth')
            pagina.screenshot(path=str(destino/'booklet-movil.png'), full_page=True)
            assert not errores, errores
            assert not fallos_http, fallos_http
            assert not externos, externos
            resultado = dict(resultado='APROBADO', navegador=navegador.version, escenas=escenas,
                errores_javascript=errores, fallos_http=fallos_http, solicitudes_externas=externos,
                paginas_impresion=len(pdf.pages), visor=estado, captura_sha256=sha(imagen),
                pruebas=['HTTP 200','D3 7.9.0','CSV y cifras coinciden','SVG sin etiquetas fuera del viewBox',
                'Todas las barras y puntos cotejados con CSV','sin solapamientos entre etiquetas SVG',
                'Outfit local','escritorio y móvil sin desborde de página','tres PDF individuales de una página',
                'PDF integral de cuatro páginas','funciona bloqueando recursos externos','LiDAR WebGL sin exageración'])
            (destino/'validacion_navegador.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2))
            print(json.dumps({k:v for k,v in resultado.items() if k!='escenas'},ensure_ascii=False,indent=2))
            navegador.close()
    finally:
        servidor.shutdown()
        servidor.server_close()
        hilo.join()


if __name__ == '__main__':
    main()
