"""Conserva el contrato F3 y admite únicamente la ampliación autorizada del visor."""
import csv
import hashlib
from pathlib import Path

REPO=Path(__file__).resolve().parents[1]
CAMBIOS_F3_PERMITIDOS={'visor_lidar/index.html','visor_lidar/visor.js','visor_lidar/visor.css','visor_lidar/README.md'}


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def verificar_fases():
    f5b=REPO/'docs/manifest_f5b.csv'
    if f5b.exists():
        import json
        permitidos={'booklet/index.html','booklet/assets/booklet.css','booklet/README.md','booklet/ficha.md','booklet/datos/FUENTES.md','visor_lidar/README.md'}
        base=json.loads((REPO/'docs/evidencias_f5b/estado_anterior.json').read_text())['archivos']
        for r in base:
            if r['ruta'].startswith(('booklet/','visor_lidar/')) and r['ruta'] not in permitidos:
                assert sha(REPO/r['ruta'])==r['sha256'],r['ruta']
        with f5b.open() as f:filas=list(csv.DictReader(f))
        nombres={str(p.relative_to(REPO)) for c in ('booklet','visor_lidar') for p in (REPO/c).rglob('*') if p.is_file()}
        assert nombres=={r['ruta'] for r in filas}
        for r in filas:assert sha(REPO/r['ruta'])==r['sha256'],r['ruta']
        return
    f5a=REPO/'docs/manifest_f5a.csv'
    if f5a.exists():
        import json
        permitidos={'booklet/index.html','booklet/ficha.md','booklet/datos/FUENTES.md','booklet/assets/booklet.css','booklet/graficas/escenas.js','booklet/README.md','visor_lidar/index.html','visor_lidar/visor.css','visor_lidar/README.md'}
        base=json.loads((REPO/'docs/evidencias_f5a/estado_anterior.json').read_text())['archivos']
        for r in base:
            if r['ruta'].startswith(('booklet/','visor_lidar/')) and r['ruta'] not in permitidos:
                assert sha(REPO/r['ruta'])==r['sha256'],r['ruta']
        with f5a.open() as f:filas=list(csv.DictReader(f))
        nombres={str(p.relative_to(REPO)) for c in ('booklet','visor_lidar') for p in (REPO/c).rglob('*') if p.is_file()}
        assert nombres=={r['ruta'] for r in filas}
        for r in filas:assert sha(REPO/r['ruta'])==r['sha256'],r['ruta']
        return
    editorial=REPO/'docs/manifest_editorial.csv'
    if editorial.exists():
        import json
        permitidos={'booklet/index.html','booklet/ficha.md','booklet/datos/escena-2.csv','booklet/datos/FUENTES.md','booklet/assets/booklet.css','booklet/graficas/escenas.js','booklet/README.md',*[f'booklet/graficas/escena-{n}.html' for n in (1,2,3)]}
        base=json.loads((REPO/'docs/evidencias_editorial/estado_anterior.json').read_text())['archivos']
        for r in base:
            if r['ruta'].startswith(('booklet/','visor_lidar/')) and r['ruta'] not in permitidos:
                assert sha(REPO/r['ruta'])==r['sha256'],r['ruta']
        with editorial.open() as f:filas=list(csv.DictReader(f))
        nombres={str(p.relative_to(REPO)) for c in ('booklet','visor_lidar') for p in (REPO/c).rglob('*') if p.is_file()}
        assert nombres=={r['ruta'] for r in filas}
        for r in filas:assert sha(REPO/r['ruta'])==r['sha256'],r['ruta']
        return
    with (REPO/'docs/manifest_entrega_f3.csv').open() as f:anterior=list(csv.DictReader(f))
    for r in anterior:
        if r['ruta'] not in CAMBIOS_F3_PERMITIDOS:
            assert sha(REPO/r['ruta'])==r['sha256'],r['ruta']+' cambió sin autorización F4.6'
    actual=REPO/'docs/manifest_visor_f46.csv'
    if actual.exists():
        with actual.open() as f:filas=list(csv.DictReader(f))
        nombres={str(p.relative_to(REPO)) for c in ('booklet','visor_lidar') for p in (REPO/c).rglob('*') if p.is_file()}
        assert nombres=={r['ruta'] for r in filas}
        for r in filas:
            p=REPO/r['ruta'];assert sha(p)==r['sha256'] and p.stat().st_size==int(r['bytes']),r['ruta']
    else:
        # Antes de F4.6 el contrato completo sigue siendo el de F3.
        for r in anterior:assert sha(REPO/r['ruta'])==r['sha256'],r['ruta']
