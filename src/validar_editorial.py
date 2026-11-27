"""Verifica D3, mapa, decimales, etiqueta final, LiDAR y PDF sin páginas vacías."""
import functools
import http.server
import json
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright
from pypdf import PdfReader
from auditoria_f4 import REPO,cifras,tabla


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass


def main():
    out=REPO/'docs/evidencias_editorial';out.mkdir(exist_ok=True)
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(REPO)))
    t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
    base=f'http://127.0.0.1:{s.server_port}'
    errores,externos,fallos,escenas,pdfs=[],[],[],[],[]
    try:
        with sync_playwright() as p:
            b=p.chromium.launch(headless=True,args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            page=b.new_page(viewport={'width':1280,'height':1000})
            page.on('pageerror',lambda e:errores.append(str(e)))
            page.on('response',lambda r:fallos.append(r.url.removeprefix(base)) if r.status>=400 else None)
            def ruta(r):
                if r.request.url.startswith(base+'/'):r.continue_()
                else:externos.append(r.request.url);r.abort()
            page.route('**/*',ruta)
            for n,v in enumerate(cifras(),1):
                assert page.goto(base+f'/booklet/graficas/escena-{n}.html').status==200
                page.wait_for_selector('[data-estado="lista"]');page.evaluate("document.fonts.load('20px Outfit')")
                e=page.evaluate(f'window.evidenciaBooklet[{n}]')
                assert abs(e['cifra']-v)<1e-10 and e['d3']=='7.9.0'
                textos=page.locator('svg text').all_text_contents()
                assert not any(__import__('re').search(r'\d+\.\d{2,}\s*%',x) for x in textos)
                fuera=page.locator('svg').evaluate("""s=>{let v=s.viewBox.baseVal;return [...s.querySelectorAll('text')].filter(t=>{let b=t.getBBox(),m=s.getCTM().inverse().multiply(t.getCTM()),p=new DOMPoint(b.x,b.y).matrixTransform(m),q=new DOMPoint(b.x+b.width,b.y+b.height).matrixTransform(m);return p.x<-.5||p.y<-.5||q.x>v.width+.5||q.y>v.height+.5}).map(t=>t.textContent)}""")
                assert not fuera,(n,fuera)
                cruces=page.locator('svg').evaluate("""s=>{let t=[...s.querySelectorAll('text')],r=[];for(let i=0;i<t.length;i++)for(let j=i+1;j<t.length;j++){let a=t[i].getBoundingClientRect(),b=t[j].getBoundingClientRect();if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1)r.push([t[i].textContent,t[j].textContent]);}return r;}""")
                assert not cruces,(n,cruces)
                if n==1:
                    assert '78.8 %' in page.locator('body').inner_text() and '16.2 %' in page.locator('body').inner_text()
                    rows=tabla(REPO/'booklet/datos/escena-1.csv')
                    for m in e['marcas']:
                        cats={'Red pública':['red_publica'],'Fosa o tanque séptico':['fosa_tanque_septico'],'Sin drenaje':['sin_drenaje'],'Otros y no especificado':['barranca_grieta','rio_lago_mar','no_especificado']}[m['nombre']]
                        sub=[r for r in rows if r['codigo_territorial']==m['codigo'] and r['destino_drenaje'] in cats]
                        assert abs(m['porcentaje']-100*sum(int(r['viviendas']) for r in sub)/int(sub[0]['viviendas_total']))<1e-9
                if n==2:
                    rows=tabla(REPO/'booklet/datos/escena-2.csv')
                    marcas=page.locator('circle.pozo-regional').evaluate_all('els=>els.map(e=>({id:e.dataset.registro,lectura:e.dataset.lectura,fill:e.getAttribute("fill")}))')
                    assert len(marcas)==len(rows)
                    assert {r['id']:r['lectura'] for r in marcas}=={r['registro']:r['lectura_disponible'] for r in rows}
                    assert all(r['fill']==('#600d8b' if r['lectura']=='si' else '#9ca3af') for r in marcas)
                    assert page.locator('circle.pozo-detalle').count()==e['detalle_registros']
                if n==3:
                    # La etiqueta final tiene recuadro blanco y líder; no interseca segmentos de la serie.
                    libre=page.evaluate("""()=>{const s=document.querySelector('svg'),label=s.querySelector('.etiqueta-final'),r=label.getBBox(),cir=[...s.querySelectorAll('circle.lectura')];let maxx=Math.max(...cir.map(c=>+c.getAttribute('cx')));return r.x>maxx+5&&getComputedStyle(label).paintOrder.startsWith('stroke')}""")
                    assert libre
                    assert '31 de 413' in page.locator('h2').inner_text()
                page.screenshot(path=str(out/f'escena-{n}.png'),full_page=True)
                page.pdf(path=str(out/f'escena-{n}.pdf'),prefer_css_page_size=True,print_background=True)
                assert len(PdfReader(out/f'escena-{n}.pdf').pages)==1
                page.set_viewport_size({'width':390,'height':844})
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                page.screenshot(path=str(out/f'escena-{n}-movil.png'),full_page=True)
                page.set_viewport_size({'width':1280,'height':1000});escenas.append(e)
            assert page.goto(base+'/booklet/').status==200
            page.wait_for_function("document.documentElement.dataset.listo==='si'");page.evaluate("document.fonts.load('20px Outfit')")
            assert 'CAPÍTULO 08' in page.locator('body').inner_text()
            assert '78.8 %' in page.locator('h1').inner_text()
            page.screenshot(path=str(out/'booklet.png'),full_page=True)
            for formato in ('Letter','A4'):
                path=out/f'booklet-revision-{formato}.pdf'
                page.pdf(path=str(path),format=formato,prefer_css_page_size=formato=='Letter',print_background=True)
                pdf=PdfReader(path);textos=[(x.extract_text() or '').strip() for x in pdf.pages]
                assert len(textos)==4 and all(len(x)>100 for x in textos),(formato,list(map(len,textos)))
                assert all('CAPÍTULO08' in ''.join(x.split()) for x in textos)
                assert 'Acto 5' in textos[-1]
                pdfs.append(dict(formato=formato,paginas=len(textos),caracteres_por_pagina=list(map(len,textos)),paginas_blancas=[]))
            assert page.goto(base+'/visor_lidar/').status==200
            page.wait_for_function('window.estadoVisor?.cargado');estado=page.evaluate('window.estadoVisor')
            assert estado['puntos']==39922 and estado['errorWebGL']==0
            assert page.locator('.contexto-geografico img').count()==2 and page.locator('#flecha-norte').count()==1
            assert page.goto(base+'/visor_lidar/cenote.html').status==200
            assert 'Esquema conceptual; no representa una medición directa' in page.locator('body').inner_text()
            assert not errores and not fallos and not externos,(errores,fallos,externos)
            r=dict(resultado='APROBADO',navegador=b.version,escenas=escenas,pdf=pdfs,visor=estado,errores_javascript=errores,fallos_http=fallos,solicitudes_externas=externos)
            (out/'navegador.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
            print(json.dumps({k:v for k,v in r.items() if k!='escenas'},ensure_ascii=False,indent=2));b.close()
    finally:s.shutdown();s.server_close();t.join()


if __name__=='__main__':main()
