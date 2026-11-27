"""Ensayo HTTP bajo subruta de proyecto Pages; D3, WebGL, PDF y medidas QR."""
import functools
import http.server
import json
import threading
from pypdf import PdfReader
from playwright.sync_api import sync_playwright
from auditoria_f4 import REPO,tabla,sha,cifras

PREFIJO='/ensayo-pages-equipo7/'


class Proyecto(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        if not self.path.startswith(PREFIJO):self.send_error(404);return
        self.path='/'+self.path[len(PREFIJO):]
        super().do_GET()


def main():
    out=REPO/'docs/evidencias_f5a';out.mkdir(exist_ok=True)
    servidor=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Proyecto,directory=str(REPO)))
    hilo=threading.Thread(target=servidor.serve_forever,daemon=True);hilo.start()
    base=f'http://127.0.0.1:{servidor.server_port}';url=base+PREFIJO
    errores,externos,fallos,escenas,titulos=[],[],[],[],[]
    try:
        with sync_playwright() as p:
            b=p.chromium.launch(headless=True,args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            page=b.new_page(viewport={'width':1280,'height':1000})
            page.on('pageerror',lambda e:errores.append(str(e)))
            page.on('response',lambda r:fallos.append(r.url.removeprefix(base)) if r.status>=400 else None)
            def ruta(r):
                if r.request.url.startswith(url):r.continue_()
                else:externos.append(r.request.url.removeprefix(base));r.abort()
            page.route('**/*',ruta)
            assert page.goto(url).status==200
            assert page.locator('a[href="booklet/"]').count()==1
            for n,v in enumerate(cifras(),1):
                assert page.goto(url+f'booklet/graficas/escena-{n}.html').status==200
                page.wait_for_selector('[data-estado="lista"]');page.evaluate("document.fonts.load('20px Outfit')")
                e=page.evaluate(f'window.evidenciaBooklet[{n}]');titulo=page.locator('h2').inner_text()
                assert abs(e['cifra']-v)<1e-9 and e['d3']=='7.9.0'
                titulos.append(titulo)
                fuera=page.locator('svg').evaluate("""s=>{let v=s.viewBox.baseVal;return [...s.querySelectorAll('text')].filter(t=>{let b=t.getBBox(),m=s.getCTM().inverse().multiply(t.getCTM()),p=new DOMPoint(b.x,b.y).matrixTransform(m),q=new DOMPoint(b.x+b.width,b.y+b.height).matrixTransform(m);return p.x<-.5||p.y<-.5||q.x>v.width+.5||q.y>v.height+.5}).map(t=>t.textContent)}""")
                assert not fuera,(n,fuera)
                cruces=page.locator('svg').evaluate("""s=>{let t=[...s.querySelectorAll('text')],r=[];for(let i=0;i<t.length;i++)for(let j=i+1;j<t.length;j++){let a=t[i].getBoundingClientRect(),b=t[j].getBoundingClientRect();if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1)r.push([t[i].textContent,t[j].textContent]);}return r;}""")
                assert not cruces,(n,cruces)
                if n==2:
                    filas=tabla(REPO/'booklet/datos/escena-2.csv')
                    assert page.locator('circle.pozo-regional').count()==len(filas)
                    assert page.locator('circle.pozo-detalle').count()==e['detalle_registros']
                    assert f"{e['detalle_con_lectura']} de {e['detalle_registros']}" in titulo
                    assert page.locator('circle.pozo-detalle[data-lectura="si"]').count()==e['detalle_con_lectura']
                    assert f"Con lectura: {e['pozos_con_lectura']}" in page.locator('svg').text_content()
                if n==3:
                    dma=next(r for r in tabla(REPO/'booklet/datos/escena-3.csv') if r['indicador']=='disponibilidad_media_anual')
                    assert f"{float(dma['valor']):,.1f}" in titulo
                    assert e['disponibilidad_administrativa']==float(dma['valor']) and e['fecha_corte_balance']==dma['fecha_corte']
                    assert '31 de 413' in page.locator('svg').text_content()
                    assert 'Volumen de extracción de aguas subterráneas (VEAS)' in page.locator('.subtitulo').inner_text()
                    libre=page.evaluate("""()=>{const s=document.querySelector('svg'),r=s.querySelector('.etiqueta-final').getBBox(),maxx=Math.max(...[...s.querySelectorAll('circle.lectura')].map(c=>+c.getAttribute('cx')));return r.x>maxx+5;}""")
                    assert libre
                page.screenshot(path=str(out/f'escena-{n}.png'),full_page=True)
                page.pdf(path=str(out/f'escena-{n}.pdf'),prefer_css_page_size=True,print_background=True)
                assert len(PdfReader(out/f'escena-{n}.pdf').pages)==1
                page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                page.set_viewport_size({'width':1280,'height':1000});escenas.append(e)
            assert len(set(titulos))==3
            assert page.goto(url+'booklet/').status==200
            page.wait_for_function("document.documentElement.dataset.listo==='si'");page.evaluate("document.fonts.load('20px Outfit')")
            assert 'relieve relativamente plano' in page.locator('.entrada').inner_text()
            assert page.locator('#qr-lidar').is_hidden()
            texto=page.locator('body').inner_text();assert 'NASA G-LiHT / Britton / OpenTopography' in texto and 'CC BY 4.0' in texto
            assert page.locator('a[href="../visor_lidar/"]').count()==1
            page.screenshot(path=str(out/'booklet.png'),full_page=True)
            path=out/'booklet-revision-carta.pdf';page.pdf(path=str(path),prefer_css_page_size=True,print_background=True)
            pdf=PdfReader(path);textos=[(p.extract_text() or '').strip() for p in pdf.pages]
            assert len(textos)==4 and all(len(t)>100 for t in textos),list(map(len,textos))
            assert all('CAPÍTULO08' in ''.join(t.split()) for t in textos)
            assert 'Acto 5' in textos[-1]
            # Solo medir CSS: no QR falso ni URL hipotética en el documento público.
            page.emulate_media(media='print')
            mm=page.evaluate("""()=>{let x=document.createElement('div');x.className='qr-lidar-imagen';document.body.append(x);let mm=x.getBoundingClientRect().width*25.4/96;x.remove();return mm;}""")
            assert mm>=20;page.emulate_media(media='screen')
            assert page.goto(url+'visor_lidar/').status==200;page.wait_for_function('window.estadoVisor?.cargado')
            visor=page.evaluate('window.estadoVisor');assert visor['puntos']==39922 and visor['errorWebGL']==0 and visor['sha256']==sha(REPO/'visor_lidar/puntos.bin')
            assert page.locator('.contexto-geografico img').count()==2 and page.locator('#flecha-norte').count()==1
            secundario=page.locator('a.secundario');assert secundario.count()==1
            awaitable=secundario.get_attribute('href');assert awaitable=='cenote.html'
            page.screenshot(path=str(out/'visor-lidar.png'),full_page=True)
            assert page.goto(url+'visor_lidar/cenote.html').status==200
            assert page.locator('.vista-modelo img').evaluate('i=>i.complete&&i.naturalWidth>0')
            texto=page.locator('body').inner_text()
            assert all(t in texto for t in ('Quintana Roo','Universidad de Heidelberg','CC BY-SA 4.0','Esquema conceptual'))
            assert not errores and not fallos and not externos,(errores,fallos,externos)
            resultado=dict(resultado='APROBADO',navegador=b.version,ruta_proyecto_verificada=True,prefijo_ensayo=PREFIJO,titulos=titulos,escenas=escenas,
                pdf=dict(paginas=len(textos),caracteres_por_pagina=list(map(len,textos)),paginas_blancas=[],formato='carta'),
                tamano_qr_css_mm=mm,qr_definitivo_generado=False,visor=visor,errores_javascript=errores,fallos_http=fallos,solicitudes_externas=externos)
            # textos se conserva como lista de páginas, texto es la página secundaria.
            (out/'navegador.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n')
            print(json.dumps({k:v for k,v in resultado.items() if k not in ('escenas',)},ensure_ascii=False,indent=2));b.close()
    finally:servidor.shutdown();servidor.server_close();hilo.join()


if __name__=='__main__':main()
