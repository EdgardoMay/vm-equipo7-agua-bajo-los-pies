"""Prueba local sin red externa y capturas auténticas de los módulos F4.6."""
import functools
import http.server
import json
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright
from auditoria_f4 import REPO,sha,cifras


class Silencioso(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass


def main():
    evidencia=REPO/'docs/evidencias_f46';evidencia.mkdir(exist_ok=True)
    errores,fallos,externos=[],[],[]
    servidor=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Silencioso,directory=str(REPO)))
    hilo=threading.Thread(target=servidor.serve_forever,daemon=True);hilo.start()
    base=f'http://127.0.0.1:{servidor.server_port}'
    try:
        with sync_playwright() as p:
            navegador=p.chromium.launch(headless=True,args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            pagina=navegador.new_page(viewport={'width':1400,'height':1100})
            pagina.on('pageerror',lambda e:errores.append(str(e)))
            pagina.on('response',lambda r:fallos.append(r.url.removeprefix(base)) if r.status>=400 else None)
            def ruta(r):
                if r.request.url.startswith(base+'/'):r.continue_()
                else:externos.append(r.request.url);r.abort()
            pagina.route('**/*',ruta)
            assert pagina.goto(base+'/visor_lidar/').status==200
            pagina.wait_for_function('window.estadoVisor?.cargado')
            pagina.evaluate("document.fonts.load('20px Outfit')")
            assert pagina.locator('.contexto-geografico img').evaluate_all('els=>els.every(i=>i.complete&&i.naturalWidth>0)')
            inicial=pagina.evaluate('window.estadoVisor')
            assert inicial['sha256']==sha(REPO/'visor_lidar/puntos.bin') and inicial['exageracion']==1 and inicial['errorWebGL']==0
            antes=pagina.locator('#flecha-norte').get_attribute('transform')
            pagina.locator('#giro').fill('90');pagina.locator('#giro').dispatch_event('input')
            assert pagina.locator('#flecha-norte').get_attribute('transform')!=antes
            assert pagina.locator('#flecha-norte').get_attribute('transform').startswith('rotate(-90 ')
            pagina.locator('#clase').select_option('8');pagina.locator('#clase').dispatch_event('input')
            assert pagina.evaluate('window.estadoVisor.clase')==8
            pagina.locator('#restablecer').click()
            pixeles=pagina.evaluate("""()=>{const c=document.querySelector('canvas'),g=c.getContext('webgl'),a=new Uint8Array(c.width*c.height*4);g.readPixels(0,0,c.width,c.height,g.RGBA,g.UNSIGNED_BYTE,a);let n=0;for(let i=0;i<a.length;i+=4)if(a[i+1]<180&&a[i+2]<200)n++;return n;}""")
            assert pixeles>1000
            pagina.screenshot(path=str(REPO/'booklet/img/lidar-contexto-f46.png'),full_page=True)
            pagina.set_viewport_size({'width':390,'height':844})
            assert pagina.evaluate('document.documentElement.scrollWidth<=innerWidth')
            pagina.screenshot(path=str(evidencia/'lidar-movil.png'),full_page=True)
            pagina.set_viewport_size({'width':1400,'height':1100})
            assert pagina.goto(base+'/visor_lidar/cenote.html').status==200
            pagina.evaluate("document.fonts.load('20px Outfit')")
            imagen=pagina.locator('.vista-modelo img')
            assert imagen.evaluate('i=>i.complete&&i.naturalWidth===688&&i.naturalHeight===529')
            texto=pagina.locator('body').inner_text()
            for s in ('Quintana Roo','Universidad de Heidelberg','CC BY-SA 4.0','malla interactiva pendiente','Esquema conceptual; no representa una medición directa de contaminación en este cenote'):
                assert s in texto
            assert pagina.locator('canvas').count()==0  # Se declara captura, sin fingir una malla.
            pagina.screenshot(path=str(REPO/'booklet/img/cenote-vulnerabilidad-f46.png'),full_page=True)
            pagina.set_viewport_size({'width':390,'height':844})
            assert pagina.evaluate('document.documentElement.scrollWidth<=innerWidth')
            pagina.screenshot(path=str(evidencia/'cenote-movil.png'),full_page=True)
            pagina.set_viewport_size({'width':1400,'height':1100})
            for n,c in enumerate(cifras(),1):
                assert pagina.goto(base+f'/booklet/graficas/escena-{n}.html').status==200
                pagina.wait_for_selector('[data-estado="lista"]')
                assert abs(pagina.evaluate(f'window.evidenciaBooklet[{n}].cifra')-c)<1e-10
            assert not errores and not fallos and not externos,(errores,fallos,externos)
            resultado=dict(resultado='APROBADO',navegador=navegador.version,visor=inicial,pixeles_puntos=pixeles,
                mapa_local=True,brujula_verificada=True,cenote='Captura auténtica Heidelberg; malla interactiva pendiente',
                movil_sin_desborde=True,escenas_d3_verificadas=3,errores_javascript=errores,fallos_http=fallos,solicitudes_externas=externos,
                capturas=[dict(ruta='booklet/img/'+nombre,sha256=sha(REPO/'booklet/img'/nombre)) for nombre in ('lidar-contexto-f46.png','cenote-vulnerabilidad-f46.png')])
            (evidencia/'navegador.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n')
            print(json.dumps(resultado,ensure_ascii=False,indent=2))
            navegador.close()
    finally:
        servidor.shutdown();servidor.server_close();hilo.join()


if __name__=='__main__':main()
