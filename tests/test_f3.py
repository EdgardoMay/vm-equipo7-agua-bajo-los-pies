"""Validación de la selección definitiva F3, independiente de su HTML."""
import csv
import hashlib
import json
import re
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from comun import REPO,LAB,DATOS,tabla,sha


class BookletF3(unittest.TestCase):
    def test_seleccion_final_solo_3105_y_sin_profundidad(self):
        origen=tabla(LAB/'logs/f3/estado_f2/escena-3.csv')
        final=tabla(DATOS/'escena-3.csv')
        self.assertEqual(final,[r for r in origen if r['nivel_geografico']=='acuifero' and r['codigo_territorial']=='3105'])
        self.assertFalse(any('profundidad' in r['indicador'] for r in final))
        ultimo=max((r for r in final if r['indicador']=='pozos_con_lectura'),key=lambda r:int(r['anio']))
        cobertura=next(r for r in final if r['indicador']=='cobertura_lecturas' and r['anio']==ultimo['anio'])
        self.assertLess(float(ultimo['valor']),int(ultimo['universo_pozos']))
        self.assertAlmostEqual(float(cobertura['valor']),100*float(ultimo['valor'])/int(ultimo['universo_pozos']),places=8)

    def test_tres_cifras_recalculadas_en_ficha(self):
        c1=tabla(DATOS/'escena-1.csv');c2=tabla(REPO/'docs/alternativas/escena-2-f16-10.csv') if (REPO/'docs/manifest_editorial.csv').exists() else tabla(DATOS/'escena-2.csv');c3=tabla(DATOS/'escena-3.csv')
        fosa=next(r for r in c1 if r['codigo_territorial']=='31' and r['destino_drenaje']=='fosa_tanque_septico')
        zu=next(r for r in c2 if r['clase_original']=='ZU')
        pozos=max((r for r in c3 if r['indicador']=='pozos_con_lectura'),key=lambda r:int(r['anio']))
        valores=[100*int(fosa['viviendas'])/int(fosa['viviendas_total']),100*float(zu['area_km2'])/float(zu['area_ambito_km2']),100*float(pozos['valor'])/int(pozos['universo_pozos'])]
        ficha=(REPO/'docs/alternativas/ficha_f46.md' if (REPO/'docs/manifest_editorial.csv').exists() else REPO/'booklet/ficha.md').read_text()
        cifras=json.loads((LAB/'logs/f3/cifras_principales.json').read_text())
        for valor,r in zip(valores,cifras):
            self.assertAlmostEqual(valor,r['valor'],places=10)
            self.assertIn(f'{valor:,.2f}%',ficha)
            self.assertIn(r['fuente_id'],ficha)
        self.assertIn('Data Visualization Team',ficha)

    def test_licencias_y_dependencias_fijadas(self):
        metadatos=json.loads((LAB/'raw/metadatos/f3/aguas_subterraneas_api.json').read_text())['result']
        self.assertEqual(metadatos['license_id'],'CC-BY-4.0')
        urls={r['url'] for r in metadatos['resources']}
        for id_ in ['R081','R082']:
            self.assertIn(next(r['url_oficial'] for r in tabla(REPO/'docs/catalogo_fuentes.csv') if r['fuente_id']==id_),urls)
        recursos=json.loads((LAB/'raw/metadatos/f3/recuperacion_recursos.json').read_text())
        for r in recursos:
            if r['ruta'].startswith('repo_publicable/booklet/assets/'):
                self.assertEqual(sha(REPO.parent/r['ruta']),r['sha256'])

    def test_sin_estadisticas_manuales_en_javascript_propio(self):
        cifras=json.loads((LAB/'logs/f3/cifras_principales.json').read_text())
        for p in (REPO/'booklet').rglob('*.js'):
            if p.name=='d3-7.9.0.min.js':
                continue  # Biblioteca original; sus APIs aleatorias no se usan.
            s=p.read_text()
            self.assertNotIn('Math.random',s)
            self.assertNotIn('file://',s)
            for c in cifras:self.assertNotIn(c['presentacion'].rstrip('%'),s,p.name)
        s=(REPO/'booklet/graficas/escenas.js').read_text()
        self.assertIn('D.csv(el.dataset.csv)',s)

    def test_esquema_final_privacidad_tamano_y_rutas(self):
        ids={r['fuente_id'] for r in tabla(REPO/'docs/catalogo_fuentes.csv')}
        for n in [1,2,3]:
            rows=tabla(DATOS/f'escena-{n}.csv')
            self.assertTrue(rows)
            self.assertTrue(all(None not in r and all(v is not None for v in r.values()) for r in rows))
            self.assertTrue(all(r['fuente_id'] in ids for r in rows))
            self.assertTrue(all(k.isascii() and k.lower()==k and ' ' not in k for k in rows[0]))
            self.assertFalse({'latitud','longitud','nom_pozo','titular','telefono'} & set(rows[0]))
        for p in (REPO/'booklet').rglob('*'):
            if not p.is_file():continue
            self.assertLess(p.stat().st_size,100*1024*1024)
            self.assertFalse(p.name.startswith(('SIMULADO_','sample_')))
            if p.suffix in ('.csv','.html','.md','.js','.css') and p.name!='d3-7.9.0.min.js':
                self.assertIsNone(re.search(r'/(?:home|Users)/[A-Za-z0-9_.-]+/',p.read_text()),p.name)


if __name__=='__main__':unittest.main(verbosity=2)
