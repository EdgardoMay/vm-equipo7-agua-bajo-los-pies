"""Exporta el PDF definitivo y decodifica su QR desde páginas rasterizadas."""
import functools
import http.server
import json
import threading
from datetime import datetime,timezone
import numpy as np
import pypdfium2 as pdfium
from pypdf import PdfReader
from playwright.sync_api import sync_playwright
import zxingcpp
from auditoria_f4 import REPO,sha


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass


def main():
    info=json.loads((REPO/'docs/qr_lidar_confirmado.json').read_text())
    url=info['url'];dest=REPO/'booklet/capitulo-08.pdf'
    out=REPO/'docs/evidencias_f5b';out.mkdir(exist_ok=True)
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(REPO)));t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
    base=f'http://127.0.0.1:{s.server_port}/';errores,externos,fallos=[],[],[]
    try:
        with sync_playwright() as p:
            b=p.chromium.launch(headless=True,args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            page=b.new_page(viewport={'width':1280,'height':1000})
            page.on('pageerror',lambda e:errores.append(str(e)))
            page.on('response',lambda r:fallos.append(dict(url=r.url,status=r.status)) if r.status>=400 else None)
            def ruta(r):
                if r.request.url.startswith(base):r.continue_()
                else:externos.append(r.request.url);r.abort()
            page.route('**/*',ruta)
            assert page.goto(base+'booklet/',wait_until='networkidle').status==200
            page.wait_for_function("document.documentElement.dataset.listo==='si'");page.evaluate("document.fonts.load('20px Outfit')")
            img=page.locator('#qr-lidar img');assert img.is_visible() and img.evaluate('i=>i.complete&&i.naturalWidth>0')
            assert page.locator('#qr-lidar a').inner_text()==url and page.locator('#qr-lidar a').get_attribute('href')==url
            assert page.locator('#qr-lidar').evaluate('el=>el.closest(".anexo")!==null')
            assert 'NASA G-LiHT / Britton / OpenTopography' in page.locator('.anexo').inner_text() and 'CC BY 4.0' in page.locator('.anexo').inner_text()
            page.emulate_media(media='print')
            tamano=img.evaluate('i=>({ancho_mm:i.getBoundingClientRect().width*25.4/96,alto_mm:i.getBoundingClientRect().height*25.4/96})')
            assert min(tamano.values())>=28,tamano
            page.pdf(path=str(dest),prefer_css_page_size=True,print_background=True)
            pdf=PdfReader(dest);textos=[(p.extract_text() or '').strip() for p in pdf.pages]
            assert len(textos)==4 and all(len(t)>100 for t in textos),list(map(len,textos))
            assert all('CAPÍTULO08' in ''.join(t.split()) for t in textos)
            assert 'Acto 5' in textos[-1]
            assert abs(float(pdf.pages[0].mediabox.width)-612)<1 and abs(float(pdf.pages[0].mediabox.height)-792)<1
            assert any(url in ''.join(x.split()) for x in textos),'La URL legible no está en el texto del PDF'
            page.emulate_media(media='screen');page.screenshot(path=str(out/'booklet-con-qr.png'),full_page=True)
            page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert not errores and not fallos and not externos,(errores,fallos,externos)
            b.close()
    finally:s.shutdown();s.server_close();t.join()
    documento=pdfium.PdfDocument(str(dest));lecturas=[]
    for i in range(len(documento)):
        pagina=documento[i];bitmap=pagina.render(scale=300/72)
        imagen=np.ascontiguousarray(bitmap.to_numpy())
        encontrados=zxingcpp.read_barcodes(imagen)
        for r in encontrados:lecturas.append(dict(pagina=i+1,texto=r.text,formato=str(r.format)))
        bitmap.close();pagina.close()
    documento.close()
    assert lecturas and all(r['texto']==url for r in lecturas),lecturas
    assert any(r['pagina']==1 for r in lecturas),'El QR debe quedar junto al LiDAR en portada'
    resultado=dict(resultado='APROBADO',fecha_utc=datetime.now(timezone.utc).isoformat(),url_codificada=url,pdf='booklet/capitulo-08.pdf',pdf_sha256=sha(dest),
        paginas=4,formato='carta 612×792 pt',caracteres_por_pagina=list(map(len,textos)),paginas_blancas=[],tamano_impreso=tamano,
        svg_tamano_mm=info['tamano_mm'],margen_modulos=info['margen_modulos'],lecturas_qr_pdf=lecturas,decodificador='zxing-cpp',rasterizado_ppp=300,
        errores_javascript=errores,fallos_http=fallos,solicitudes_externas=externos,prueba_fisica='PENDIENTE_USUARIO')
    (out/'qr-pdf.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(resultado,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
