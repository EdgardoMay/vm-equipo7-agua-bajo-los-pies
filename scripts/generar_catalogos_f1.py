"""Genera inventario de auditoría, no datos normalizados del booklet.

Conserva separados metadatos declarados, observados y validación metodológica.
"""
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'laboratorio_local/raw'
DOCS = ROOT / 'repo_publicable/docs'
LOG = ROOT / 'laboratorio_local/logs'
SHA = 'bcf3552537f0c401e4b0d714c746d076e3c09d7d'
REPO = 'https://github.com/Audileleach/Water_situation_Sources'
NOW = datetime.now(timezone.utc).isoformat()
P = 'PENDIENTE'


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write_csv(name, columns, rows):
    with (DOCS / name).open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=columns, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def classify(path, url):
    """Asignación conservadora por procedencia; nunca por ubicación geográfica sola."""
    if 'SIMULADO_' in path:
        return 'EXCLUIDA_SIMULACIONES', 'Equipo recolector original (simulación)', 'otro', 'propia', 'simulacion', 'NO_APLICA'
    rules = [
        ('censo2020', 'INEGI_CENSO2020', 'INEGI', 'federal', 'federal'),
        ('uso_suelo_inegi', 'INEGI_USV', 'INEGI', 'federal', 'federal'),
        ('inegi_mde_10k', 'INEGI_MDT_FOTOGRAMETRIA', 'INEGI', 'federal', 'federal;lidar_ar'),
        ('nasa_gliht', 'NASA_AMIGACARB2013', 'NASA Goddard', 'otro', 'lidar_ar'),
        ('red_piezometrica', 'CONAGUA_PIEZOMETRIA2025', 'CONAGUA', 'federal', 'federal'),
        ('piezometria_', 'CONAGUA_PIEZOMETRIA2025', 'CONAGUA', 'federal', 'federal'),
        ('disponibilidad_agua', 'CONAGUA_DISPONIBILIDAD2023', 'CONAGUA', 'federal', 'federal'),
        ('cngmd2025', 'INEGI_CNGMD2025', 'INEGI', 'federal', 'federal'),
        ('renameca', 'CONAGUA_RENAMECA', 'CONAGUA', 'federal', 'federal'),
        ('conagua_sina', 'CONAGUA_SINA2023', 'CONAGUA', 'federal', 'federal'),
        ('SINA_', 'CONAGUA_SINA2023', 'CONAGUA', 'federal', 'federal'),
        ('boletines/', 'SIEGY_BOLETINES', 'Gobierno de Yucatán / SIEGY', 'estatal', 'estatal'),
        ('anillo_de_cenotes', 'SDS_ANILLO_CENOTES', 'SDS Yucatán', 'estatal', 'estatal'),
        ('proyecto_saneamiento', 'SDS_SANEAMIENTO_CENOTES', 'SDS Yucatán', 'estatal', 'estatal'),
        ('geoportal_merida_catalogo', 'AYUNTAMIENTO_CATALOGO', 'Ayuntamiento de Mérida', 'municipal', 'local'),
        ('japay_noticias', 'JAPAY_NOTICIAS', 'JAPAY', 'estatal', 'estatal;scraping'),
        ('diario_yucatan', 'DIARIO_YUCATAN_NOTICIAS', 'Diario de Yucatán', 'otro', 'local;scraping'),
        ('PANGAEA_', 'HELLS_BELLS_GEOQUIMICA', 'Schorndorf et al. / PANGAEA', 'academia', ''),
        ('hells_bells/', 'HELLS_BELLS_MALLA', 'Universidad de Heidelberg', 'academia', 'lidar_ar'),
        ('drought_monitor_smn', 'SMN_SEQUIA', 'SMN / CONAGUA', 'federal', 'federal'),
        ('hidrografia_red', 'INEGI_HIDROGRAFIA', 'INEGI', 'federal', 'federal'),
        ('CENAPRED_', 'CENAPRED_INUNDACION2015', 'CENAPRED', 'federal', 'federal'),
        ('cenapred_', 'CENAPRED_INUNDACION2015', 'CENAPRED', 'federal', 'federal'),
        ('reserva_cuxtal_osm', 'OSM_CUXTAL', 'OpenStreetMap contributors', 'otro', ''),
        ('cenotes_inegi_toponimia', 'INEGI_OSM_CENOTES_MEZCLA', 'INEGI y OpenStreetMap contributors', 'otro', ''),
        ('SEMARNAT_2023', 'SEMARNAT_PORCICOLA2023', 'SEMARNAT', 'federal', 'federal'),
        ('greenpeace_2026', 'GREENPEACE_INFORME2026', 'Greenpeace México', 'ONG', ''),
        ('censo_agropecuario', 'INEGI_CA2022', 'INEGI', 'federal', 'federal'),
        ('cerdos_por_', 'INEGI_CA2022', 'INEGI', 'federal', 'federal'),
        ('denue', 'INEGI_DENUE', 'INEGI', 'federal', 'federal'),
        ('puuc_plosone', 'PUUC_RINGLE2021', 'Ringle et al.', 'academia', 'lidar_ar'),
        ('conagua_inventario', 'CONAGUA_PTAR2020', 'CONAGUA', 'federal', 'federal'),
    ]
    for needle, group, producer, level, cats in rules:
        if needle.lower() in path.lower():
            nature = 'derivado_tercero' if url.lower().startswith('derived') else 'oficial' if level in ('federal', 'estatal', 'municipal') else 'tercero'
            return group, producer, level, cats, nature, 'REVISAR_POR_RECURSO'
    return 'PENDIENTE_' + path.split('/')[0], P, 'otro', '', 'PENDIENTE', P


