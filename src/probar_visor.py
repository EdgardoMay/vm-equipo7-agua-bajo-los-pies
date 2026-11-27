"""Prueba Chromium local; servidor temporal cerrado al finalizar."""
import functools
import hashlib
import http.server
import json
import os
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright
from comun import REPO, LAB


def main():
    destino=LAB/'logs/f2'
    destino.mkdir(parents=True,exist_ok=True)
    handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(REPO/'visor_lidar'))
    servidor=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler)
    hilo=threading.Thread(target=servidor.serve_forever,daemon=True);hilo.start()
    url='http://127.0.0.1:'+str(servidor.server_port)+'/'
    errores=[]
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True,args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            page=browser.new_page(viewport={'width':1280,'height':860},device_scale_factor=1)
            page.on('pageerror',lambda e:errores.append(str(e)))
            response=page.goto(url)
            assert response.status==200
            page.wait_for_function('window.estadoVisor && window.estadoVisor.cargado',timeout=30000)
            inicial=page.evaluate('window.estadoVisor')
            assert inicial['errorWebGL']==0 and inicial['puntos']>0 and inicial['exageracion']==1
            def pixeles():
                return page.evaluate("""() => {const c=document.querySelector('canvas'),g=c.getContext('webgl');const a=new Uint8Array(c.width*c.height*4);g.readPixels(0,0,c.width,c.height,g.RGBA,g.UNSIGNED_BYTE,a);let n=0;for(let i=0;i<a.length;i+=4){if(a[i+1]<180&&a[i+2]<200)n++;}return n;}""")
            visibles=pixeles()
            assert visibles>1000
            png1=page.locator('canvas').screenshot()
            page.locator('#vertical').fill('5')
            page.locator('#vertical').dispatch_event('input')
            assert page.evaluate('window.estadoVisor.exageracion')==5
            png2=page.locator('canvas').screenshot()
            assert hashlib.sha256(png1).digest()!=hashlib.sha256(png2).digest()
            page.locator('#clase').select_option('8')
            page.locator('#clase').dispatch_event('input')
            assert page.evaluate('window.estadoVisor.clase')==8
            assert pixeles()>0
            page.locator('#restablecer').click()
            assert page.evaluate('window.estadoVisor.exageracion')==1
            page.screenshot(path=str(destino/'visor_lidar_escritorio.png'),full_page=True)
            page.set_viewport_size({'width':390,'height':844})
            page.screenshot(path=str(destino/'visor_lidar_movil.png'),full_page=True)
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert not errores,errores
            resultado=dict(resultado='APROBADO',http=200,estado_inicial=inicial,
                pixeles_de_puntos=visibles,interacciones=['exageración vertical','filtro de clase','restablecer'],
                navegador=browser.version,webgl='SwiftShader software en Chromium',
                limites='Prueba de render local; no AR ni dispositivo físico',errores_javascript=errores)
            (destino/'prueba_visor.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2))
            print(json.dumps(resultado,ensure_ascii=False,indent=2))
            browser.close()
    finally:
        servidor.shutdown();servidor.server_close();hilo.join()


if __name__=='__main__':
    main()
