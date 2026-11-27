"""Inspección F1 de originales; genera evidencia técnica, no CSV de entrega.

PYTHONPATH=laboratorio_local/herramientas_python python3 -B repo_publicable/scripts/auditar_archivos_f1.py
"""
import csv
import hashlib
import io
import gzip
import json
import math
import statistics
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import laspy
import openpyxl
import rasterio
import shapefile
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'laboratorio_local/raw'
ORIGIN = RAW / 'repositorio_original'
LOG = ROOT / 'laboratorio_local/logs'


def layers(data, prefix=''):
    """Lee SHP anidados en memoria sin extraer ni alterar el ZIP."""
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if z.testzip() is not None:
            raise ValueError('CRC ZIP inválido')
        files = {name.replace('\\', '/'): z.read(name) for name in z.namelist()}
        for name, content in files.items():
            if name.lower().endswith('.zip'):
                yield from layers(content, prefix + name + '!')
            if name.lower().endswith('.shp'):
                stem = name[:-4]
                kwargs = {ext: io.BytesIO(files[stem + '.' + ext]) for ext in ['shp', 'dbf', 'shx'] if stem + '.' + ext in files}
                encoding = files.get(stem + '.cpg', b'cp1252').decode().strip().replace('UTF-8', 'utf-8')
                encoding = {'88591': 'iso-8859-1', '1252': 'cp1252', '65001': 'utf-8'}.get(encoding, encoding)
                reader = shapefile.Reader(**kwargs, encoding=encoding, encodingErrors='replace')
                yield prefix + name, reader, files.get(stem + '.prj', b'').decode(errors='replace')
                reader.close()


