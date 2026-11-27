"""Verificación real HTTPS de Pages; no sustituye el escaneo físico del QR."""
import argparse
import hashlib
import json
from datetime import datetime,timezone
from pathlib import Path
from playwright.sync_api import sync_playwright
from auditoria_f4 import REPO,sha,tabla


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--url',required=True);p.add_argument('--fase',choices=('inicial','final'),required=True)
    args=p.parse_args();base=args.url.rstrip('/')+'/'
    assert base.startswith('https://')
    out=REPO/'docs/evidencias_f5b' if args.fase=='inicial' else REPO.parent/'laboratorio_local/logs/f5b'
    out.mkdir(parents=True,exist_ok=True)
    errores,fallos,externos,recursos=[],[],[],[]
    with sync_playwright() as p:
        b=p.chromium.launch(headless=True,args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        page=b.new_page(viewport={'width':1280,'height':1000})
        page.on('pageerror',lambda e:errores.append(str(e)))
        page.on('response',lambda r:fallos.append(dict(url=r.url,status=r.status)) if r.status>=400 else None)
        def ruta(r):
            if r.request.url.startswith(base):r.continue_()
            else:externos.append(r.request.url);r.abort()
        page.route('**/*',ruta)
        paginas=[]
        for sufijo in ('','booklet/'):
            r=page.goto(base+sufijo,wait_until='networkidle',timeout=45000);assert r.status==200
            paginas.append(dict(url=base+sufijo,http=r.status))
            if sufijo:page.wait_for_function("document.documentElement.dataset.listo==='si'")
        escenas=[]
        for n in (1,2,3):
            r=page.goto(base+f'booklet/graficas/escena-{n}.html',wait_until='networkidle',timeout=45000);assert r.status==200
            page.wait_for_selector('[data-estado="lista"]');e=page.evaluate(f'window.evidenciaBooklet[{n}]')
            assert e['d3']=='7.9.0' and e['filas']==len(tabla(REPO/f'booklet/datos/escena-{n}.csv'))
            if n==2:
                assert page.locator('circle.pozo-regional').count()==413 and page.locator('circle.pozo-detalle').count()==61
                assert page.locator('circle.pozo-detalle[data-lectura="si"]').count()==3
            if n==3:assert e['pozos_total']==413 and e['pozos_con_lectura']==31
            escenas.append(dict(escena=n,titulo=page.locator('h2').inner_text(),filas=e['filas']))
        for relativo in ('booklet/datos/escena-1.csv','booklet/datos/escena-2.csv','booklet/datos/escena-3.csv','booklet/datos/contexto-pozos.geojson','booklet/assets/d3-7.9.0.min.js','visor_lidar/puntos.bin','visor_lidar/metadatos.json','visor_lidar/recursos/hells-bells-vista.png'):
            r=page.request.get(base+relativo,timeout=45000);assert r.status==200
            digest=hashlib.sha256(r.body()).hexdigest();assert digest==sha(REPO/relativo),relativo
            recursos.append(dict(ruta=relativo,http=200,sha256=digest,coincide_local=True))
        r=page.goto(base+'visor_lidar/',wait_until='networkidle',timeout=45000);assert r.status==200
        page.wait_for_function('window.estadoVisor?.cargado',timeout=45000);visor=page.evaluate('window.estadoVisor')
        assert visor['puntos']==39922 and visor['errorWebGL']==0 and visor['sha256']==sha(REPO/'visor_lidar/puntos.bin') and visor['exageracion']==1
        pixeles=page.evaluate("""()=>{const c=document.querySelector('canvas'),g=c.getContext('webgl'),a=new Uint8Array(c.width*c.height*4);g.readPixels(0,0,c.width,c.height,g.RGBA,g.UNSIGNED_BYTE,a);let n=0;for(let i=0;i<a.length;i+=4)if(a[i+1]<180&&a[i+2]<200)n++;return n;}""")
        assert pixeles>1000
        page.locator('#giro').fill('90');page.locator('#giro').dispatch_event('input')
        assert page.evaluate('window.estadoVisor.frames')>visor['frames'];page.locator('#restablecer').click()
        paginas.append(dict(url=base+'visor_lidar/',http=200))
        page.screenshot(path=str(out/f'visor-publico-{args.fase}.png'),full_page=True)
        r=page.goto(base+'visor_lidar/cenote.html',wait_until='networkidle',timeout=45000);assert r.status==200
        t=page.locator('body').inner_text();assert all(s in t for s in ('Quintana Roo','Universidad de Heidelberg','CC BY-SA 4.0','Esquema conceptual'))
        assert page.locator('.vista-modelo img').evaluate('i=>i.complete&&i.naturalWidth>0')
        paginas.append(dict(url=base+'visor_lidar/cenote.html',http=200))
        if args.fase=='final':
            page.goto(base+'booklet/',wait_until='networkidle',timeout=45000);page.wait_for_function("document.documentElement.dataset.listo==='si'")
            assert page.locator('#qr-lidar').is_visible()
            assert page.locator('#qr-lidar a').inner_text()==base+'visor_lidar/'
            assert page.locator('#qr-lidar img').evaluate('i=>i.complete&&i.naturalWidth>0')
            for relativo in ('booklet/img/qr-lidar.svg','booklet/assets/qr-config.js','booklet/capitulo-08.pdf'):
                r=page.request.get(base+relativo);assert r.status==200
                digest=hashlib.sha256(r.body()).hexdigest();assert digest==sha(REPO/relativo),relativo
                recursos.append(dict(ruta=relativo,http=200,sha256=digest,coincide_local=True))
        assert not errores and not fallos and not externos,(errores,fallos,externos)
        resultado=dict(resultado='APROBADO',fecha_utc=datetime.now(timezone.utc).isoformat(),fase=args.fase,base_url=base,paginas=paginas,escenas=escenas,recursos=recursos,visor=visor,pixeles_puntos=pixeles,
            navegador=b.version,errores_javascript=errores,fallos_http=fallos,solicitudes_externas=externos,prueba_fisica='PENDIENTE_USUARIO')
        (out/f'publico-{args.fase}.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n')
        print(json.dumps({k:v for k,v in resultado.items() if k not in ('recursos','escenas')},ensure_ascii=False,indent=2));b.close()


if __name__=='__main__':main()