def main():
    DOCS.mkdir(parents=True, exist_ok=True)
    manifest = list(csv.DictReader((RAW / 'repositorio_original/manifest.csv').open()))
    evidence = json.loads((LOG / 'validacion_archivos_f1.json').read_text())
    checked = {r['archivo'] for r in evidence['hashes'] if r['coincide']}
    logs = [json.loads(line) for line in (LOG / 'recuperacion_f1.jsonl').read_text().splitlines()]
    logpaths = {r['ruta_local']: r for r in logs}
    tree = json.loads((RAW / 'metadatos/arbol_repositorio.json').read_text())
    treepaths = {x['path'] for x in tree['tree'] if x['type'] == 'blob'}
    catalog = []
    ids = {}
    for i, r in enumerate(manifest, 1):
        path = r['file']; group, producer, level, cats, nature, independence = classify(path, r['url'])
        justifications = {
            'INEGI_CENSO2020': 'Una operación censal de vivienda; todas sus distribuciones y derivados cuentan una vez',
            'INEGI_USV': 'Cartografía temática de interpretación de imágenes; cinco series agrupadas conservadoramente; distinta del Censo y red de pozos',
            'INEGI_MDT_FOTOGRAMETRIA': 'Captura fotogramétrica óptica; familia distinta de NASA LiDAR y del modelo subacuático',
            'CONAGUA_PIEZOMETRIA2025': 'Mediciones de red de pozos; distintas de Censo, cartografía USV y captura fotogramétrica',
            'NASA_AMIGACARB2013': 'Misma campaña/captura que reprocesamiento OpenTopography; una sola familia',
            'CONAGUA_DISPONIBILIDAD2023': 'Balance derivado; independencia respecto a insumos SINA/REPDA pendiente, no se añade a cuota estricta',
            'CONAGUA_SINA2023': 'Producto de indicadores con posibles insumos compartidos; independencia respecto a balance pendiente',
        }
        independence = justifications.get(group, independence)
        source_id = f'R{i:03d}'; ids[path] = source_id
        p = RAW / 'repositorio_original' / path
        official = RAW / 'origenes_oficiales' / path
        ext = Path(path).suffix.lstrip('.')
        modality = 'tabular' if ext in ('csv', 'xlsx', 'xlsb', 'xls', 'tab', 'json') else 'documento' if ext in ('pdf', 'md') else 'malla_3d' if ext in ('ply', 'nxz') else 'otro'
        if '/uso_suelo_inegi/' in path and path.endswith('_s.zip') or 'aguas_subterraneas/' in path:
            modality = 'vector'
        elif '/mdt_' in path or '/dtm/' in path or '/dtm_sample/' in path:
            modality = 'raster'
        elif ext in ('kmz', 'geojson'):
            modality = 'vector'
        local = str(p.relative_to(ROOT)) if p.exists() else P
        state = 'VALIDADA' if path in checked else 'IDENTIFICADA'
        scope_validation = 'integridad SHA-256 y apertura estructural; alcance metodológico en auditoria_f1.md' if path in checked else 'Solo metadatos declarados del manifiesto; acceso actual al recurso no probado'
        if 'piezometria_acuifero_3105' in path:
            state = 'BLOQUEADA'; scope_validation = 'SHA coincide y CSV abre; filtro erróneo: 92 de 505 registros no son acuífero 3105. Regenerar desde ZIP.'
        if 'SIMULADO_' in path:
            state = 'BLOQUEADA'; scope_validation = 'Excluida: datos o entrevista ficticios; no descargada en F1'
        if path.endswith('PANGAEA_945784_hells_bells_geochem.tab'):
            state = 'DESCARGADA'; scope_validation = 'SHA coincide; tabla geoquímica, no geometría 3D; sin validación de indicadores en F1'
        if path.endswith('hells_bells_model_preview.png'):
            scope_validation = 'SHA y decodificación PNG; valida imagen, NO valida malla 3D'
        license_text = 'Términos de Libre Uso INEGI; atribuir producto y conservar metadatos' if producer == 'INEGI' else P
        if group == 'NASA_AMIGACARB2013': license_text = 'NASA Earth Science: acceso abierto; reconocer programa y financiación; no asumir CC BY de OpenTopography'
        if group == 'HELLS_BELLS_MALLA': license_text = 'CC BY-SA 4.0; ficha primaria Heidelberg / DOI 10.11588/heidicon/1264341 verificada'
        if group == 'HELLS_BELLS_GEOQUIMICA': license_text = 'CC BY 4.0 declarada en cabecera PANGAEA recuperada'
        if group == 'GREENPEACE_INFORME2026': license_text = 'Copyright; redistribución no autorizada; no recuperado'
        if group.startswith('OSM_'): license_text = 'ODbL 1.0 declarada; verificar créditos antes de uso'
        cutoff = P; publication = P; crs = 'NO_APLICA' if modality in ('documento', 'tabular') else P
        geography = P
        if group == 'INEGI_CENSO2020': cutoff='2020'; geography='México; desglose estatal o municipal según archivo'
        if 'cpv2020_b_' in path: publication='2021-01-25 (elaboración del tabulado)'
        if group == 'CONAGUA_PIEZOMETRIA2025': cutoff='1996–2025; cobertura anual desigual'; geography='México; filtrar 3105 y/o Yucatán'; crs='EPSG:4326 en .prj'
        if group == 'CONAGUA_DISPONIBILIDAD2023': cutoff='2023-11-09 (nombre del recurso)'; geography='México, 653 acuíferos'; crs='CONFLICTO: .prj WGS84; .qmd NAD27; no usar espacialmente hasta resolver'
        if group == 'CONAGUA_SINA2023': cutoff='2023 o año explícito del recurso'; geography='México; RHA/entidad según recurso'
        if group == 'NASA_AMIGACARB2013': cutoff='2013-04 a 2013-05'; geography='Transectos de la península; no cobertura continua'; crs='Por transecto; muestra WGS84 UTM16N + alturas EGM96'
        if group == 'INEGI_MDT_FOTOGRAMETRIA': geography='Bloque de Mérida según clave; muestra F16C52A2'; crs='Por tesela; muestra ITRF2008 / UTM16N, metros'
        if path.endswith('F16C52A2_MDT_5m_b.zip'): cutoff='2015-07-28 (creación de insumo; no fecha de captura confirmada)'; publication='2016-03-31'
        if group == 'HELLS_BELLS_MALLA':
            geography='Cenote El Zapote, Quintana Roo'; crs='PENDIENTE: CRS y unidades de malla no declarados'; cutoff='2021 (año de captura registrado)'; publication='2022 (DOI); eventos de catálogo 2021 y 2022'
            if path.endswith(('.ply','.nxz')):
                state='PENDIENTE'; scope_validation='Metadatos primarios y HEAD 200 confirmados; malla no descargada ni abierta'
        if group == 'INEGI_USV': geography='Carta F16-10 Mérida, no solo ciudad'; crs='Variable; faltan .prj en I, III y IV. II ITRF2008/UTM16N; V ITRF1992/UTM16N'
        row = dict(fuente_id=source_id, familia_origen=group, categoria_cobertura=cats,
                   nivel_institucional=level, productor=producer, alcance_geografico=geography,
                   metodo_obtencion='API' if 'SINA_' in path else 'descarga' if r['url'].startswith('http') else 'otro',
                   metodo_adquisicion_local='HTTPS selectivo; bytes intactos' if p.exists() else 'NO_ADQUIRIDA',
                   modalidad=modality, naturaleza=nature, nombre_dataset=path,
                   url_oficial=r['url'] if r['url'].startswith('http') else P,
                   procedencia_declarada=r['url'], url_copia=REPO + '/blob/' + SHA + '/' + path,
                   fecha_publicacion=publication, fecha_corte=cutoff, fecha_consulta_utc=NOW,
                   fecha_descarga_origen_declarada=r['downloaded_utc'],
                   fecha_descarga_local=logpaths.get(local, {}).get('fecha_utc', P),
                   licencia=license_text, restricciones='No publicar raw; revisar licencia y privacidad antes de derivar',
                   independencia_origen=independence, crs=crs, formato=ext,
                   bytes_declarados=r['bytes'], bytes_locales=p.stat().st_size if p.exists() else P,
                   sha256=digest(p) if p.exists() else P, sha256_manifest=r['sha256'],
                   ubicacion_local=local, copia_oficial_local=str(official.relative_to(ROOT)) if official.exists() else P,
                   estado_acceso='DESCARGADA' if p.exists() else 'ACCESIBLE' if group=='HELLS_BELLS_MALLA' else 'IDENTIFICADA', estado_validacion=state,
                   evidencia_verificacion='laboratorio_local/logs/validacion_archivos_f1.json' if path in checked else 'manifest.csv y árbol remoto fijado a commit',
                   alcance_validacion=scope_validation, observaciones='Nota declarada sin validar: ' + r['note'],
                   en_arbol_remoto='SI' if path in treepaths else 'NO')
        catalog.append(row)
    extras = [
        ('LIDAR_NASA_L1S446','NASA_AMIGACARB2013','NASA Goddard','otro','lidar_ar','nube_puntos','lidar/AMIGACarb_Yuc_Norte_NFI_Apr2013_l1s446.las.gz','NASA G-LiHT Norte NFI l1s446 original', '2013-04 a 2013-05','NASA Earth Science: acceso abierto con atribución'),
        ('LIDAR_OT_L1S446','NASA_AMIGACARB2013','NASA Goddard; reprocesamiento Benjamin Britton / University of Cincinnati','academia','lidar_ar','nube_puntos','lidar/Norte_NFI_l1s446_GND_v1.laz','OpenTopography East 2013, reprocesado 2026','2013-04 a 2013-05','CC BY 4.0; cita DOI 10.5069/G9TH8JX9 y financiación UC_BearcatAI_2025'),
    ]
    for sid,family,producer,level,cats,modality,relative,title,cutoff,license_text in extras:
        p=RAW/relative; log=logpaths[str(p.relative_to(ROOT))]
        row={k:P for k in catalog[0]}
        row.update(fuente_id=sid,familia_origen=family,categoria_cobertura=cats,nivel_institucional=level,
                   productor=producer,alcance_geografico='Transecto real en Yucatán, al sur de Mérida; no cenote confirmado',
                   metodo_obtencion='descarga',modalidad=modality,naturaleza='reprocesamiento_tercero' if sid.startswith('LIDAR_OT') else 'oficial',
                   nombre_dataset=title,url_oficial=log['url'],url_copia='NO_APLICA',fecha_publicacion='2026-11-04' if sid.startswith('LIDAR_OT') else 'NO_CONFIRMADA; listado servidor 2017',
                   fecha_corte=cutoff,fecha_consulta_utc=NOW,fecha_descarga_local=log['fecha_utc'],licencia=license_text,
                   restricciones='Datos de superficie; no inferir profundidad de cuevas ni precisión milimétrica a partir de escala LAS',
                   independencia_origen='MISMA_CAPTURA_NASA2013; no contar NASA y OT por separado',
                   crs='WGS84 / UTM16N; altura EGM96 según metadatos; WKT compuesto explícito en OT',
                   formato='LAZ 1.4 / punto 6' if sid.startswith('LIDAR_OT') else 'LAS 1.1 / punto 1 comprimido GZIP',
                   bytes_locales=p.stat().st_size,sha256=digest(p),ubicacion_local=str(p.relative_to(ROOT)),
                   estado_acceso='DESCARGADA',estado_validacion='VALIDADA',
                   alcance_validacion='Descompresión y lectura de todos los puntos, conteos, clases, finitud, cabeceras; sin validación de exactitud topográfica',
                   evidencia_verificacion='laboratorio_local/logs/validacion_archivos_f1.json',observaciones='SHA local sin checksum oficial externo; concordancia de conteos con metadatos',en_arbol_remoto='NO_APLICA')
        catalog.append(row)
    for sid,path,title,group,producer,level,cats,url in [
        ('EXT_JAPAY','04_web_scraping/japay_news/japay_noticias.csv','Noticias JAPAY','JAPAY_NOTICIAS','JAPAY','estatal','estatal;scraping','https://japay.yucatan.gob.mx/'),
        ('EXT_DIARIO','04_web_scraping/news_diario_yucatan/diario_yucatan_etiqueta_japay.csv','Noticias Diario de Yucatán','DIARIO_YUCATAN_NOTICIAS','Diario de Yucatán','otro','local;scraping','https://www.yucatan.com.mx/'),
        ('EXT_INDICE_MDT','02_LiDAR/inegi_mde_10k/inegi_tiles_index_merida.csv','Índice de teselas compilado por tercero','INEGI_MDT_FOTOGRAMETRIA','Compilador original; datos INEGI','otro','lidar_ar',REPO+'/blob/'+SHA+'/02_LiDAR/inegi_mde_10k/inegi_tiles_index_merida.csv'),
    ]:
        row={k:P for k in catalog[0]};row.update(fuente_id=sid,familia_origen=group,categoria_cobertura=cats,nivel_institucional=level,productor=producer,alcance_geografico='Yucatán / Mérida, verificar por registro',metodo_obtencion='scraping' if 'NOTICIAS' in group else 'manual',modalidad='tabular',naturaleza='derivado_tercero',nombre_dataset=title,url_oficial=url,url_copia=REPO+'/blob/'+SHA+'/'+path,fecha_consulta_utc=NOW,estado_acceso='IDENTIFICADA',estado_validacion='PENDIENTE',evidencia_verificacion='Árbol remoto y README; no figura en manifest.csv',alcance_validacion='Archivo remoto identificado; contenido y licencia no validados',en_arbol_remoto='SI',independencia_origen='Una familia por fuente; índice no añade captura')
        catalog.append(row)
    write_csv('catalogo_fuentes.csv',list(catalog[0]),catalog)
    associations=[dict(fuente_id=r['fuente_id'],categoria_cobertura=c) for r in catalog for c in r['categoria_cobertura'].split(';') if c]
    write_csv('fuente_categorias.csv',['fuente_id','categoria_cobertura'],associations)
    matrix=[]
    for cat in ['federal','estatal','local','scraping','propia','lidar_ar']:
        items=[r for r in catalog if cat in r['categoria_cobertura'].split(';') and r['naturaleza']!='simulacion']
        groups=sorted({r['familia_origen'] for r in items})
        valid=sorted({r['familia_origen'] for r in items if r['estado_validacion']=='VALIDADA' and r['modalidad'] not in ('documento',) and not r['nombre_dataset'].endswith(('preview.png',))})
        independent = [g for g in valid if g in {'INEGI_CENSO2020','INEGI_USV','INEGI_MDT_FOTOGRAMETRIA','CONAGUA_PIEZOMETRIA2025','NASA_AMIGACARB2013'}]
        matrix.append(dict(categoria_cobertura=cat,meta_independientes=3,familias_identificadas=len(groups),familias_con_archivo_abierto=len(valid),
                           familias_independientes_justificadas=len(independent),faltantes_validacion=max(0,3-len(independent)),estado='CUMPLE_META_TECNICA' if len(independent)>=3 else 'PENDIENTE',
                           familias=';'.join(groups) or 'NINGUNA_REAL_DOCUMENTADA',familias_validadas=';'.join(valid) or 'NINGUNA',
                           criterio='Familias conservadoras, no número de archivos. VALIDADA significa validación técnica limitada, no licencia/publicabilidad automática.',
                           observaciones='NASA y OT son una familia; Hells Bells solo preview y acceso HEAD, malla no abierta' if cat=='lidar_ar' else 'SINA API no se cuenta como scraping solo por el nombre de carpeta' if cat=='scraping' else 'Los cuatro SIMULADO_* no cuentan' if cat=='propia' else 'Fuentes de productor federal no se reclasifican por cubrir Mérida'))
    write_csv('matriz_cobertura_fuentes.csv',list(matrix[0]),matrix)
    script=ROOT/'repo_publicable/scripts/auditar_archivos_f1.py'
    lineage=[]
    fields=['ejecucion_id','fecha_utc','dataset_entrada','sha256_entrada','script_transformacion','version_codigo','parametros','ambiente','dataset_salida','sha256_salida','ubicacion_salida','prueba_validacion','resultado','observaciones']
    for i,entry in enumerate(logs,1):
        lineage.append(dict(ejecucion_id=f'F1-REC-{i:03d}',fecha_utc=entry['fecha_utc'],dataset_entrada=entry['url'],sha256_entrada=entry['sha256_esperado'],script_transformacion='repo_publicable/scripts/recuperar_f1.py',version_codigo='sha256:'+entry['script_sha256'] if entry.get('script_sha256') else 'NO_REGISTRADA_EN_RECUPERACION_INICIAL',parametros='copia binaria sin transformación; tope 25 MiB; URL y commit fijados cuando aplica',ambiente='Python 3.12.3; biblioteca estándar; red fuera del sandbox',dataset_salida=entry['ruta_local'],sha256_salida=entry['sha256'],ubicacion_salida=entry['ruta_local'],prueba_validacion='tamaño y SHA-256',resultado=entry['integridad'],observaciones='Hash local no prueba autenticidad sin hash externo; fecha de descarga no es fecha de corte'))
    auditpath=LOG/'validacion_archivos_f1.json'
    for r in catalog:
        if r['ubicacion_local']==P:continue
        lineage.append(dict(ejecucion_id='F1-AUD-001',fecha_utc=evidence['fecha_utc'],dataset_entrada=r['ubicacion_local'],sha256_entrada=r['sha256'],script_transformacion='repo_publicable/scripts/auditar_archivos_f1.py',version_codigo='sha256:'+evidence['script_sha256'],parametros='inspección estructural; no CSV final ni transformación analítica',ambiente='Python 3.12.3; versiones en scripts/requirements-f1.txt',dataset_salida='informe técnico de auditoría',sha256_salida=digest(auditpath),ubicacion_salida=str(auditpath.relative_to(ROOT)),prueba_validacion=r['alcance_validacion'],resultado=r['estado_validacion'],observaciones='Incluye hallazgos negativos; no equivale a dataset PUBLICABLE'))
    for r in evidence.get('mdt_inegi',{}).get('extraidos',[]):
        archive=RAW/'repositorio_original/02_LiDAR/inegi_mde_10k/mdt_5m_bil/F16C52A2_MDT_5m_b.zip'
        lineage.append(dict(ejecucion_id='F1-EXTR-MDT',fecha_utc=evidence['fecha_utc'],dataset_entrada=str(archive.relative_to(ROOT)),sha256_entrada=digest(archive),script_transformacion='repo_publicable/scripts/auditar_archivos_f1.py',version_codigo='sha256:'+evidence['script_sha256'],parametros='extracción binaria de miembro ZIP sin modificar bytes',ambiente='Python 3.12.3 / zipfile',dataset_salida=Path(r['archivo']).name,sha256_salida=r['sha256'],ubicacion_salida=r['archivo'],prueba_validacion='CRC ZIP; bytes extraídos comparados; apertura rasterio',resultado='VALIDADA',observaciones='Insumo fotogramétrico, no LiDAR'))
    write_csv('linaje_datos.csv',fields,lineage)
    write_csv('archivos_recuperados_f1.csv',['ruta_local','bytes','sha256','sha256_esperado','integridad','url','fecha_utc'],list(logpaths.values()))
    summary=dict(registros_manifest=len(manifest),registros_catalogo=len(catalog),archivos_raw=len(logpaths),bytes_raw=sum(r['bytes'] for r in logpaths.values()),
                 comprobaciones_manifest=sum(r['integridad']=='COINCIDE' for r in logpaths.values()),matriz=matrix,
                 origen_commit=SHA,estados=dict(Counter(r['estado_validacion'] for r in catalog)))
    (LOG/'resumen_f1.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
