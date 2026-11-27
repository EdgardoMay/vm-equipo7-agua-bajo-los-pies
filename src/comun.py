"""Entradas F1 verificadas, escrituras deterministas y archivos ZIP inmutables."""
import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path
import shapefile

RAIZ = Path(__file__).resolve().parents[2]
REPO = RAIZ / 'repo_publicable'
LAB = RAIZ / 'laboratorio_local'
DATOS = REPO / 'booklet/datos'
PROCESADOS = LAB / 'processed/f2'
ENTRADAS = {}
SALIDAS = []


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def tabla(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, strict=True))


def entrada(sufijo):
    filas = [r for r in tabla(REPO / 'docs/catalogo_fuentes.csv')
             if r['nombre_dataset'].endswith(sufijo) or r['fuente_id'] == sufijo]
    if len(filas) != 1:
        raise ValueError('Identificador de entrada no unívoco: ' + sufijo)
    fila = filas[0]
    p = RAIZ / fila['ubicacion_local']
    if not p.is_file() or sha(p) != fila['sha256']:
        raise ValueError('Entrada ausente o hash distinto: ' + sufijo)
    ENTRADAS[fila['fuente_id']] = dict(fuente_id=fila['fuente_id'], ruta=str(p.relative_to(RAIZ)),
                                      sha256=sha(p), url=fila['url_oficial'])
    return p, fila


def csv_salida(path, filas, campos=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not campos and not filas:
        raise ValueError('CSV sin esquema')
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=campos or list(filas[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(filas)
    registrar_salida(path, len(filas))
    return path


def json_salida(path, datos):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(datos, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    registrar_salida(path)


def registrar_salida(path, filas=None):
    registro = dict(ruta=str(path.relative_to(RAIZ)), sha256=sha(path), bytes=path.stat().st_size)
    if filas is not None:
        registro['filas'] = filas
    SALIDAS.append(registro)


def miembros(data, prefijo=''):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if z.testzip() is not None:
            raise ValueError('CRC inválido')
        for nombre in z.namelist():
            b = z.read(nombre)
            normal = nombre.replace(chr(92), '/')
            if normal.endswith('.zip'):
                yield from miembros(b, prefijo + normal + '!')
            else:
                yield prefijo + normal, b


def capas(path):
    archivos = dict(miembros(path.read_bytes()))
    for nombre in archivos:
        if not nombre.lower().endswith('.shp'):
            continue
        base = nombre[:-4]
        cod = archivos.get(base + '.cpg', b'cp1252').decode().strip()
        cod = {'88591': 'iso-8859-1', '1252': 'cp1252', '65001': 'utf-8'}.get(cod, cod)
        kwargs = {ext: io.BytesIO(archivos[base + '.' + ext]) for ext in ['shp', 'dbf', 'shx']}
        with shapefile.Reader(**kwargs, encoding=cod, encodingErrors='strict') as lector:
            yield nombre, lector, archivos.get(base + '.prj', b'').decode()


def capa(path, sufijo):
    for nombre, lector, wkt in capas(path):
        if nombre.endswith(sufijo):
            yield lector, wkt
