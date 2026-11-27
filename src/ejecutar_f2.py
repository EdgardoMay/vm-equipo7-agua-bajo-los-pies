"""Ejecutar desde cualquier directorio con Python del entorno virtual local."""
import hashlib
import importlib.metadata
import json
import platform
import shutil
from datetime import datetime,timezone
from pathlib import Path
import drenaje
import urbano
import acuifero
import lidar
from comun import RAIZ,REPO,LAB,ENTRADAS,SALIDAS,json_salida,sha


def main():
    # Se preserva el estado F1 antes de actualizar catálogos y linaje.
    respaldo=LAB/'logs/f2/estado_f1'
    respaldo.mkdir(parents=True,exist_ok=True)
    for nombre in ['catalogo_fuentes.csv','linaje_datos.csv','matriz_cobertura_fuentes.csv']:
        destino=respaldo/nombre
        if not destino.exists():
            shutil.copyfile(REPO/'docs'/nombre,destino)
    resultados={}
    for nombre,modulo in [('escena_1',drenaje),('escena_2',urbano),('escena_3',acuifero),('lidar',lidar)]:
        resultados[nombre]=modulo.ejecutar()
    codigo={str(p.relative_to(REPO)):sha(p) for p in sorted((REPO/'src').glob('*.py'))}
    ambiente={d.metadata['Name']:d.version for d in importlib.metadata.distributions()}
    manifiesto=dict(ejecucion_id='F2-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'),
        fecha_utc=datetime.now(timezone.utc).isoformat(),python=platform.python_version(),
        versiones=ambiente,codigo_sha256=codigo,entradas=list(ENTRADAS.values()),
        salidas=SALIDAS.copy(),resultados=resultados,
        limites='Sin gráficas D3 ni AR; escena 2 alternativa transversal; PNE absoluto solo laboratorio')
    log=LAB/'logs/f2'
    log.mkdir(parents=True,exist_ok=True)
    ruta=log/(manifiesto['ejecucion_id']+'.json')
    json_salida(ruta,manifiesto)
    json_salida(log/'ultima_ejecucion.json',manifiesto)
    (REPO/'src/requirements-f2.txt').write_text('\n'.join(k+'=='+v for k,v in sorted(ambiente.items()) if k.lower() not in ('pip','setuptools'))+'\n')
    from documentar_f2 import main as documentar
    documentar()
    print(json.dumps(resultados,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
