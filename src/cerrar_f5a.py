"""Cierre F5-A antes del primer commit; no crea Git, remotos o QR definitivo."""
import csv
import importlib.metadata
import json
from pathlib import Path
import subprocess
import sys
from datetime import datetime,timezone
from auditoria_f4 import REPO,archivos,sha,tabla,hallazgos
from cerrar_auditoria_f4 import rol,verificar


def guardar(p,filas,campos=None):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=campos or list(filas[0]),lineterminator='\n');w.writeheader();w.writerows(filas)


def anexo(p,marca,texto):p.write_text(p.read_text().split(marca)[0]+marca+texto)


def main():
    docs=REPO/'docs';out=docs/'evidencias_f5a';ahora=datetime.now(timezone.utc).isoformat()
    qa=json.loads((out/'navegador.json').read_text());assert qa['resultado']=='APROBADO'
    base=json.loads((out/'estado_anterior.json').read_text())['archivos']
    for r in base:
        if r['ruta'].startswith('booklet/datos/escena-') or r['ruta'].startswith('visor_lidar/recursos/') or r['ruta'] in ('visor_lidar/puntos.bin','visor_lidar/metadatos.json','visor_lidar/cenote.html'):
            assert sha(REPO/r['ruta'])==r['sha256'],r['ruta']
    git_local=(REPO/'.git').is_dir()
    anexo(REPO/'README.md','\n## F5-A · estado vigente\n',f'''
Entradas estáticas en index.html, booklet/ y visor_lidar/. Preparación para
GitHub Pages: main y /(root), .nojekyll incluido; instrucciones en docs/github_pages.md.
No se creó remoto ni se ejecutó push. Git local: {'inicializado en main; este entregable forma parte de su primer commit' if git_local else 'preparado para inicializar en main después de las pruebas'}.
El SHA se consulta con `git rev-parse HEAD` y se registra al concluir, fuera del
árbol versionado para evitar la autorreferencia del commit.

Títulos distintos: 3 de 61 pozos del detalle y disponibilidad administrativa del
3105. Los tres CSV conservan sus hashes; 31 de 413 sigue siendo el total regional.
VEAS se desarrolla al aparecer. El relieve relativamente plano es contexto,
sin estimación de infiltración total o contaminación. Nuevo feedback registrado
en docs/retroalimentacion_f5a.md; los informes anteriores son históricos.

QR definitivo pendiente de URL pública estable F5-B. Preparación: docs/QR.md y
src/generar_qr_lidar.py; no hay un QR falso ni URL pública supuesta. Hells Bells
es enlace secundario del visor. Falta coordinar el orden 3D del booklet integrado.
Validación vigente: src/validar_f5a.py, tests/ y src/cerrar_auditoria_f4.py --verificar.
Para nuevas máquinas: instalar en entorno virtual src/requirements-f2.txt y
src/requirements-qr.txt si se ejecutará la suite completa. No son dependencias web.
''')
    for nombre in ('booklet/README.md','visor_lidar/README.md'):
        p=REPO/nombre
        anexo(p,'\n## F5-A · publicación estática preparada\n',f'''
El sitio funciona en alojamiento estático y rutas de proyecto; no requiere Python
de producción, API privada o laboratorio. Entradas relativas desde la raíz del
paquete. Git local {'inicializado en main' if git_local else 'pendiente de inicializar tras pruebas'};
sin remoto ni publicación. Ver docs/github_pages.md para el procedimiento posterior.
QR principal pendiente de URL pública confirmada del visor en F5-B. No hay QR
definitivo. Fuente de la imagen LiDAR: NASA G-LiHT / OpenTopography, CC BY 4.0;
Heidelberg queda como referencia secundaria. No se amplió AR o malla 3D.
''')
    # Actualizar formulaciones previas sin borrar informes históricos.
    p=REPO/'booklet/README.md';s=p.read_text().replace('No hay repositorio Git inicializado ni publicación.','No hay publicación remota; consultar el estado local vigente de F5-A.');p.write_text(s)
    anexo(docs/'reproduccion.md','\n## F5-A vigente\n','''
Después de preparar_editorial.py se aplica preparar_f5a.py. No cambian los CSV.
Prueba de subruta Pages y nuevo PDF: src/validar_f5a.py. Cierre e inventario:
src/cerrar_f5a.py. Los cierres previos corresponden a fases históricas.
La suite completa tiene ahora 37 pruebas y requiere también requirements-qr.txt
en el entorno virtual. Segno 1.6.6 solo prepara el futuro QR: no es dependencia web.
No ejecutar generar_qr_lidar.py sin autorización F5-B y URL pública estable.
La verificación read-only es src/cerrar_auditoria_f4.py --verificar.
''')
    estado_qr=dict(estado='PENDIENTE_URL_PUBLICA_F5B',qr_definitivo_generado=False,url_publica=None,
        formato='SVG',tamano_mm=28,margen_modulos=4,correccion='M',url_impresa_debajo=True,
        generador='src/generar_qr_lidar.py',segno=importlib.metadata.version('segno'),
        prueba='Texto técnico en memoria, sin codificar URL hipotética ni guardar QR',validacion_fisica='PENDIENTE')
    (docs/'qr_preparacion.json').write_text(json.dumps(estado_qr,ensure_ascii=False,indent=2)+'\n')
    manifest=[]
    for c in ('booklet','visor_lidar'):
        for p in sorted((REPO/c).rglob('*')):
            if p.is_file():manifest.append(dict(ruta=str(p.relative_to(REPO)),bytes=p.stat().st_size,sha256=sha(p)))
    guardar(docs/'manifest_f5a.csv',manifest)
    lin=tabla(docs/'linaje_datos.csv');campos=list(lin[0]);lin=[r for r in lin if not r['ejecucion_id'].startswith('F5A-')]
    for n in (1,2,3):
        p=REPO/f'booklet/datos/escena-{n}.csv';pdf=out/'booklet-revision-carta.pdf'
        lin.append(dict(ejecucion_id=f'F5A-{n:03}',fecha_utc=ahora,dataset_entrada='repo_publicable/'+str(p.relative_to(REPO)),sha256_entrada=sha(p),
            script_transformacion='repo_publicable/src/validar_f5a.py',version_codigo=sha(REPO/'src/validar_f5a.py'),
            parametros='Mismos datos; nuevos títulos, VEAS desarrollado y prueba bajo subruta Pages; fuente JS SHA-256 '+sha(REPO/'booklet/graficas/escenas.js'),
            ambiente='Chromium '+qa['navegador']+'; entorno F2 + requirements-qr.txt',dataset_salida='PDF carta F5-A',sha256_salida=sha(pdf),
            ubicacion_salida='repo_publicable/docs/evidencias_f5a/booklet-revision-carta.pdf',prueba_validacion='validar_f5a.py y tests/test_f5a.py',resultado='VALIDADA_LOCAL',observaciones='Sin publicación ni QR público definitivo'))
    guardar(docs/'linaje_datos.csv',lin,campos)
    log=out/'pruebas.txt'
    if log.exists():log.write_text(log.read_text().replace(str(REPO.parent),'WORKSPACE'))
    r=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s',str(REPO/'tests'),'-v'],capture_output=True,text=True)
    log.write_text((r.stdout+r.stderr).replace(str(REPO.parent),'WORKSPACE'))
    assert r.returncode==0,r.stderr
    assert 'Ran 37 tests' in r.stderr
    anexo(docs/'diario_validaciones.md','\n## F5-A · preparación Pages y Git local\n',f'\n{ahora}: 37 pruebas aprobadas, ensayo bajo subruta y PDF carta de 4 páginas; tres CSV intactos, QR pendiente F5-B. Primer commit local autorizado tras pruebas; sin remoto ni push.\n')
    informe=f'''# Informe F5-A · ajustes finales, Pages y Git local

Fecha UTC: {ahora}. Alcance autorizado: preparación estática, QR reproducible y
primer commit local en repositorio nuevo; no crear remoto ni ejecutar push.
Documento académico disponible: V4, confirmado vigente previamente por el usuario.
El PDF V3 solicitado no está en el workspace; no se afirma haberlo leído.

## Resultado editorial

- Escena 1: comparación del drenaje, 78.8 % frente a 16.2 % con fosa/tanque.
- Escena 2: «{qa['titulos'][1]}». El detalle mantiene 61 registros, 3 con lectura;
  el mapa regional conserva 413 y 31. No se convierten en totales municipales.
- Escena 3: «{qa['titulos'][2]}». Valor original R081 en CSV: 2059.634923 hm³/año,
  corte 30/12/2022, publicación 09/11/2023. No se confunde con extracción efectiva,
  recarga, profundidad, agua físicamente almacenada o suministro local.
- Volumen de extracción de aguas subterráneas (VEAS) se desarrolla antes de la
  gráfica; término administrativo y no aforo. Cobertura regional 31 de 413 visible.
- Introducción: relieve relativamente plano y contexto kárstico, sin estimar que
  toda la lluvia se infiltra ni atribuir contaminación a partir del LiDAR.
- NASA G-LiHT / OpenTopography y CC BY 4.0 junto a imagen. Heidelberg es enlace
  secundario; no se expande. Orden de 3D entre capítulos pendiente de coordinar
  con Data Visualization; no se envió mensaje ni se supone su decisión.

Los tres CSV conservan sus hashes, así como puntos.bin, metadatos y recursos
geográficos/Heidelberg. Los cambios se enumeran en cambios_f5a.csv. No hay datos
nuevos, simulados, personales, AR o malla nueva. Sin modificación de originales.

## Validación

37 pruebas aprobadas, incluidos originales, cálculos, mapa, integridad, ámbitos,
licencias, QR en memoria y protección de datos. Chromium {qa['navegador']} ensayó
raíz, tres escenas D3, mapa, LiDAR y cenote bajo {qa['prefijo_ensayo']}.
Cero errores JS, HTTP fallidos o solicitudes externas; títulos distintos y
fuentes locales. PDF carta: 4 páginas con contenido, ninguna vacía; las tres
escenas individuales ocupan una página. Etiquetas legibles y sin solapamiento;
giro/relieve y créditos conservados. Prueba móvil de las escenas sin desborde.

Evidencias: evidencias_f5a/navegador.json, pruebas.txt, PNG y PDF de revisión.
En el primer ensayo, Playwright rechazó inner_text sobre SVG; se corrigió a
text_content y se repitió. Solo se cuenta la ejecución aprobada.

## GitHub Pages

Preparado para main y /(root), .nojekyll y entrada raíz añadidos, sin Jekyll,
API privada o servidor Python de producción. CSS/JS/CSV/GeoJSON/binario se sirven
por rutas relativas bajo proyecto. No se fijó dominio ni URL hipotética.
Instrucciones en github_pages.md, basadas en documentación oficial de GitHub.
La prueba local no sustituye comprobar el despliegue real durante F5-B.

## QR preparado, pendiente de URL

Segno {importlib.metadata.version('segno')} instalado solo en entorno virtual del proyecto;
versión independiente en requirements-qr.txt. No necesita Pillow ni servicio
externo. Generador exige URL HTTPS pública confirmada directamente al visor,
HTTP 200, DNS público y hash de nube publicado coincidente. No se ejecutó para
un destino real y no hay QR definitivo. Prueba de texto técnico en memoria,
SVG negro/blanco, quiet zone de 4 módulos, tamaño 28 mm y símbolo activo ≥20 mm.
La clase CSS impresa midió {qa['tamano_qr_css_mm']:.3f} mm, superior al mínimo.
URL debajo prevista. El espacio oculto no añade una página vacía.
Proceso y controles físicos pendientes en QR.md; generación definitiva solo F5-B.

## Git y límites de esta entrega

Git propio: {'inicializado en main' if git_local else 'preparado para inicializar después de las pruebas'}.
Este informe forma parte del entregable para el primer commit local autorizado.
Su SHA se registra al concluir en el reporte al usuario y en
laboratorio_local/logs/f5a/git_final.json, fuera del árbol versionado para evitar
autorreferencia del commit. Consultar con git rev-parse HEAD.
No se reutiliza la historia de fuentes ni se toca el .git principal protegido.
Sin remoto y sin push. Revisar status, diff, inventario y exclusiones antes de
commit; inicialización restringida a repo_publicable/.
La primera comprobación de espacios detectó CRLF en dos catálogos históricos
y un espacio final de los textos legales Outfit. .gitattributes conserva bytes
sin conversión, reconoce CRLF en CSV y exceptúa únicamente esos textos legales;
no se alteraron sus hashes para silenciar avisos. Se repite diff --cached --check
y se coteja cada blob del índice con el archivo auditado antes del commit.

F5-B debe confirmar destino y permisos, crear remoto vacío, conectar origin,
publicar main, habilitar Pages main/(root), comprobar HTTPS real, generar QR,
revalidar PDF y escanear físicamente desde celular. La aceptación de una URL
sustituta para la recolección académica por TI/Visualización sigue pendiente.
No se declara escaneo físico, dispositivo AR o sitio público ya comprobados.
'''
    (docs/'informe_f5a.md').write_text(informe)
    modificados=[];antes={r['ruta']:r for r in base}
    for p in archivos():
        ruta=str(p.relative_to(REPO))
        if ruta.startswith('docs/inventario_publicacion') or ruta=='docs/cambios_f5a.csv':continue
        if ruta not in antes or sha(p)!=antes[ruta]['sha256']:
            modificados.append(dict(ruta=ruta,cambio='NUEVO' if ruta not in antes else 'MODIFICADO',sha256_antes=antes[ruta]['sha256'] if ruta in antes else 'NO_APLICA',sha256_despues=sha(p)))
    guardar(docs/'cambios_f5a.csv',modificados)
    inv=docs/'inventario_publicacion.csv';sello=docs/'inventario_publicacion.sha256'
    filas=[dict(ruta=str(p.relative_to(REPO)),rol=rol(str(p.relative_to(REPO))),bytes=p.stat().st_size,sha256=sha(p)) for p in archivos() if p not in (inv,sello)]
    guardar(inv,filas);sello.write_text(sha(inv)+'  inventario_publicacion.csv\n');verificar()


if __name__=='__main__':main()
