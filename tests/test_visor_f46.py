"""Proveniencia, límites narrativos y protección de la entrega estadística."""
import json
import math
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from auditoria_f4 import REPO,sha,tabla,dependencias
from estado_f46 import verificar_fases


class VisorF46(unittest.TestCase):
    def test_entrega_estadistica_intacta(self):
        if (REPO/'docs/manifest_editorial.csv').exists():
            verificar_fases()
            return  # La revisión editorial autoriza gráfica/texto y CSV2; protege CSV1/3 y todo el visor.
        anterior=json.loads((REPO/'docs/evidencias_f46/estado_anterior.json').read_text())
        for r in anterior['archivos']:
            if r['ruta'].startswith(('booklet/datos/','booklet/graficas/','booklet/assets/')) or r['ruta'] in ('booklet/ficha.md','booklet/index.html'):
                self.assertEqual(sha(REPO/r['ruta']),r['sha256'],r['ruta'])
        verificar_fases()

    def test_recorte_y_contorno_documentados(self):
        recursos=REPO/'visor_lidar/recursos'
        f=json.loads((recursos/'FUENTES_CONTEXTO.json').read_text())
        g=json.loads((recursos/'yucatan.geojson').read_text())
        b=json.loads((recursos/'envolvente-lidar.geojson').read_text())
        m=json.loads((REPO/'visor_lidar/metadatos.json').read_text())
        self.assertEqual(g['properties']['shapeISO'],'MX-YUC')
        self.assertEqual(f['contorno']['licencia'],'CC BY 3.0 IGO')
        self.assertIn('envolvente',b['properties']['tipo'])
        self.assertAlmostEqual(b['properties']['ancho_m'],m['extension_metros'][0])
        self.assertAlmostEqual(b['properties']['alto_m'],m['extension_metros'][1])
        self.assertEqual(b['geometry']['coordinates'][0][0],b['geometry']['coordinates'][0][-1])
        self.assertTrue(all(math.isfinite(v) for p in b['geometry']['coordinates'][0] for v in p))
        self.assertIn('N de cuadrícula',(REPO/'visor_lidar/index.html').read_text())

    def test_heidelberg_captura_autentica_no_malla_inventada(self):
        f=json.loads((REPO/'visor_lidar/recursos/FUENTES_CONTEXTO.json').read_text())['cenote']
        r=next(r for r in tabla(REPO/'docs/catalogo_fuentes.csv') if r['fuente_id']=='R022')
        self.assertEqual(sha(REPO/'visor_lidar/recursos/hells-bells-vista.png'),r['sha256'])
        self.assertEqual(f['sha256_preview'],r['sha256'])
        s=(REPO/'visor_lidar/cenote.html').read_text()
        for texto in ('Quintana Roo','Universidad de Heidelberg','CC BY-SA 4.0','malla interactiva pendiente','no corresponde al recorte LiDAR de Mérida'):
            self.assertIn(texto,s)

    def test_vulnerabilidad_sin_medicion_de_contaminacion(self):
        s=(REPO/'visor_lidar/cenote.html').read_text()
        for texto in ('Esquema conceptual; no representa una medición directa de contaminación en este cenote','Fosa / tanque','Roca kárstica','Infiltración','Acuífero /','No tenemos en los datos del proyecto una medición verificable'):
            self.assertIn(texto,s)
        self.assertNotIn('Math.random',s)

    def test_dependencias_del_nuevo_modulo_son_locales(self):
        refs=dependencias()
        self.assertTrue(any(r['archivo']=='visor_lidar/cenote.html' and r['recurso'].endswith('hells-bells-vista.png') for r in refs))
        self.assertTrue(any(r['recurso']=='recursos/mapa-yucatan.svg' for r in refs))


if __name__=='__main__':unittest.main(verbosity=2)
