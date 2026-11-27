"""Documenta resultados ejecutados y congela el paquete; no publica ni usa Git."""
import csv
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from comun import RAIZ, REPO, LAB, DATOS, tabla, sha


def csv_escribir(path, filas, campos=None):
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=campos or list(filas[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(filas)


def main():
    log = LAB/'logs/f3'
    qa = json.loads((log/'validacion_navegador.json').read_text())
    assert qa['resultado'] == 'APROBADO'
    assert sha(REPO/'booklet/img/relieve-lidar.png') == qa['captura_sha256']
    prep = json.loads((log/'preparacion.json').read_text())
    for r in prep['csv']:
        assert sha(REPO/r['ruta']) == r['sha256']
    ahora = datetime.now(timezone.utc).isoformat()
    catpath = REPO/'docs/catalogo_fuentes.csv'
    catalogo = tabla(catpath)
    api = 'https://www.datos.gob.mx/api/3/action/package_show?id=aguas_subterraneas'
    evidencia = 'laboratorio_local/raw/metadatos/f3/aguas_subterraneas_api.json'
    for r in catalogo:
        if r['fuente_id'] in ('R081','R082'):
            r['licencia'] = 'CC BY 4.0; ficha oficial datos.gob.mx, licencia del conjunto aguas_subterraneas'
            r['restricciones'] = 'Atribuir CONAGUA, enlazar licencia e indicar transformaciones; no publicar geolocalización de pozos'
            r['evidencia_verificacion'] = evidencia+'; SHA-256 '+sha(RAIZ/evidencia)
            r['alcance_validacion'] = 'Original F1 intacto y transformación F2 comprobados; URL exacta de distribución incluida en ficha oficial con CC BY 4.0; selección F3 solo 3105'
            r['fecha_consulta_utc'] = ahora
    csv_escribir(catpath,catalogo)
    fuentes = DATOS/'FUENTES.md'
    anterior = log/'estado_f2/FUENTES.md'
    if not anterior.exists():
        anterior.write_bytes(fuentes.read_bytes())
    texto = anterior.read_text()
    secciones12 = texto.split('## Escena 1')[1].split('## Escena 3')[0]
    tabla_hashes = texto.split('## Entradas efectivamente usadas y hashes')[1].split('NASA y OpenTopography')[0]
    # R083 fue auditado en F2, pero no forma parte de ninguna cifra final.
    tabla_hashes = '\n'.join(x for x in tabla_hashes.splitlines() if not x.startswith('| R083 |'))
    nuevas_fuentes = '''# Fuentes y procedimientos definitivos · F3

Entradas estadísticas y geométricas: exclusivamente originales recuperados en F1.
F3 recuperó metadatos de licencia, D3 y Outfit; no incorporó observaciones nuevas.
CSV UTF-8, coma, punto decimal; conservar códigos territoriales como cadenas.
Los porcentajes se recalculan desde conteos/áreas y solo se redondean al presentar.

## Escena 1'''+secciones12.replace('condicionada editorialmente','alternativa final, comunicación editorial pendiente')+'''
## Escena 3 · red parcial y balance del acuífero 3105

65 registros finales: conteos y cobertura anual de lecturas no nulas de PNE,
y cinco términos del balance administrativo. Filtro exacto CVE_ACUI=3105;
identidad única NUM_POZO. Los 413 pozos identificados son los de esta red,
no un censo de todas las extracciones. En 2025, 31 tienen lectura y 382 no.
Cobertura = 100 × pozos con lectura / pozos identificados. No imputar faltantes.
Un cero registrado no se elimina. Cambios en muestra anual no prueban cambio
de nivel. No se publican coordenadas, nombres de pozos ni profundidades absolutas.
Definición y referencia vertical de PNE siguen pendientes para interpretar alturas.

Balance: recarga, descarga natural comprometida, VEAS, VCAS y disponibilidad.
Unidad hm³/año (millones de m³/año). Corte 30/12/2022, publicación 09/11/2023.
Disponibilidad = recarga − descarga natural comprometida − VEAS.
VEAS = VCAS + VEALA + VAPTYR + VAPRH: es término administrativo, no aforo directo.
No se usan las geometrías del balance por discrepancia .prj/.qmd.
[Definiciones y corte, DOF](https://dof.gob.mx/nota_detalle_popup.php?codigo=5708074).
Los campos de muestra vacíos en términos del balance significan no aplica.

R083 (presión por RHA) fue auditado en F2 pero se excluye del CSV final porque
no se confirmó licencia específica de esa distribución. La copia F2 de 78 filas
permanece en laboratorio_local/logs/f3/estado_f2/. No se atribuye presión RHA XII
al acuífero ni se presenta una cifra de presión exclusiva del 3105.
Scripts: src/acuifero.py y selección en src/preparar_f3.py.

## Atribución y permisos

INEGI: Censo de Población y Vivienda 2020 y Uso de Suelo y Vegetación, serie V,
carta F16-10. Libre uso con reconocimiento de fuente conforme a
[Términos INEGI](https://www.inegi.org.mx/inegi/terminos.html).
La copia de condiciones examinada en F1 se conserva en el laboratorio.

CONAGUA: Red piezométrica, edición 2025, y Disponibilidad de agua subterránea,
corte 2022. La [ficha oficial del conjunto](https://www.datos.gob.mx/es/dataset/aguas_subterraneas)
declara [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
El [API oficial de metadatos](https://www.datos.gob.mx/api/3/action/package_show?id=aguas_subterraneas)
incluye las URL exactas de las dos distribuciones recuperadas en F1.
Evidencia JSON preservada con SHA-256 en el catálogo. Esta consulta valida las
condiciones actuales del conjunto; no reemplaza ni actualiza los bytes históricos
de F1. Productos del equipo: agregación, filtrado y porcentajes; indicar cambios.

## Entradas utilizadas y SHA-256
'''+tabla_hashes+'''
Las series I–IV se usan para auditar comparabilidad, no para calcular crecimiento.
Cada entrada conserva URL oficial y URL de copia/commit en docs/catalogo_fuentes.csv.
Hashes de archivos finales: docs/manifest_entrega_f3.csv.

## LiDAR complementario

LIDAR_OT_L1S446, DOI https://doi.org/10.5069/G9TH8JX9. Captura NASA G-LiHT
abril–mayo de 2013, reprocesada por Britton y publicada 04/11/2026.
NASA y OpenTopography son una sola captura, no dos fuentes independientes.
399,212 puntos originales; 39,922 usados por selección determinística cada décimo
punto. EPSG:32616 + EPSG:5773, metros. Solo traslación y float32, sin interpolar.
CC BY 4.0: Britton / NASA Goddard G-LiHT / OpenTopography, UC_BearcatAI_2025.
Captura real del visor en img/relieve-lidar.png, créditos en img/CREDITOS.md.
No representa cuevas, cenotes específicos ni profundidad del agua.

## Reproducción

Desde el workspace, con el entorno local documentado en docs/entorno_f2.md:

```sh
laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/ejecutar_f2.py
laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/preparar_f3.py
laboratorio_local/.venv_f2/bin/python -B -m unittest discover -s repo_publicable/tests -v
LD_LIBRARY_PATH=laboratorio_local/.venv_f2/runtime/usr/lib/x86_64-linux-gnu PLAYWRIGHT_BROWSERS_PATH=laboratorio_local/navegadores_f2 laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/validar_booklet_f3.py
laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/cerrar_f3.py
laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/verificar_paquete_f3.py
```

F2 reconstruye la selección de trabajo de 78 filas; F3 vuelve a seleccionar las
65 definitivas. Ejecutar ambas fases en ese orden. Las pruebas F2 preservan el
contrato histórico sobre la instantánea F2; las F3 verifican los CSV actuales.
No ejecutar documentar_f2.py después del cierre F3: describe el producto histórico.
La entrega no se ha publicado. Cambio de escena 2 pendiente de comunicación al
Data Visualization Team. V4 es vigente por confirmación escrita del usuario;
el PDF V3 solicitado no está disponible en este workspace.
'''
    fuentes.write_text(nuevas_fuentes,encoding='utf-8')
    meta=json.loads((REPO/'visor_lidar/metadatos.json').read_text())
    (REPO/'booklet/img/CREDITOS.md').write_text(f'''# Relieve LiDAR real · créditos y transformaciones

Identificador: {meta['fuente_id']}. DOI: {meta['doi']}.
Captura: {meta['captura']}, NASA G-LiHT AMIGA-Carb. Reprocesamiento: Britton 2026;
publicación {meta['publicacion']}. NASA/OpenTopography son una sola campaña.
Cobertura: una tesela parcial al sur de Mérida, aproximadamente 413 × 401 m;
no cobertura continua de Yucatán ni modelo de un cenote identificado.
CRS: {meta['crs']}, metros; WGS84 UTM16N y referencia vertical EGM96.
LAS 1.4, formato de punto 6 en LAZ; clases 2 y 8. No se generó geometría.
{meta['puntos_originales']:,} puntos originales; {meta['puntos_publicables']:,} usados.
Selección determinística: índices 0,10,20… del orden original, sin aleatoriedad.
Se resta un origen común y se convierte XYZ a float32. Error máximo de conversión:
{meta['error_maximo_conversion_m']:.9f} m; cada punto se coteja con su original.
Origen absoluto y WKT completos se conservan en el informe privado F2 del laboratorio.
Recurso web: visor_lidar/puntos.bin, {meta['bytes']:,} bytes, SHA-256 {meta['sha256']}.

Licencia de datos y adaptación: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Crédito: {meta['credito']}. Captura de pantalla: Equipo 7, visor WebGL propio,
Chromium/SwiftShader, exageración vertical 1×, todos los puntos seleccionados.
PNG SHA-256: {qa['captura_sha256']}.
La captura se genera con src/validar_booklet_f3.py a partir de los puntos reales.
El LiDAR aéreo muestra superficie, no cuevas, profundidad ni calidad del acuífero.
No se crea QR porque aún no existe URL pública funcional.

Heidelberg Hells Bells es una fuente independiente de Quintana Roo y requiere
seguir su licencia CC BY-SA 4.0. INEGI requiere comprobar origen LiDAR de cada
producto antes de contar una tercera captura; no se integraron modelos nuevos.
''',encoding='utf-8')
    (REPO/'booklet/README.md').write_text('''# El agua bajo los pies · Equipo 7

Capítulo local en español: tres escenas D3 7.9.0, ficha y fuentes.
Desde el workspace:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory repo_publicable
```

Abrir http://127.0.0.1:8000/booklet/ y, como complemento,
http://127.0.0.1:8000/visor_lidar/. Detener con Ctrl+C.
Se requiere HTTP para cargar CSV y módulos; no abrir con file://.
D3 y Outfit están incluidos con licencias, sin solicitudes externas.
Imprimir en tamaño carta, escala 100%: portada y una página por escena.
En teléfono las gráficas permiten desplazamiento horizontal para conservar etiquetas.

Escena 2: alternativa transversal de carta F16-10, no crecimiento histórico;
comunicar el cambio al Data Visualization Team antes de integrar el capítulo.
La ficha está en ficha.md y las fuentes en datos/FUENTES.md.
No se han publicado archivos ni se ha creado un repositorio remoto.
''',encoding='utf-8')
    estados=[dict(escena=1,estado='LISTA',registros=len(tabla(DATOS/'escena-1.csv')),alcance='Drenaje México/Yucatán 2020',pendiente='Publicación autorizada'),
        dict(escena=2,estado='CONDICIONADA_EDITORIALMENTE',registros=len(tabla(DATOS/'escena-2.csv')),alcance='Alternativa de cobertura regional serie V; histórico I–V BLOQUEADO',pendiente='Comunicar cambio al Data Visualization Team; no se ha enviado mensaje'),
        dict(escena=3,estado='LISTA',registros=len(tabla(DATOS/'escena-3.csv')),alcance='Solo 3105: conteos/cobertura y balance administrativo',pendiente='Profundidad y presión exclusivas no calculadas; no forman parte de esta escena')]
    csv_escribir(REPO/'docs/estado_f3.csv',estados)
    resultado = subprocess.run([sys.executable,'-B','-m','unittest','discover','-s',str(REPO/'tests'),'-v'],capture_output=True,text=True)
    (log/'pruebas_automaticas.txt').write_text(resultado.stdout+resultado.stderr)
    assert resultado.returncode==0,resultado.stderr
    # Linaje F3: aristas con hashes de entrada, código y salida; se preservan fases anteriores.
    linpath=REPO/'docs/linaje_datos.csv'
    viejo=tabla(linpath)
    filas=[r for r in viejo if not r['ejecucion_id'].startswith('F3-')]
    def arista(entrada,salida,script,params):
        filas.append(dict(ejecucion_id=f'F3-{len(filas)+1:04}',fecha_utc=ahora,
            dataset_entrada=str(entrada.relative_to(RAIZ)),sha256_entrada=sha(entrada),
            script_transformacion=str(script.relative_to(RAIZ)),version_codigo=sha(script),parametros=params,
            ambiente='Python '+platform.python_version()+'; D3 7.9.0; Chromium '+qa['navegador'],
            dataset_salida=str(salida.relative_to(RAIZ)),sha256_salida=sha(salida),ubicacion_salida=str(salida.relative_to(RAIZ)),
            prueba_validacion='unittest F2/F3 y Chromium HTTP/CSV/impresión',resultado='APROBADO',
            observaciones='Fase local; no publicación ni modificación de raw'))
    script=REPO/'src/preparar_f3.py'
    for n in (1,2,3):
        csvpath=DATOS/f'escena-{n}.csv'
        arista(log/f'estado_f2/escena-{n}.csv',csvpath,script,'Identidad F2' if n!=3 else 'nivel_geografico=acuifero; codigo_territorial=3105; excluye RHA')
        arista(csvpath,REPO/'booklet/ficha.md',script,'Cifra recalculada desde conteos o área; redondeo presentación a dos decimales')
        arista(csvpath,log/f'escena-{n}.pdf',REPO/'src/validar_booklet_f3.py','D3 consume CSV relativo; graficas/escenas.js SHA-256 '+sha(REPO/'booklet/graficas/escenas.js'))
    arista(REPO/'visor_lidar/puntos.bin',REPO/'booklet/img/relieve-lidar.png',REPO/'src/validar_booklet_f3.py','Captura real WebGL; vertical 1×; selección de F2 inalterada')
    csv_escribir(linpath,filas,list(viejo[0]))
    informe=f'''# Informe final F3 · El agua bajo los pies

Fecha UTC de cierre: {ahora}. Entrega del equipo: 27/11/2026, 23:59, America/Mexico_City.
F3 termina en validación local. No se publicó, creó remoto ni cambió historia Git.
V4 es vigente por confirmación escrita previa del usuario; V3 no está en el workspace.
Se conservaron informes F1/F2 e instantánea F2. No se modificaron archivos raw.

## Estado de escenas y cifras comprobadas

| Escena | Registros | Estado y hallazgo |
|---|---:|---|
| Drenaje | 12 | LISTA: {prep['cifras'][0]['presentacion']} de viviendas de Yucatán con fosa/tanque, 2020 |
| Territorio | 17 | Alternativa terminada, CONDICIONADA editorialmente: {prep['cifras'][1]['presentacion']} de la carta F16-10 en ZU, 2010–2011 |
| Acuífero | 65 | LISTA: {prep['cifras'][2]['presentacion']} de la red con lectura en 2025, 31 de 413 |

Las cifras proceden del CSV, no de constantes estadísticas en JavaScript.
Cada HTML carga su CSV por ruta relativa. D3 7.9.0 y Outfit se sirven localmente
con licencias incluidas. SVG viewBox, etiquetas visibles sin hover, paleta requerida.

## Resolución metodológica

El crecimiento urbano histórico I–V sigue BLOQUEADO: CRS específicos ausentes
en I/III/IV, clasificación y límite urbano no armonizados. Se examinó la auditoría
de cinco series, no se asignaron proyecciones por conjetura. La alternativa usa
la carta completa V en proyección equivalente, conserva ZU/AH y no extrapola.
El nombre «Mérida» corresponde a la carta F16-10, no al municipio o ciudad.
Se debe comunicar el cambio al Data Visualization Team antes de integración;
no se ha enviado mensaje ni se afirma aceptación académica del cambio.

La escena 3 usa solo 3105: 413 pozos identificados; muestra 2025 de 31, no 413
mediciones. Se separan conteos de red y balance hm³/año con corte 2022.
No hay profundidad absoluta ni indicador de presión exclusiva del 3105.
Se excluyeron 13 filas RHA del derivado F2: licencia específica SINA no confirmada.
El derivado anterior queda intacto en laboratorio, no en los CSV del booklet.

Licencias R081/R082: metadatos oficiales CONAGUA en datos.gob.mx declaran CC BY 4.0
y contienen URL exacta de ambos ZIP. JSON y hash en catálogo/FUENTES.md.
No se confunde validar una página con validar el archivo: los ZIP F1 y cálculos
fueron comprobados por las pruebas desde fuentes originales. INEGI: libre uso y
atribución. D3: ISC; Outfit: OFL; LiDAR/adaptación: CC BY 4.0 con créditos.

## Pruebas ejecutadas

13 pruebas unittest aprobadas (8 de F2 sobre su instantánea y 5 sobre entrega F3).
Cobertura: integridad raw/productos, denominadores, clases/superficies, filtro de
pozos, balance, cada punto LiDAR, selección final, esquema, duplicados, fuentes,
privacidad de campos, licencias y correspondencia ficha/CSV.
Evidencia: laboratorio_local/logs/f3/pruebas_automaticas.txt.

Chromium {qa['navegador']}: tres HTML individuales y capítulo completo HTTP 200;
sin errores JavaScript, respuestas fallidas ni solicitudes externas. Se bloquearon
recursos externos para verificar autonomía. Cifras/filas del DOM coinciden con CSV.
No hay etiquetas SVG fuera del viewBox ni solapamientos entre textos.
Escritorio 1280 px y móvil 390 px sin desborde de página; las gráficas conservan
desplazamiento horizontal propio en móvil. Revisión visual de capturas realizada.
PDF: tres escenas de una página y capítulo de cuatro páginas, con cifras extraídas
desde PDF. Evidencias PNG/PDF y JSON en laboratorio_local/logs/f3/.
La comprobación de paquete coteja todos los archivos del manifiesto, diez aristas
F3 y enlaces HTML locales; resultado en logs/f3/prueba_paquete.txt. Ejecutarla
después de cerrar_f3.py; falla si cambian archivos congelados o hashes del linaje.
La prueba no sustituye una impresión física ni prueba AR en dispositivo real.

Comandos de reproducción completos en booklet/datos/FUENTES.md.
También se ejecutó git status --short en la raíz: «fatal: not a git repository».
No se inicializó Git ni se alteró ningún directorio protegido.

## LiDAR

Visor F2 conservado, {meta['puntos_publicables']:,} de {meta['puntos_originales']:,}
puntos reales, cada décimo punto, sin interpolación ni alturas artificiales.
CRS {meta['crs']}. Captura real sin exageración vertical en
booklet/img/relieve-lidar.png; créditos completos en img/CREDITOS.md.
Recurso binario {meta['bytes']:,} bytes. WebGL cargado sin error, hash verificado.
Abrir /visor_lidar/ mediante el mismo servidor del booklet. NASA/OpenTopography
permanecen en una familia. INEGI y Heidelberg siguen pendientes para otras capturas
independientes; Hells Bells es Quintana Roo y CC BY-SA 4.0. Sin AR completo ni QR.

## Preparación de publicación

Revisar docs/manifest_entrega_f3.csv, docs/estado_f3.csv y booklet/ficha.md.
Confirmar destino escrito: main del repositorio oficial, o URL sustituta aceptada
por Data Visualization Team y TI, además de autorización del propietario.
repo_publicable limpio no sustituye automáticamente al oficial. Falta confirmar
permisos y autorización de publicación; no se realizaron comprobaciones remotas
de commit/main/booklet porque no se publicó. No presentar esos controles como aprobados.
Mantener laboratorio/raw, entornos y evidencias pesadas fuera del repositorio.
Antes de commit: revisar .gitignore, tamaños y git status/diff en el destino real.
No se incluyen datos personales ni coordenadas de pozos en el booklet; inspección
de campos y rutas ejecutada, sin afirmar un análisis automatizado exhaustivo de PII.
'''
    (REPO/'docs/informe_f3.md').write_text(informe,encoding='utf-8')
    diario=REPO/'docs/diario_validaciones.md'
    texto_diario=diario.read_text()
    marca='\n## Cierre F3\n'
    texto_diario=texto_diario.split(marca)[0]
    diario.write_text(texto_diario+marca+f'\n{ahora}: 13 pruebas y QA Chromium aprobados. Escenas 12/17/65 filas; alternativa editorial pendiente. Ver informe_f3.md. No publicación.\n')
    productos=[]
    for carpeta in ('booklet','visor_lidar'):
        for p in sorted((REPO/carpeta).rglob('*')):
            if p.is_file():
                assert p.stat().st_size < 100*1024*1024
                productos.append(dict(ruta=str(p.relative_to(REPO)),bytes=p.stat().st_size,sha256=sha(p)))
    csv_escribir(REPO/'docs/manifest_entrega_f3.csv',productos)
    (log/'cierre.json').write_text(json.dumps(dict(fecha_utc=ahora,script_sha256=sha(Path(__file__)),
        pruebas_automaticas=13,resultado='APROBADO_LOCAL',archivos=len(productos),bytes=sum(r['bytes'] for r in productos),
        manifest_sha256=sha(REPO/'docs/manifest_entrega_f3.csv')),ensure_ascii=False,indent=2))
    print((log/'cierre.json').read_text())


if __name__=='__main__':
    main()
