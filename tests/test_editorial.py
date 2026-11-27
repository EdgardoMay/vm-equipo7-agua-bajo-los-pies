"""Pruebas de la revisión autorizada: mapa real, protección e interpretación."""
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from comun import REPO,entrada,capas,tabla,sha


class Editorial(unittest.TestCase):
    def test_mapa_reproduce_coordenadas_y_presencia_desde_original(self):
        p,_=entrada('R082');originales=[]
        for _,lector,wkt in capas(p):
            self.assertIn('WGS_1984',wkt)
            originales.extend((s.record.as_dict(),s.shape.points[0]) for s in lector.iterShapeRecords() if str(s.record.as_dict()['CVE_ACUI'])=='3105')
        originales.sort(key=lambda x:x[0]['NUM_POZO'])
        filas=tabla(REPO/'booklet/datos/escena-2.csv')
        self.assertEqual(len(filas),len(originales))
        self.assertEqual(len({r['NUM_POZO'] for r,_ in originales}),len(filas))
        for fila,(r,(lon,lat)) in zip(filas,originales):
            self.assertEqual(fila['longitud_aproximada'],f'{lon:.2f}')
            self.assertEqual(fila['latitud_aproximada'],f'{lat:.2f}')
            self.assertEqual(fila['lectura_disponible'],'si' if r['PNE_'+fila['anio']] is not None else 'no')
            self.assertEqual(fila['entidad'],r['NOM_EDO'])
        self.assertFalse({'NOM_POZO','NUM_POZO','LATITUD','LONGITUD','PNE_2025'} & set(filas[0]))

    def test_csv_uno_tres_y_visor_conservan_integridad(self):
        antes=json.loads((REPO/'docs/evidencias_editorial/estado_anterior.json').read_text())['archivos']
        for r in antes:
            if (REPO/'docs/manifest_f5a.csv').exists() and r['ruta'] in ('visor_lidar/index.html','visor_lidar/visor.css','visor_lidar/README.md'):
                continue  # F5-A modifica navegación secundaria/documentación, no nube o geografía.
            if r['ruta'].startswith('visor_lidar/') or r['ruta'] in ('booklet/datos/escena-1.csv','booklet/datos/escena-3.csv'):
                self.assertEqual(sha(REPO/r['ruta']),r['sha256'],r['ruta'])
        planb=next(r for r in antes if r['ruta']=='booklet/datos/escena-2.csv')
        self.assertEqual(sha(REPO/'docs/alternativas/escena-2-f16-10.csv'),planb['sha256'])

    def test_ficha_redondea_sin_alterar_datos(self):
        filas=tabla(REPO/'booklet/datos/escena-1.csv');ficha=(REPO/'booklet/ficha.md').read_text()
        for codigo in ('00','31'):
            r=next(r for r in filas if r['codigo_territorial']==codigo and r['destino_drenaje']=='fosa_tanque_septico')
            v=100*int(r['viviendas'])/int(r['viviendas_total'])
            self.assertIn(f'{v:.1f} %',ficha)
        for texto in ('CAPÍTULO 08','ACTO 4','Puente al Acto 5','¿Para quién está creciendo Mérida?','pendiente de revisión editorial'):
            self.assertIn(texto,ficha)

    def test_pdf_y_retroalimentacion_no_inventan_aprobacion(self):
        doc=(REPO/'docs/retroalimentacion_visualizacion_v1.md').read_text()
        for texto in ('histórica de V1','no han sido revisadas','parcialmente resuelta','resuelta','V2','F4.6'):
            self.assertIn(texto,doc)
        qa=json.loads((REPO/'docs/evidencias_editorial/navegador.json').read_text())
        self.assertEqual(qa['resultado'],'APROBADO')
        for pdf in qa['pdf']:
            self.assertEqual(pdf['paginas'],4);self.assertFalse(pdf['paginas_blancas'])
            self.assertTrue(all(n>100 for n in pdf['caracteres_por_pagina']))
        self.assertFalse(qa['errores_javascript']);self.assertFalse(qa['solicitudes_externas'])


if __name__=='__main__':unittest.main(verbosity=2)
