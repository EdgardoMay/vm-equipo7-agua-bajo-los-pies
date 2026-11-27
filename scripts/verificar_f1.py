"""Controles reales de integridad y consistencia de los artefactos F1."""
import ast
import csv
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / 'repo_publicable/docs'
LOG = ROOT / 'laboratorio_local/logs'


def main():
    required = ['catalogo_fuentes.csv', 'linaje_datos.csv', 'matriz_cobertura_fuentes.csv',
                'auditoria_f1.md', 'auditoria_lidar_3d.md', 'propuesta_f2.md']
    assert all((DOCS / name).is_file() for name in required)
    tables = {}
    for path in DOCS.glob('*.csv'):
        with path.open(encoding='utf-8', newline='') as f:
            reader = csv.DictReader(f, strict=True)
            rows = list(reader)
        assert len(reader.fieldnames) == len(set(reader.fieldnames)), path.name
        assert all(None not in r and all(v is not None for v in r.values()) for r in rows), path.name
        tables[path.name] = rows
    catalog = tables['catalogo_fuentes.csv']
    ids = {r['fuente_id'] for r in catalog}
    assert len(ids) == len(catalog)
    assert all(r['fuente_id'] in ids for r in tables['fuente_categorias.csv'])
    expected_categories = {'federal', 'estatal', 'local', 'scraping', 'propia', 'lidar_ar'}
    assert {r['categoria_cobertura'] for r in tables['matriz_cobertura_fuentes.csv']} == expected_categories
    assert all(r['meta_independientes'] == '3' for r in tables['matriz_cobertura_fuentes.csv'])
    actual = 0
    for entry in tables['archivos_recuperados_f1.csv']:
        p = ROOT / entry['ruta_local']
        assert p.is_relative_to(ROOT / 'laboratorio_local/raw')
        assert p.is_file()
        assert p.stat().st_size == int(entry['bytes'])
        assert hashlib.sha256(p.read_bytes()).hexdigest() == entry['sha256'], p.name
        actual += 1
    evidence = json.loads((LOG / 'validacion_archivos_f1.json').read_text())
    script = ROOT / 'repo_publicable/scripts/auditar_archivos_f1.py'
    assert hashlib.sha256(script.read_bytes()).hexdigest() == evidence['script_sha256']
    assert len(evidence['hashes']) == 18 and all(r['coincide'] for r in evidence['hashes'])
    assert all(r['suma_destinos_ok'] and r['suma_total_ok'] for r in evidence['xlsx'])
    assert all(r['conteos_coinciden'] for r in evidence['comparacion_drenaje_derivado'])
    assert all(r['coincide_dos_decimales'] for r in evidence['presion_recalculada'])
    assert len(evidence['lidar']) == 2
    assert all(r['puntos_cabecera'] == r['puntos_leidos'] and r['finitos'] for r in evidence['lidar'])
    assert all(z['crc_ok'] for z in evidence['zip'])
    assert all(c['filas'] == c['geometrias_leidas'] for z in evidence['zip'] for c in z['capas'])
    blocked = [r for r in catalog if 'piezometria_acuifero_3105' in r['nombre_dataset']]
    assert len(blocked) == 1 and blocked[0]['estado_validacion'] == 'BLOQUEADA'
    assert not any(r['estado_validacion'] == 'PUBLICABLE' for r in catalog)
    for p in (ROOT / 'repo_publicable').rglob('*'):
        if not p.is_file():
            continue
        assert p.stat().st_size < 100 * 1024 * 1024
        assert 'SIMULADO_' not in p.name
        assert p.suffix.lower() not in ('.las', '.laz', '.ply', '.nxz', '.zip', '.xlsx', '.bil')
        if p.suffix == '.py':
            ast.parse(p.read_text(), filename=str(p))
        if p.suffix in ('.md', '.csv', '.py', '.txt'):
            assert re.search(r'/(?:home|Users)/[a-zA-Z0-9_.-]+/', p.read_text()) is None, p.name
    result = dict(fecha_utc=datetime.now(timezone.utc).isoformat(), resultado='APROBADO',
                  alcance='Integridad y consistencia F1; no valida CSV finales, gráficos ni publicación',
                  archivos_raw_verificados=actual, registros_catalogo=len(catalog),
                  filas_por_csv={k: len(v) for k, v in tables.items()},
                  hashes_manifest_comprobados=18, muestras_lidar_abiertas=2,
                  pendientes=['CRS/periodos/máscara urbana', 'diccionarios/licencia CONAGUA',
                              'malla Hells Bells no descargada', 'publicación autorizada y respaldo externo'])
    (LOG / 'verificacion_cierre_f1.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
