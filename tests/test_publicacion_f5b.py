"""Publicación real y QR exportado: no confundir con prueba física de celular."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
import numpy as np
import pypdfium2 as pdfium
from pypdf import PdfReader
import zxingcpp
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from auditoria_f4 import REPO,sha,tabla,ignorado


class PublicacionF5B(unittest.TestCase):
    def test_datos_etl_y_visor_originales_no_cambian(self):
        base=json.loads((REPO/'docs/evidencias_f5b/estado_anterior.json').read_text())['archivos']
        for r in base:
            if r['ruta']=='visor_lidar/README.md':continue  # Solo documenta las URL públicas reales.
            if r['ruta'].startswith('visor_lidar/') or r['ruta'].startswith('booklet/datos/escena-') or r['ruta'] in ('booklet/graficas/escenas.js','src/acuifero.py','src/drenaje.py','src/urbano.py','src/lidar.py'):
                self.assertEqual(sha(REPO/r['ruta']),r['sha256'],r['ruta'])

    def test_qr_svg_real_tamano_y_url(self):
        m=json.loads((REPO/'docs/qr_lidar_confirmado.json').read_text())
        publico=json.loads((REPO/'docs/evidencias_f5b/publico-inicial.json').read_text())
        self.assertEqual(m['url'],publico['base_url']+'visor_lidar/')
        self.assertEqual(sha(REPO/'booklet/img/qr-lidar.svg'),m['qr_sha256'])
        root=ET.parse(REPO/'booklet/img/qr-lidar.svg').getroot()
        for k in ('width','height'):self.assertGreaterEqual(float(root.attrib[k].removesuffix('mm')),28)
        self.assertEqual(m['margen_modulos'],4)
        self.assertIsNotNone(root.find('{http://www.w3.org/2000/svg}rect[@fill="white"]'))
        self.assertIn(m['url'],(REPO/'booklet/assets/qr-config.js').read_text())

    def test_qr_decodifica_desde_pdf_carta_de_cuatro_paginas(self):
        p=REPO/'booklet/capitulo-08.pdf';r=PdfReader(p)
        self.assertEqual(len(r.pages),4);self.assertTrue(all(len((p.extract_text() or '').strip())>100 for p in r.pages))
        self.assertAlmostEqual(float(r.pages[0].mediabox.width),612,places=1)
        self.assertAlmostEqual(float(r.pages[0].mediabox.height),792,places=1)
        doc=pdfium.PdfDocument(str(p));page=doc[0];bitmap=page.render(scale=300/72)
        try:lecturas=zxingcpp.read_barcodes(np.ascontiguousarray(bitmap.to_numpy()))
        finally:bitmap.close();page.close();doc.close()
        url=json.loads((REPO/'docs/qr_lidar_confirmado.json').read_text())['url']
        self.assertTrue(lecturas);self.assertTrue(all(r.text==url for r in lecturas))

    def test_revision_no_publicada_se_conserva_local(self):
        excluidos=tabla(REPO/'docs/exclusiones_publicacion_f5b.csv')
        rastreados=set(subprocess.run(['git','ls-files','-z'],cwd=REPO,capture_output=True,text=True,check=True).stdout.split('\0'))
        for r in excluidos:
            self.assertNotIn(r['ruta'],rastreados)
            self.assertTrue(ignorado(r['ruta']))
            self.assertEqual(sha(REPO/r['ruta']),r['sha256'])
        self.assertFalse(ignorado('booklet/capitulo-08.pdf'))

    def test_pruebas_publicas_y_fisicas_se_distinguen(self):
        q=json.loads((REPO/'docs/evidencias_f5b/qr-pdf.json').read_text())
        p=json.loads((REPO/'docs/evidencias_f5b/publico-inicial.json').read_text())
        self.assertEqual(q['resultado'],'APROBADO');self.assertEqual(p['resultado'],'APROBADO')
        self.assertEqual(q['prueba_fisica'],'PENDIENTE_USUARIO')
        self.assertTrue(all(r['texto']==q['url_codificada'] for r in q['lecturas_qr_pdf']))
        self.assertGreaterEqual(min(q['tamano_impreso'].values()),28)
        self.assertFalse(p['errores_javascript']);self.assertFalse(p['fallos_http']);self.assertFalse(p['solicitudes_externas'])


if __name__=='__main__':unittest.main(verbosity=2)
