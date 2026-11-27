"""Pruebas con originales reales F1 y cálculos independientes de los CSV."""
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys
import unittest
import numpy as np
import openpyxl
import laspy

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from comun import RAIZ, REPO, LAB, tabla, sha, capas


def producto_f2(path):
    """F3 conserva las salidas F2 antes de su selección editorial final."""
    snapshot=LAB/'logs/f3/estado_f2'/Path(path).name
    if Path(path).name in {'escena-1.csv','escena-2.csv','escena-3.csv'} and snapshot.is_file():
        return snapshot
    return Path(path)


class DatosF2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifiesto=json.loads((LAB/'logs/f2/ultima_ejecucion.json').read_text())
        cls.entradas={r['fuente_id']:RAIZ/r['ruta'] for r in cls.manifiesto['entradas']}
        cls.csvs={n:tabla(producto_f2(REPO/'booklet/datos'/f'escena-{n}.csv')) for n in [1,2,3]}

    def test_integridad_originales_y_productos(self):
        for r in self.manifiesto['entradas']+self.manifiesto['salidas']:
            self.assertEqual(sha(producto_f2(RAIZ/r['ruta'])),r['sha256'],r['ruta'])
        for r in tabla(REPO/'docs/archivos_recuperados_f1.csv'):
            self.assertEqual(sha(RAIZ/r['ruta_local']),r['sha256'])

    def test_esquemas_fuentes_privacidad_y_claves_unicas(self):
        claves={1:['codigo_territorial','destino_drenaje'],2:['serie','clase_original'],
                3:['indicador','nivel_geografico','codigo_territorial','anio']}
        for n,filas in self.csvs.items():
            self.assertTrue(filas)
            vistos=set()
            for r in filas:
                self.assertNotIn(None,r)
                self.assertTrue(all(v is not None for v in r.values()))
                self.assertTrue(all(k.isascii() and k.lower()==k and ' ' not in k for k in r))
                self.assertIn(r['fuente_id'],self.entradas)
                self.assertTrue(r['fecha_corte'] and r['unidad'])
                self.assertFalse({'latitud','longitud','nom_pozo','nombre_persona'} & set(r))
                key=tuple(r[k] for k in claves[n]); self.assertNotIn(key,vistos);vistos.add(key)
                for k in ('valor','porcentaje','area_km2','porcentaje_ambito'):
                    if k in r:self.assertTrue(math.isfinite(float(r[k])))

    def test_drenaje_recalculo_y_suma_estados(self):
        w=openpyxl.load_workbook(self.entradas['R076'],read_only=True,data_only=True)
        datos=[r for r in w['14'].iter_rows(values_only=True) if r[1:3]==('Total','Total') and isinstance(r[3],int)]
        nacional=next(r for r in datos if r[0]=='Estados Unidos Mexicanos')
        estados=[r for r in datos if r[0]!='Estados Unidos Mexicanos']
        self.assertEqual(sum(r[3] for r in estados),nacional[3])
        columnas={'red_publica':5,'fosa_tanque_septico':6,'barranca_grieta':7,'rio_lago_mar':8,'sin_drenaje':9,'no_especificado':10}
        for territorio,nombre in [('00','Estados Unidos Mexicanos'),('31','31 Yucatán')]:
            original=next(r for r in datos if r[0]==nombre)
            final=[r for r in self.csvs[1] if r['codigo_territorial']==territorio]
            self.assertEqual(sum(int(r['viviendas']) for r in final),original[3])
            self.assertAlmostEqual(sum(float(r['porcentaje']) for r in final),100,places=7)
            for r in final:
                self.assertEqual(int(r['viviendas']),original[columnas[r['destino_drenaje']]])
                self.assertAlmostEqual(float(r['porcentaje']),100*int(r['viviendas'])/original[3],places=8)
        w.close()

    def test_urbano_no_inventa_serie_de_crecimiento(self):
        auditoria=json.loads((LAB/'processed/f2/auditoria_cinco_series.json').read_text())
        self.assertEqual({r['serie'] for r in auditoria},{'I','II','III','IV','V'})
        self.assertTrue(all(r['comparacion_temporal'].startswith('BLOQUEADA') for r in auditoria))
        filas=self.csvs[2]
        self.assertEqual({r['serie'] for r in filas},{'V'})
        self.assertEqual({r['tipo_resultado'] for r in filas},{'alternativa_transversal_sin_crecimiento'})
        self.assertAlmostEqual(sum(float(r['porcentaje_ambito']) for r in filas),100,places=7)
        total=float(filas[0]['area_ambito_km2'])
        self.assertAlmostEqual(sum(float(r['area_km2']) for r in filas),total,places=7)
        self.assertTrue(all('cambio' not in k for k in filas[0]))
        self.assertEqual(sum(int(r['poligonos_originales']) for r in filas),next(r['filas'] for r in auditoria if r['serie']=='V'))
        for r in filas:
            self.assertAlmostEqual(float(r['porcentaje_ambito']),100*float(r['area_km2'])/total,places=7)

    def test_pozos_desde_original_y_mediana_sin_imputacion(self):
        for _,lector,_ in capas(self.entradas['R082']):
            originales=[r.as_dict() for r in lector.iterRecords()]
        verdaderos=[r for r in originales if str(r['CVE_ACUI'])=='3105']
        derivado=tabla(LAB/'processed/f2/pozos_3105_corregidos.csv')
        self.assertEqual({str(r['NUM_POZO']) for r in verdaderos},{r['NUM_POZO'] for r in derivado})
        self.assertTrue(all(r['CVE_ACUI']=='3105' for r in derivado))
        profundidad=tabla(LAB/'processed/f2/profundidad_3105_condicionada.csv')
        for r in profundidad:
            valores=[x['PNE_'+r['anio']] for x in verdaderos if x['PNE_'+r['anio']] is not None]
            self.assertEqual(int(r['pozos_con_lectura']),len(valores))
            self.assertEqual(int(r['pozos_sin_lectura'])+len(valores),len(verdaderos))
            if valores:self.assertEqual(float(r['mediana_pne']),statistics.median(valores))
        self.assertFalse(any('profundidad' in r['indicador'] for r in self.csvs[3]))
        for r in self.csvs[3]:
            if r['nivel_geografico']=='acuifero':
                self.assertEqual(r['codigo_territorial'],'3105')
                self.assertNotIn('presion',r['indicador'])

    def test_presion_recalculada_y_balance(self):
        originales=json.loads(self.entradas['R083'].read_text())
        for r in originales:
            f=next(x for x in self.csvs[3] if x['nivel_geografico']=='region_hidrologico_administrativa' and x['codigo_territorial']==r['clvrha'])
            self.assertAlmostEqual(float(f['valor']),100*r['voltotal']/r['aguarenov'],places=8)
            self.assertEqual(f['unidad'],'porcentaje')
            self.assertEqual(f['n_observaciones'],'')
        valores={r['indicador']:float(r['valor']) for r in self.csvs[3] if r['unidad']=='hm3_por_anio'}
        self.assertAlmostEqual(valores['recarga_media_anual']-valores['descarga_natural_comprometida']-
                               valores['volumen_extraccion_balance_veas'],valores['disponibilidad_media_anual'],places=6)

    def test_lidar_cada_punto_deriva_de_observacion(self):
        nube=laspy.read(self.entradas['LIDAR_OT_L1S446'])
        indices=np.load(LAB/'processed/f2/lidar_indices.npy',allow_pickle=False)
        transformacion=json.loads((LAB/'processed/f2/lidar_transformacion_privada.json').read_text())
        meta=json.loads((REPO/'visor_lidar/metadatos.json').read_text())
        binario=REPO/'visor_lidar/puntos.bin'
        datos=np.frombuffer(binario.read_bytes(),dtype='<f4').reshape((-1,4))
        observados=np.column_stack((nube.x,nube.y,nube.z))[indices]
        self.assertEqual(len(indices),len(datos))
        self.assertTrue(np.array_equal(indices,np.arange(0,len(nube.points),meta['paso'])))
        self.assertTrue(np.allclose(datos[:,:3]+np.array(transformacion['origen_utm_y_altura_m']),observados,atol=0.001,rtol=0))
        self.assertTrue(np.array_equal(datos[:,3],nube.classification[indices]))
        self.assertEqual(sha(binario),meta['sha256'])
        self.assertEqual(binario.stat().st_size,len(indices)*4*4)

    def test_linaje_y_documentacion_corresponden_a_productos(self):
        linaje=[r for r in tabla(REPO/'docs/linaje_datos.csv') if r['ejecucion_id']==self.manifiesto['ejecucion_id']]
        self.assertTrue(linaje)
        for out in self.manifiesto['salidas']:
            aristas=[r for r in linaje if r['ubicacion_salida']==out['ruta']]
            self.assertTrue(aristas,out['ruta'])
            for r in aristas:
                self.assertEqual(r['sha256_salida'],out['sha256'])
                self.assertEqual(sha(RAIZ/r['dataset_entrada']),r['sha256_entrada'])
        fuentes=(REPO/'booklet/datos/FUENTES.md').read_text()
        for filas in self.csvs.values():
            for sid in {r['fuente_id'] for r in filas}:self.assertIn(sid,fuentes)


if __name__=='__main__':
    unittest.main(verbosity=2)
