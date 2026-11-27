"""Reproduce F2/F3 en copia desechable; lee raw y conserva la entrega intacta."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from auditoria_f4 import REPO,archivos,sha,tabla


def main():
    laboratorio=REPO.parent/'laboratorio_local'
    assert (laboratorio/'raw').is_dir(), 'Faltan originales: consultar docs/reproduccion.md'
    entradas=tabla(REPO/'docs/archivos_recuperados_f1.csv')
    antes={r['ruta_local']:sha(REPO.parent/r['ruta_local']) for r in entradas}
    assert all(antes[r['ruta_local']]==r['sha256'] for r in entradas)
    publicables=archivos()
    temporal=REPO/'.auditoria_temporal';temporal.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='etl-',dir=temporal) as d:
        workspace=Path(d)
        copia=workspace/'repo_publicable'
        for p in publicables:
            destino=copia/p.relative_to(REPO)
            destino.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,destino)
        lab=workspace/'laboratorio_local';lab.mkdir()
        # Los módulos ETL solo leen raw. Sus salidas/logs se escriben en esta copia.
        (lab/'raw').symlink_to(laboratorio/'raw',target_is_directory=True)
        ejecutados=[]
        for script in ('ejecutar_f2.py','preparar_f3.py'):
            r=subprocess.run([sys.executable,'-B',str(copia/'src'/script)],cwd=workspace,capture_output=True,text=True)
            assert r.returncode==0,script+': '+r.stderr.replace(str(workspace),'COPIA_TEMPORAL')
            ejecutados.append(script)
        salidas=[]
        for relativo in ('booklet/datos/escena-1.csv','booklet/datos/escena-2.csv','booklet/datos/escena-3.csv',
                         'booklet/ficha.md','visor_lidar/puntos.bin','visor_lidar/metadatos.json'):
            digest=sha(copia/relativo)
            assert digest==sha(REPO/relativo),relativo+' difiere de la entrega congelada'
            salidas.append(dict(ruta=relativo,sha256=digest,coincide=True))
        for patron in ('test_f2.py','test_f3.py'):
            r=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s',str(copia/'tests'),'-p',patron,'-v'],cwd=workspace,capture_output=True,text=True)
            assert r.returncode==0,r.stderr.replace(str(workspace),'COPIA_TEMPORAL')
            ejecutados.append('unittest '+patron)
    assert all(sha(REPO.parent/ruta)==digest for ruta,digest in antes.items()),'Raw modificado'
    evidencia=REPO/'docs/evidencias_f4';evidencia.mkdir(exist_ok=True)
    resultado=dict(resultado='APROBADO',metodo='ETL completa en copia desechable; raw compartido solo para lectura y verificado antes/después',
        archivos_raw_verificados=len(antes),comandos=ejecutados,pruebas_datos=13,salidas=salidas,
        entrega_original='Sin modificaciones; copia temporal eliminada por el script')
    (evidencia/'reproduccion_desde_originales.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(resultado,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
