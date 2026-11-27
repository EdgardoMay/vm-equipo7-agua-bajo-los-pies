"""Contratos F5-A: CSV preservados, alcance editorial, Pages y preparación QR."""
import json
import math
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from auditoria_f4 import REPO,tabla,sha,dependencias
from generar_qr_lidar import validar_url,svg_qr


class F5A(unittest.TestCase):
    def test_tres_csv_y_nube_sin_cambios(self):
        antes=json.loads((REPO/'docs/evidencias_f5a/estado_anterior.json').read_text())['archivos']
        for r in antes:
            if r['ruta'].startswith('booklet/datos/escena-') or r['ruta'] in ('visor_lidar/puntos.bin','visor_lidar/metadatos.json'):
                self.assertEqual(sha(REPO/r['ruta']),r['sha256'])

    def test_disponibilidad_y_corte_salen_del_csv(self):
        filas=tabla(REPO/'booklet/datos/escena-3.csv')
        r=next(r for r in filas if r['indicador']=='disponibilidad_media_anual')
        self.assertEqual(r['codigo_territorial'],'3105');self.assertEqual(r['unidad'],'hm3_por_anio')
        self.assertEqual(r['fecha_corte'],'2022-12-30 (publicación 2023-11-09)')
        v={r['indicador']:float(r['valor']) for r in filas if r['unidad']=='hm3_por_anio'}
        self.assertAlmostEqual(v['recarga_media_anual']-v['descarga_natural_comprometida']-v['volumen_extraccion_balance_veas'],float(r['valor']))
        self.assertIn(f"{float(r['valor']):,.1f}",(REPO/'booklet/ficha.md').read_text())
        self.assertNotIn(f"{float(r['valor']):.1f}",(REPO/'booklet/graficas/escenas.js').read_text())

    def test_feedback_nuevo_distingue_titulos_y_ambitos(self):
        qa=json.loads((REPO/'docs/evidencias_f5a/navegador.json').read_text())
        self.assertEqual(len(set(qa['titulos'])),3)
        self.assertIn('3 de 61',qa['titulos'][1])
        self.assertIn('disponibilidad administrativa',qa['titulos'][2])
        self.assertIn('volumen de extracción de aguas subterráneas',(REPO/'booklet/ficha.md').read_text())
        self.assertIn('relieve relativamente plano',(REPO/'booklet/index.html').read_text())

    def test_pages_y_recursos_son_estaticos(self):
        self.assertEqual((REPO/'.nojekyll').read_bytes(),b'')
        self.assertTrue((REPO/'index.html').is_file());self.assertTrue(dependencias())
        for c in ('booklet','visor_lidar'):
            for p in (REPO/c).rglob('*.html'):
                s=p.read_text();self.assertNotIn('http://localhost',s);self.assertNotIn('http://127.0.0.1',s)
        qa=json.loads((REPO/'docs/evidencias_f5a/navegador.json').read_text())
        self.assertTrue(qa['ruta_proyecto_verificada']);self.assertFalse(qa['fallos_http']);self.assertFalse(qa['solicitudes_externas'])

    def test_qr_rechaza_local_y_destinos_no_confirmables(self):
        for url in ('http://localhost/visor_lidar/','https://127.0.0.1/visor_lidar/','https://192.168.0.2/visor_lidar/','https://[::1]/visor_lidar/','https://example.com/proyecto/visor_lidar/','https://sitio.invalid/visor_lidar/','https://usuario.github.io/proyecto/cenote.html','https://' + 'usuario:clave@dominio.mx/visor_lidar/'):
            with self.assertRaises(ValueError):validar_url(url)

    def test_codificador_qr_margen_y_tamano_sin_url_publica(self):
        # QR de texto en memoria: no crea archivo ni codifica una URL hipotética.
        datos,meta=svg_qr('PRUEBA TECNICA UPY')
        root=ET.fromstring(datos)
        self.assertGreaterEqual(float(root.attrib['width'].removesuffix('mm')),20)
        self.assertEqual(meta['margen_modulos'],4);self.assertGreaterEqual(meta['simbolo_mm'],20)
        self.assertEqual(meta['correccion'],'M')
        self.assertIsNotNone(root.find('{http://www.w3.org/2000/svg}rect[@fill="white"]'))
        import segno
        matriz=list(segno.make_qr('PRUEBA TECNICA UPY',error='m',boost_error=False).matrix_iter(border=4))
        self.assertTrue(all(not any(r) for r in matriz[:4]+matriz[-4:]))
        self.assertTrue(all(not any(r[:4]) and not any(r[-4:]) for r in matriz))

    def test_qr_publico_sigue_pendiente_y_pdf_sin_blancos(self):
        if (REPO/'docs/manifest_f5b.csv').exists():
            self.assertTrue((REPO/'booklet/img/qr-lidar.svg').is_file())
            self.assertTrue((REPO/'booklet/assets/qr-config.js').is_file())
        else:
            self.assertFalse((REPO/'booklet/img/qr-lidar.svg').exists())
            self.assertFalse((REPO/'booklet/assets/qr-config.js').exists())
        qa=json.loads((REPO/'docs/evidencias_f5a/navegador.json').read_text())
        self.assertEqual(qa['pdf']['paginas'],4);self.assertFalse(qa['pdf']['paginas_blancas'])
        self.assertGreaterEqual(qa['tamano_qr_css_mm'],20)


if __name__=='__main__':unittest.main(verbosity=2)