def main():
    LOG.mkdir(parents=True, exist_ok=True)
    result = {'fecha_utc': datetime.now(timezone.utc).isoformat(), 'csv': [], 'zip': [], 'xlsx': [], 'lidar': []}
    result['script_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    manifest = list(csv.DictReader((ORIGIN / 'manifest.csv').open()))
    result['hashes'] = []
    for r in manifest:
        p = ORIGIN / r['file']
        if p.is_file():
            digest = hashlib.sha256(p.read_bytes()).hexdigest()
            result['hashes'].append(dict(archivo=r['file'], sha256=digest, coincide=digest == r['sha256']))
    for p in ORIGIN.rglob('*.csv'):
        if p.name == 'manifest.csv':
            continue
        with p.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        result['csv'].append(dict(archivo=str(p.relative_to(RAW)), columnas=reader.fieldnames, filas=len(rows),
                                  vacios={k: sum(r.get(k) in ('', None) for r in rows) for k in reader.fieldnames}))
    for p in sorted(ORIGIN.rglob('*.zip')):
        zresult = dict(archivo=str(p.relative_to(RAW)), capas=[])
        with zipfile.ZipFile(p) as z:
            zresult.update(crc_ok=z.testzip() is None, archivos=z.namelist())
        for name, r, prj in layers(p.read_bytes()):
            fields = [x[0] for x in r.fields[1:]]
            records = [x.as_dict() for x in r.iterRecords()]
            info = dict(capa=name, tipo_geometria=r.shapeTypeName, filas=len(records), columnas=fields,
                        bbox=list(r.bbox), crs_wkt=prj or 'NO_INCLUIDO',
                        valores_faltantes={k: sum(x[k] is None or x[k] == '' for x in records) for k in fields})
            info['geometrias_leidas'] = sum(1 for _ in r.iterShapes())
            if 'red_piezometrica' in p.name:
                relevant = [x for x in records if str(x.get('CVE_ACUI', '')).lstrip('0') == '3105']
                yuc = [x for x in records if str(x.get('CVE_EDO', '')).lstrip('0') == '31']
                peninsula = [x for x in records if str(x.get('CVE_EDO', '')).lstrip('0') in ('4', '23', '31')]
                years = [k for k in fields if k.startswith('PNE_')]
                info.update(pozos_acuifero_3105=len(relevant), pozos_yucatan=len(yuc), pozos_tres_estados=len(peninsula),
                            acuiferos_tres_estados=dict(Counter(str(x.get('CVE_ACUI')) for x in peninsula)),
                            yucatan_por_anio={k: {'n': len(v), 'mediana': statistics.median(v) if v else None}
                                            for k in years if (v := [x[k] for x in yuc if isinstance(x[k], (int, float))])},
                            muestra_sin_coordenadas=[{k: x[k] for k in fields if k not in ('LATITUD', 'LONGITUD', 'NOM_POZO')} for x in yuc[:1]])
                derived = ORIGIN / '05_public_replacement/conagua_extraccion_monitoreo/piezometria_acuifero_3105_peninsula_1996_2025.csv'
                dr = list(csv.DictReader(derived.open()))
                info['derivado_filas'] = len(dr)
                info['derivado_acuiferos'] = dict(Counter(x['CVE_ACUI'] for x in dr))
            elif 'disponibilidad' in p.name:
                info['registro_3105'] = [x for x in records if any(str(v) == '3105' for v in x.values())]
            else:
                info['muestra_atributos'] = records[:2]
                info['valores_categoricos'] = {k: dict(Counter(str(x[k]) for x in records).most_common(40))
                                               for k in fields if any(t in k.upper() for t in ['DESCR', 'CLAVE', 'TIPO', 'VEGET', 'SUELO', 'SIMB'])}
            zresult['capas'].append(info)
        result['zip'].append(zresult)
    p = ORIGIN / '09_INEGI/censo2020_tabulados_vivienda/cpv2020_b_eum_16_vivienda.xlsx'
    w = openpyxl.load_workbook(p, read_only=True, data_only=True)
    rows = [r for r in w['14'].iter_rows(values_only=True) if r[0] in ['Estados Unidos Mexicanos', '31 Yucatán'] and r[1:3] == ('Total', 'Total')]
    for row in rows:
        total, con, red, fosa, barranca, rio, sin, ne = row[3:11]
        result['xlsx'].append(dict(archivo=p.name, hoja='14', territorio=row[0], total=total, con_drenaje=con,
                                   red_publica=red, fosa=fosa, barranca=barranca, rio=rio, sin_drenaje=sin,
                                   no_especificado=ne, suma_destinos_ok=red+fosa+barranca+rio == con,
                                   suma_total_ok=con+sin+ne == total, porcentaje_red=100*red/total,
                                   porcentaje_fosa=100*fosa/total, porcentaje_sin=100*sin/total))
    result['comparacion_drenaje_derivado'] = []
    derived = list(csv.DictReader((ORIGIN / '09_INEGI/censo2020_tabulados_vivienda/censo2020_drenaje_lugar_desalojo_por_entidad.csv').open(encoding='utf-8-sig')))
    for row in result['xlsx']:
        match = next(r for r in derived if r['entidad'] == row['territorio'])
        result['comparacion_drenaje_derivado'].append(dict(territorio=row['territorio'],
            conteos_coinciden=all(int(match[a])==row[b] for a,b in [('viviendas_total','total'),('red_publica','red_publica'),('fosa_tanque_septico','fosa'),('sin_drenaje','sin_drenaje')]),
            porcentaje_red_derivado=match['pct_red_publica'],porcentaje_red_calculado=row['porcentaje_red']))
    p = ORIGIN / '09_INEGI/censo2020_tabulados_vivienda/cpv2020_b_yuc_16_vivienda.xlsx'
    w = openpyxl.load_workbook(p, read_only=True, data_only=True)
    result['xlsx_hojas_yucatan'] = {s.title: list(s.iter_rows(min_row=4,max_row=4,values_only=True))[0][0] for s in w.worksheets[1:]}
    for p in sorted((RAW / 'lidar').iterdir()):
        if not p.name.endswith(('.laz', '.las.gz')):
            continue
        input_data = io.BytesIO(gzip.decompress(p.read_bytes())) if p.name.endswith('.gz') else p
        with laspy.open(input_data) as f:
            header = f.header
            count = 0; classes = Counter(); finite = True
            for points in f.chunk_iterator(100000):
                count += len(points)
                classes.update(map(int, points.classification))
                finite &= all(math.isfinite(float(v)) for dim in [points.x, points.y, points.z] for v in dim)
            result['lidar'].append(dict(archivo=str(p.relative_to(RAW)), firma='LASF',
                                        version=str(header.version), formato_punto=header.point_format.id,
                                        comprimido=header.are_points_compressed, puntos_cabecera=header.point_count,
                                        puntos_leidos=count, clases=dict(classes), finitos=finite,
                                        escalas=list(header.scales), offsets=list(header.offsets),
                                        minimos=list(header.mins), maximos=list(header.maxs),
                                        fecha_creacion=str(header.creation_date), sistema=header.system_identifier,
                                        software=header.generating_software,
                                        vlrs=[dict(usuario=v.user_id,id=v.record_id,descripcion=v.description) for v in header.vlrs]))
            result['lidar'][-1]['crs_wkt'] = [v.string for v in header.vlrs if hasattr(v, 'string')]
    p = ORIGIN / '02_LiDAR/inegi_mde_10k/mdt_5m_bil/F16C52A2_MDT_5m_b.zip'
    extracted = ROOT / 'laboratorio_local/staging/inspeccion_f1/mdt_inegi'
    extracted.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(p) as z:
        for name in z.namelist():
            if name.endswith(('.bil', '.hdr', '.prj', '.stx', '.aux.xml')):
                dest = extracted / name.replace('\\', '/').split('/')[-1]
                data = z.read(name)
                if not dest.exists():
                    with dest.open('xb') as out:
                        out.write(data)
                elif dest.read_bytes() != data:
                    raise ValueError('Extracción previa difiere: ' + dest.name)
    with rasterio.open(extracted / 'f16c52a2_mt.bil') as src:
        a = src.read(1, masked=True)
        result['mdt_inegi'] = dict(driver=src.driver, ancho=src.width, alto=src.height,
                                  bandas=src.count, tipo=src.dtypes, crs=str(src.crs), resolucion=src.res,
                                  nodata=src.nodata, celdas_validas=int(a.count()),
                                  minimo=float(a.min()), maximo=float(a.max()),
                                  extraidos=[dict(archivo=str(f.relative_to(ROOT)),bytes=f.stat().st_size,
                                                  sha256=hashlib.sha256(f.read_bytes()).hexdigest())
                                             for f in sorted(extracted.iterdir())])
    p = ORIGIN / '01_AR_cenotes/hells_bells/hells_bells_model_preview.png'
    with rasterio.open(p) as src:
        result['preview_hells_bells'] = dict(driver=src.driver,ancho=src.width,alto=src.height,bandas=src.count,
                                             lectura_ok=bool(src.read().size))
    for p in ORIGIN.rglob('*.kmz'):
        with zipfile.ZipFile(p) as z:
            result['kmz'] = dict(archivo=p.name, crc_ok=z.testzip() is None, archivos=z.namelist())
    for p in [ROOT / 'Plan_Booklet_Visual_Modeling V4.pdf'] + list(ORIGIN.rglob('*.pdf')):
        reader = PdfReader(p)
        text = '\n'.join(page.extract_text() for page in reader.pages)
        (LOG / (p.stem + '.txt')).write_text(text, encoding='utf-8')
    result['presion'] = json.loads((ORIGIN / '04_web_scraping/conagua_sina/SINA_gradoPresion_RHA_2023_raw.json').read_text())
    result['presion_recalculada'] = [dict(rha=r['rha'],anio=r['anio'],valor_declarado=r['grado'],
                                        valor_recalculado=100*r['voltotal']/r['aguarenov'],
                                        coincide_dos_decimales=round(100*r['voltotal']/r['aguarenov'],2)==r['grado']) for r in result['presion']]
    path = LOG / 'validacion_archivos_f1.json'
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2, default=str), encoding='utf-8')
    print('EVIDENCIA',path.relative_to(ROOT),'bytes',path.stat().st_size)
    print('HASHES',len(result['hashes']),'coinciden',sum(x['coincide'] for x in result['hashes']))
    print('DRENAJE',json.dumps(result['xlsx'],ensure_ascii=False))
    print('LIDAR',json.dumps(result['lidar'],ensure_ascii=False))


if __name__ == '__main__':
    main()
