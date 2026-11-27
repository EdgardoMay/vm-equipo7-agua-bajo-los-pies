"""Recuperación selectiva F1: bytes originales, límite de tamaño y registro SHA-256.

Ejecutar desde la raíz VM_EQUIPO7. No clona ni transforma datasets.
"""
import csv
import hashlib
import io
import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'laboratorio_local/raw'
LOG = ROOT / 'laboratorio_local/logs'
SHA = 'bcf3552537f0c401e4b0d714c746d076e3c09d7d'
REPO = 'Audileleach/Water_situation_Sources'
MAX_BYTES = 25 * 1024 * 1024


def recover(url, relative, expected=None, limit=MAX_BYTES):
    path = RAW / relative
    if path.exists():
        data = path.read_bytes()
        result = 'EXISTENTE_VERIFICADO'
    else:
        req = urllib.request.Request(url, headers={'User-Agent': 'Equipo7-UPY-auditoria-F1'})
        with urllib.request.urlopen(req, timeout=60) as response:
            if int(response.headers.get('Content-Length', '0')) > limit:
                raise ValueError('Content-Length supera límite autorizado selectivo')
            data = response.read(limit + 1)
            if len(data) > limit:
                raise ValueError('Respuesta supera límite; no guardada')
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as out:
            out.write(data)
        result = 'RECUPERADO'
    digest = hashlib.sha256(data).hexdigest()
    entry = dict(fecha_utc=datetime.now(timezone.utc).isoformat(), url=url,
                 ruta_local=str(path.relative_to(ROOT)), bytes=len(data), sha256=digest,
                 sha256_esperado=expected or 'NO_DISPONIBLE',
                 integridad='COINCIDE' if expected == digest else ('DIFIERE' if expected else 'HASH_LOCAL'),
                 resultado=result, commit_origen=SHA if 'github' in url else 'NO_APLICA')
    entry['script_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    LOG.mkdir(parents=True, exist_ok=True)
    with (LOG / 'recuperacion_f1.jsonl').open('a', encoding='utf-8') as out:
        out.write(json.dumps(entry, ensure_ascii=False) + '\n')
    print(json.dumps(entry, ensure_ascii=False), flush=True)
    if expected and expected != digest:
        raise ValueError('SHA-256 difiere; copia conservada para auditoría, no usar como validada')
    return data


def main():
    base = f'https://raw.githubusercontent.com/{REPO}/{SHA}/'
    for name in ['README.md', 'manifest.csv', 'scripts/descargar_archivos_grandes.py', '.gitattributes', '.gitignore']:
        recover(base + name, 'repositorio_original/' + name)
    tree = recover(f'https://api.github.com/repos/{REPO}/git/trees/{SHA}?recursive=1',
                   'metadatos/arbol_repositorio.json')
    records = list(csv.DictReader(io.StringIO((RAW / 'repositorio_original/manifest.csv').read_text())))
    exact = {
        '09_INEGI/censo2020_tabulados_vivienda/cpv2020_b_eum_16_vivienda.xlsx',
        '09_INEGI/censo2020_tabulados_vivienda/cpv2020_b_yuc_16_vivienda.xlsx',
        '09_INEGI/censo2020_tabulados_vivienda/censo2020_drenaje_lugar_desalojo_por_entidad.csv',
        '08_datos_gob_mx/conagua_aguas_subterraneas/disponibilidad_agua_subterranea.zip',
        '08_datos_gob_mx/conagua_aguas_subterraneas/red_piezometrica.zip',
        '05_public_replacement/conagua_extraccion_monitoreo/piezometria_acuifero_3105_peninsula_1996_2025.csv',
        '05_public_replacement/conagua_extraccion_monitoreo/piezometria_resumen_por_estado.csv',
        '04_web_scraping/conagua_sina/SINA_gradoPresion_RHA_2023_raw.json',
        '02_LiDAR/inegi_mde_10k/mdt_5m_bil/F16C52A2_MDT_5m_b.zip',
        '02_LiDAR/nasa_gliht_2013/footprints/AMIGACarb_Yuc_Norte_NFI_Apr2013_tiles.kmz',
        '02_LiDAR/nasa_gliht_2013/metadata/AMIGACarb_Yuc_Norte_NFI_Apr2013_metadata.pdf',
        '01_AR_cenotes/hells_bells/PANGAEA_945784_hells_bells_geochem.tab',
        '01_AR_cenotes/hells_bells/hells_bells_model_preview.png',
    }
    exact.update(r['file'] for r in records if '/uso_suelo_inegi/F16-10_usv_serie' in r['file'] and r['file'].endswith('_s.zip'))
    present = {x['path'] for x in json.loads(tree)['tree'] if x['type'] == 'blob'}
    for r in records:
        if r['file'] not in exact:
            continue
        if r['file'] not in present:
            print('NO_EN_GITHUB', r['file'], flush=True)
            continue
        try:
            recover(base + urllib.parse.quote(r['file']), 'repositorio_original/' + r['file'], r['sha256'])
        except Exception as e:
            print('ERROR', r['file'], repr(e), flush=True)
    print('SELECCION', len(exact), 'registros', flush=True)


if __name__ == '__main__':
    main()
