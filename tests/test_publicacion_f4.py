"""Pruebas del paquete transportable; no importa lectores ETL ni abre laboratorio."""
import json
import math
from collections import Counter
from pathlib import Path
import struct
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from auditoria_f4 import REPO,sha,tabla,cifras,dependencias,hallazgos,ignorado
from estado_f46 import verificar_fases


class PublicacionF4(unittest.TestCase):
    def test_congelacion_integra_f3(self):
        # F4.6 autoriza cuatro archivos del visor; el contrato estadístico F3 no cambia.
        verificar_fases()

    def test_tres_cifras_y_categorias_csv(self):
        ficha=(REPO/'booklet/ficha.md').read_text()
        for cifra in cifras():self.assertIn(f'{cifra:,.1f} %',ficha)
        claves={1:('codigo_territorial','destino_drenaje'),2:('registro',),3:('indicador','nivel_geografico','codigo_territorial','anio')}
        for n in (1,2,3):
            filas=tabla(REPO/f'booklet/datos/escena-{n}.csv')
            ids=[tuple(r[k] for k in claves[n]) for r in filas]
            self.assertEqual(len(ids),len(set(ids)))
            self.assertTrue(all(None not in r and all(v is not None for v in r.values()) for r in filas))
            self.assertFalse({'latitud','longitud','nom_pozo','nombre_persona','telefono','correo'} & set(filas[0]))
        d=tabla(REPO/'booklet/datos/escena-1.csv')
        for codigo in {r['codigo_territorial'] for r in d}:
            r=[x for x in d if x['codigo_territorial']==codigo]
            self.assertEqual(sum(int(x['viviendas']) for x in r),int(r[0]['viviendas_total']))
            for x in r:self.assertAlmostEqual(float(x['porcentaje']),100*int(x['viviendas'])/int(x['viviendas_total']),places=8)
        a=tabla(REPO/'booklet/datos/escena-3.csv')
        self.assertEqual({r['codigo_territorial'] for r in a},{'3105'})
        self.assertFalse(any('profundidad' in r['indicador'] or 'presion' in r['indicador'] for r in a))

    def test_fuentes_y_linaje_resuelven(self):
        catalogo={r['fuente_id']:r for r in tabla(REPO/'docs/catalogo_fuentes.csv')}
        fuentes=(REPO/'booklet/datos/FUENTES.md').read_text()
        linaje=tabla(REPO/'docs/linaje_datos.csv')
        for n in (1,2,3):
            p=REPO/f'booklet/datos/escena-{n}.csv'
            for sid in {r['fuente_id'] for r in tabla(p)}:
                self.assertIn(sid,catalogo);self.assertIn(sid,fuentes)
                self.assertEqual(len(catalogo[sid]['sha256']),64)
                self.assertTrue(catalogo[sid]['url_oficial'].startswith('https://'))
            self.assertTrue(any(r['ejecucion_id'].startswith(('F3-','EDITORIAL-')) and r['sha256_salida']==sha(p) for r in linaje))

    def test_dependencias_solo_paquete(self):
        self.assertTrue(dependencias())
        js=(REPO/'booklet/graficas/escenas.js').read_text()
        self.assertIn('D.csv(el.dataset.csv)',js)
        self.assertNotIn('Math.random',js)
        for v in cifras():self.assertNotIn(f'{v:.2f}',js)

    def test_escena_dos_no_crecimiento_aceptacion_pendiente(self):
        filas=tabla(REPO/'booklet/datos/escena-2.csv')
        self.assertEqual({r['codigo_acuifero'] for r in filas},{'3105'})
        self.assertNotIn('crecimiento',filas[0])
        self.assertIn('aceptación editorial PENDIENTE',(REPO/'README.md').read_text())
        self.assertIn('CONDICIONADA_EDITORIALMENTE',(REPO/'docs/estado_f3.csv').read_text())

    def test_lidar_binario_licencia_y_limites(self):
        m=json.loads((REPO/'visor_lidar/metadatos.json').read_text())
        p=REPO/'visor_lidar/puntos.bin';self.assertEqual(sha(p),m['sha256'])
        puntos=list(struct.iter_unpack('<ffff',p.read_bytes()))
        self.assertEqual(len(puntos),m['puntos_publicables'])
        self.assertEqual(len(puntos),math.ceil(m['puntos_originales']/m['paso']))
        self.assertTrue(all(math.isfinite(v) for r in puntos for v in r))
        self.assertEqual(dict(Counter(str(int(r[3])) for r in puntos)),m['clases'])
        self.assertEqual(m['licencia'],'CC BY 4.0')
        self.assertIn('no representa cuevas',' '.join((REPO/'visor_lidar/README.md').read_text().split()))
        self.assertIn('una adquisición',(REPO/'visor_lidar/README.md').read_text())
        for p in ('booklet/assets/D3-LICENSE.txt','booklet/assets/Outfit-OFL.txt','booklet/img/CREDITOS.md'):
            self.assertTrue((REPO/p).is_file())

    def test_privacidad_credenciales_y_peso(self):
        self.assertEqual(hallazgos(),[])

    def test_gitignore_excluye_laboratorio_y_permite_entrega(self):
        for p in ('raw/a.csv','laboratorio_local/raw/a.csv','.venv/lib/mod.py','node_modules/a.js','src/__pycache__/a.pyc','.env','nube.laz','a.zip','malla.glb','visor_lidar/otro.bin','.auditoria_temporal/a.txt'):
            self.assertTrue(ignorado(p),p)
        for p in ('booklet/datos/escena-1.csv','visor_lidar/puntos.bin','booklet/assets/outfit.ttf','booklet/img/relieve-lidar.png','src/comun.py','README.md'):
            self.assertFalse(ignorado(p),p)


if __name__=='__main__':unittest.main(verbosity=2)
