"""Chromium sobre una copia completa del publicable sin laboratorio adyacente."""
import functools
import http.server
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
from pypdf import PdfReader
from playwright.sync_api import sync_playwright
from auditoria_f4 import REPO,archivos,cifras,tabla,sha


class Silencioso(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass


def main():
    temporal=REPO/'.auditoria_temporal';temporal.mkdir(exist_ok=True)
    evidencia=REPO/'docs/evidencias_f4';evidencia.mkdir(exist_ok=True)
    publicables=archivos()
    with tempfile.TemporaryDirectory(prefix='navegador-',dir=temporal) as d:
        copia=Path(d)/'repo_publicable'
        for p in publicables:
            destino=copia/p.relative_to(REPO);destino.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(p,destino)
        assert not (copia.parent/'laboratorio_local').exists()
        r=subprocess.run([sys.executable,'-S','-B','-m','unittest','discover','-s','tests','-p','test_publicacion_f4.py','-v'],cwd=copia,capture_output=True,text=True)
        assert r.returncode==0,r.stderr.replace(str(copia),'COPIA_AISLADA')
        (evidencia/'pruebas_sin_laboratorio.txt').write_text(r.stdout+r.stderr)
        servidor=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Silencioso,directory=str(copia)))
        hilo=threading.Thread(target=servidor.serve_forever,daemon=True);hilo.start()
        base=f'http://127.0.0.1:{servidor.server_port}'
        errores,fallos,externos,escenas=[],[],[],[]
        try:
            with sync_playwright() as p:
                navegador=p.chromium.launch(headless=True,args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
                pagina=navegador.new_page(viewport={'width':1280,'height':1000})
                pagina.on('pageerror',lambda e:errores.append(str(e)))
                pagina.on('response',lambda r:fallos.append(r.url.removeprefix(base)) if r.status>=400 else None)
                def ruta(r):
                    if r.request.url.startswith(base+'/'):r.continue_()
                    else:externos.append(r.request.url);r.abort()
                pagina.route('**/*',ruta)
                for n,esperado in enumerate(cifras(),1):
                    assert pagina.goto(base+f'/booklet/graficas/escena-{n}.html').status==200
                    pagina.wait_for_selector('[data-estado="lista"]')
                    pagina.evaluate("document.fonts.load('20px Outfit')")
                    e=pagina.evaluate(f'window.evidenciaBooklet[{n}]')
                    assert e['d3']=='7.9.0' and abs(e['cifra']-esperado)<1e-10
                    assert e['filas']==len(tabla(copia/f'booklet/datos/escena-{n}.csv'))
                    assert e['cifra_formateada'] in pagina.locator('body').inner_text()
                    assert pagina.locator('svg').get_attribute('viewBox')
                    assert pagina.evaluate("document.fonts.check('20px Outfit')")
                    pagina.screenshot(path=str(evidencia/f'escena-{n}.png'),full_page=True)
                    pagina.set_viewport_size({'width':390,'height':844})
                    assert pagina.evaluate('document.documentElement.scrollWidth<=innerWidth')
                    pagina.set_viewport_size({'width':1280,'height':1000})
                    escenas.append(dict(escena=n,registros=e['filas'],cifra=e['cifra_formateada'],http=200))
                assert pagina.goto(base+'/booklet/').status==200
                pagina.wait_for_function("document.documentElement.dataset.listo==='si'")
                pagina.evaluate("document.fonts.load('20px Outfit')")
                assert pagina.locator('img').evaluate('i=>i.complete&&i.naturalWidth>0')
                pagina.emulate_media(media='print')
                pdf=Path(d)/'impresion.pdf'
                pagina.pdf(path=str(pdf),prefer_css_page_size=True,print_background=True)
                lector=PdfReader(pdf);assert len(lector.pages)==4
                texto=''.join(x.extract_text() for x in lector.pages)
                assert all(f'{v:,.2f}%' in texto for v in cifras())
                pagina.emulate_media(media='screen')
                assert pagina.goto(base+'/visor_lidar/').status==200
                pagina.wait_for_function('window.estadoVisor?.cargado')
                estado=pagina.evaluate('window.estadoVisor')
                meta=json.loads((copia/'visor_lidar/metadatos.json').read_text())
                assert estado['puntos']==meta['puntos_publicables'] and estado['errorWebGL']==0 and estado['exageracion']==1
                assert estado['sha256']==sha(copia/'visor_lidar/puntos.bin')
                pixeles=pagina.evaluate("""()=>{const c=document.querySelector('canvas'),g=c.getContext('webgl'),a=new Uint8Array(c.width*c.height*4);g.readPixels(0,0,c.width,c.height,g.RGBA,g.UNSIGNED_BYTE,a);let n=0;for(let i=0;i<a.length;i+=4)if(a[i+1]<180&&a[i+2]<200)n++;return n;}""")
                assert pixeles>1000
                pagina.locator('#clase').select_option('8');pagina.locator('#clase').dispatch_event('input')
                assert pagina.evaluate('window.estadoVisor.clase')==8
                pagina.locator('#restablecer').click()
                assert pagina.evaluate('window.estadoVisor.exageracion')==1
                pagina.screenshot(path=str(evidencia/'visor-lidar.png'),full_page=True)
                assert not errores and not fallos and not externos,(errores,fallos,externos)
                resultado=dict(resultado='APROBADO',aislamiento='Copia publicable sin laboratorio adyacente; HTTP raíz de copia; solicitudes externas bloqueadas',
                    navegador=navegador.version,pruebas_paquete_sin_site_packages=8,escenas=escenas,
                    paginas_impresion=len(lector.pages),visor=estado,pixeles_puntos=pixeles,
                    interacciones_visor=['clase 8','restablecer'],errores_javascript=errores,fallos_http=fallos,solicitudes_externas=externos)
                (evidencia/'navegador_aislado.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n')
                print(json.dumps(resultado,ensure_ascii=False,indent=2))
                navegador.close()
        finally:
            servidor.shutdown();servidor.server_close();hilo.join()


if __name__=='__main__':main()
