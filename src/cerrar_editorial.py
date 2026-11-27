"""Documentación, linaje y manifiesto de la revisión editorial posterior a F4.6."""
import csv
import json
import subprocess
import sys
from datetime import datetime,timezone
from pathlib import Path
from auditoria_f4 import REPO,archivos,sha,tabla
from cerrar_auditoria_f4 import rol,verificar


def guardar(p,filas,campos=None):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=campos or list(filas[0]),lineterminator='\n');w.writeheader();w.writerows(filas)


def anexo(p,marca,texto):p.write_text(p.read_text().split(marca)[0]+marca+texto)


def main():
    docs=REPO/'docs';evi=docs/'evidencias_editorial'
    qa=json.loads((evi/'navegador.json').read_text());assert qa['resultado']=='APROBADO'
    mapa=json.loads((evi/'validacion_mapa.json').read_text())
    ahora=datetime.now(timezone.utc).isoformat()
    (docs/'retroalimentacion_visualizacion_v1.md').write_text('''# Retroalimentación histórica de V1 · Data Visualization Team

Procedencia: texto original proporcionado por el usuario en esta conversación.
No es una nueva revisión del equipo. El usuario aclara que V2 y F4.6 **no han sido revisadas**
por Data Visualization Team. Tampoco se atribuye aprobación de la revisión actual.
Los estados siguientes describen comprobaciones técnicas nuestras, no aceptación académica.

## Comentarios originales sobre V1

> «¡Está quedando muy bien! 🙌 Es de los capítulos que mejor siguen el plan: la escena del drenaje (78.81 % con fosa contra 16.15 % del país) y la de los pozos (31 de 413 con lectura) cuentan algo claro, y nos encanta que digan lo que los datos NO demuestran.
>
> Sobre el LiDAR, coincidimos: así como está no dice nada, porque no se sabe dónde está ni qué tiene que ver con el agua. Te proponemos cambiarlo por un mapa de los 413 pozos sobre la zona urbana de Mérida, morado con lectura y gris sin lectura, si tu archivo de CONAGUA trae coordenadas. Eso sí muestra una zona y refuerza tu mejor hallazgo. Si prefieres dejar el LiDAR, ponle un mapita de ubicación y un dato medido, por ejemplo los metros de desnivel; así conecta con la idea de que en una ciudad plana el agua no escurre, se infiltra. Si no, déjalo solo en la versión web.
>
> Detallitos:
> Que el título del capítulo tenga hallazgo, por ejemplo “El agua bajo los pies: 8 de cada 10 casas en Yucatán desaguan a una fosa”.
> La escena de la carta F16-10 confunde, porque la carta es una región y no Mérida. Si haces el mapa de pozos, quítala; si se queda, que el título hable de los 257 km² de zona urbana.
> Usa un solo decimal (78.8 %).
> En la gráfica de pozos por año, la etiqueta “31” se encima con la línea.
> Agrega el rótulo “CAPÍTULO 08” y una frase puente al Acto 5 (salud).
> La página 5 sale en blanco.»

## Matriz de contraste con la versión vigente

| Observación V1 | Estado actual | Evidencia en código o salida | Acción necesaria |
|---|---|---|---|
| El título necesita un hallazgo | resuelta | index.html y ficha.md: porcentaje censal calculado; preparar_editorial.py | Revisión editorial del nuevo título |
| Al LiDAR le falta ubicación | resuelta desde F4.6 | visor_lidar/index.html, mapa-yucatan.svg, envolvente-lidar.geojson y brújula | Conservar; no eliminar por un comentario sobre V1 |
| Dato medido para contextualizar LiDAR | resuelta como apoyo | Envolvente real 412.85 × 401.06 m, captura y CRS documentados en F4.6 | No generalizar un relieve local a toda la ciudad ni inferir infiltración desde la imagen |
| Sustituir carta por mapa de 413 pozos | parcialmente resuelta | escena-2.csv y D3: 413 regionales; detalle de 61, 3 con lectura; CRS WGS84 validado | Enviar para nueva revisión editorial; no afirmar que 413 están en Mérida |
| Carta F16-10 confunde región y ciudad | resuelta técnicamente | Sale como escena principal; solo ZU/AH históricas sirven de contexto; plan B archivado en docs/alternativas/ | Confirmar aceptación de nueva escena 2 |
| Mostrar porcentajes a un decimal | resuelta | escenas.js, formato por defecto de un decimal; 78.8 % y 16.2 % desde conteos | No redondear los CSV ni reutilizar el 16.15 % del comentario como entrada |
| Etiqueta 31 sobre la línea | resuelta | .etiqueta-final, líder y fondo blanco; prueba geométrica en validar_editorial.py | Mantener prueba de no intersección |
| Rótulo CAPÍTULO 08 y acto | resuelta | Portada, ficha y tres HTML; rótulos en PDF | Revisión de integración |
| Puente al Acto 5 salud | resuelta | Ficha y última escena, texto visible también en impresión | Conservar en integración |
| Página 5 vacía | resuelta en las exportaciones actuales | Antes: F4.6 ya tenía 4 páginas sin blancos. Después: carta y A4 tienen 4 páginas con contenido | No atribuir una causa confirmada a V1; revisar otros motores si vuelve a ocurrir |
| Conservar límites de lo que no demuestran los datos | resuelta | Ficha y pies de escenas; cenote secundario sin contaminación medida | Conservar sin convertir vulnerabilidad conceptual en diagnóstico |

La revisión actual no reinició F1/F2/F3/F4.6. Conservó los CSV de escenas 1 y 3,
todo el visor y su nube, y reemplazó únicamente el CSV de escena 2 después de
validar su origen, CRS y representación. La página vacía de V1 no se reprodujo
en F4.6: no se presenta el ajuste de impresión como reparación causal de aquel PDF.
''')
    fuente=REPO/'booklet/datos/FUENTES.md'
    # Se edita únicamente la sección vigente de escena 2; los informes previos son históricos.
    texto=fuente.read_text();inicio=texto.index('## Escena 2');fin=texto.index('## Escena 3',inicio)
    texto=texto[:inicio]+'''## Escena 2 · mapa de registros de la red 3105 · revisión editorial

Se reemplaza la cobertura transversal como escena principal por un mapa de 413
registros de CONAGUA R082, filtro CVE_ACUI=3105. El original SHP es de puntos,
CRS WGS84 EPSG:4326 declarado; se contrastaron sus coordenadas con LATITUD y
LONGITUD del DBF, sin faltantes ni diferencias. NUM_POZO es único en la selección.
Lectura disponible en 2025 = PNE_2025 no nulo, incluyendo cero cuando es registro.
31 registros con lectura y 382 sin lectura; presencia no es calidad del agua.

Privacidad y precisión: se publican únicamente coordenadas generalizadas por
redondeo a 0.01 grados (~1 km), sin nombres de pozo, IDs oficiales ni lecturas
de profundidad. No son coordenadas sintéticas ni puntos desplazados al azar:
la transformación parte de las ubicaciones reales y se registra. 74 registros
comparten posiciones tras redondear; se conservan los 413 registros, sin jitter,
sin deduplicación indebida y con advertencia de superposición de símbolos.
No usar estas posiciones para ubicar predios o instalaciones individuales.

Contexto local sin solicitudes externas: Campeche, Yucatán y Quintana Roo,
distribución generalizada INEGI/geoBoundaries 2020, ya recuperada en F4.6.
Los contornos corresponden a estados, no al límite del acuífero. Como referencia
urbana se usan las clases originales ZU/AH de R161, carta F16-10 «Mérida», serie V,
2010–2011. No representan crecimiento ni el límite urbano o municipal actual.
Se simplifica una copia a 80 m en CRS métrico y se transforma desde ITRF1992/UTM16N
a WGS84 con operación disponible sin ballpark, exactitud declarada 2.2 m, muy
inferior al redondeo de posiciones. No se alteran SHP/ZIP originales.

El detalle se encuadra sobre la envolvente del mayor polígono ZU, ampliada 60 %
a cada lado para contexto. Se etiqueta como detalle cartográfico, no municipio.
Conteo dentro del encuadre sobre las posiciones publicadas: 61 registros,
3 con lectura. Es subconjunto de los 413, no suma adicional ni censo de Mérida.
La visión regional muestra todos los registros; no se extrapola fuera de la red.

Datos de pozos: CC BY 4.0 CONAGUA; cobertura INEGI de libre uso con atribución;
contorno CC BY 3.0 IGO. Fuentes y hashes originales en tabla y catálogo.
Contexto GeoJSON local: datos/contexto-pozos.geojson. Script: src/preparar_editorial.py.
Plan B de 17 clases archivado en docs/alternativas/escena-2-f16-10.csv; conserva
su SHA-256 anterior, no se entrega como cuarta escena ni se llama crecimiento.
La nueva escena es viable técnicamente y queda pendiente de revisión editorial;
la retroalimentación del Data Visualization Team corresponde solo a V1.

'''+texto[fin:]
    fuente.write_text(texto)
    anexo(fuente,'\n## Revisión editorial posterior a F4.6\n','''
Los CSV de escenas 1 y 3 conservan sus hashes y cálculos. Se presenta un decimal
en porcentaje sin redondear los conteos ni el contenido numérico de esos CSV.
La nueva escena 2 contiene 413 filas; el mapa y ficha se generan por scripts.
La lista anterior de entradas I–IV se conserva como antecedente de auditoría,
no son insumos del mapa actual. Reproducir en una copia de trabajo:

```sh
laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/preparar_editorial.py
LD_LIBRARY_PATH=laboratorio_local/.venv_f2/runtime/usr/lib/x86_64-linux-gnu PLAYWRIGHT_BROWSERS_PATH=laboratorio_local/navegadores_f2 laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/validar_editorial.py
laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/cerrar_editorial.py
python3 -B repo_publicable/src/cerrar_auditoria_f4.py --verificar
```

No ejecutar los cierres históricos para validar la revisión actual: generarían
los productos de su fase. El original R082 y su licencia siguen siendo los de F1/F3.
Los nuevos límites de publicación permiten solo posiciones generalizadas de una
red oficial pública, por la petición actual de mapa; no liberan nombres, datos
personales, profundidades ni geolocalización sensible de predios.
''')
    (REPO/'booklet/README.md').write_text('''# CAPÍTULO 08 · ACTO 4 · El agua bajo los pies

El título comunica el porcentaje censal de viviendas con fosa o tanque séptico.
Tres escenas: drenaje, mapa de registros regionales y cobertura/balance del 3105.
Escena 2: mapa viable; 413 registros regionales, no 413 pozos de Mérida. Su detalle
cartográfico es un subconjunto y la aceptación editorial sigue PENDIENTE.
La comparación histórica de crecimiento no se ha validado ni se reintroduce.

Desde la raíz del paquete: `python3 -m http.server 8000 --bind 127.0.0.1`.
Abrir http://127.0.0.1:8000/booklet/; detener con Ctrl+C. Recursos locales.
LiDAR: /visor_lidar/, conservado como apoyo. Cenote: /visor_lidar/cenote.html,
secundario y documental; sin contaminación medida ni expansión AR/3D.
PDF de revisión: docs/evidencias_editorial/booklet-revision-Letter.pdf y variante A4.
Fuentes en datos/FUENTES.md; informe vigente en docs/informe_editorial.md.
La retroalimentación recibida es histórica de V1, no aprobación de V2/F4.6.
No hay repositorio Git inicializado ni publicación.
''')
    anexo(REPO/'README.md','\n## Revisión editorial vigente\n','''
La escena 2 vigente es el mapa regional de registros del acuífero 3105, con detalle
cartográfico de la carta F16-10; no crecimiento urbano ni inventario de Mérida.
La carta de 17 clases queda archivada como plan B. Aceptación editorial PENDIENTE.
El título incorpora el hallazgo censal, los porcentajes visibles usan un decimal
y el puente al Acto 5 queda impreso. CSV1/3 y visor F4.6 conservan sus hashes.
Las descripciones anteriores de fases y sus garantías corresponden a esos cierres.
Validación vigente: `src/cerrar_auditoria_f4.py --verificar`; regeneración:
`src/preparar_editorial.py`, `src/validar_editorial.py`, `src/cerrar_editorial.py`.
Informe y PDF en docs/informe_editorial.md y docs/evidencias_editorial/.
No se declara que Data Visualization Team haya revisado V2, F4.6 o esta revisión.
''')
    cat=tabla(docs/'catalogo_fuentes.csv')
    for r in cat:
        if r['fuente_id']=='R082':
            r['restricciones']='Atribuir CONAGUA y cambios; mapa autorizado con posiciones generalizadas 0.01°; no nombres, IDs oficiales, profundidad ni predios'
            nota='Revisión editorial: mapa 413 registros generalizados; ver FUENTES.md y validacion_mapa.json; no son 413 pozos de Mérida'
            if nota not in r['observaciones']:r['observaciones']+=' | '+nota
    guardar(docs/'catalogo_fuentes.csv',cat)
    licencias=docs/'licencias_publicacion.md'
    licencias.write_text(licencias.read_text().replace('Identificación, filtrado y agregación declarados; sin coordenadas de pozos','Identificación y agregación declaradas; ubicaciones generalizadas autorizadas, sin coordenadas exactas ni IDs'))
    anexo(licencias,'\n## Revisión editorial del mapa de registros\n','''
El nuevo mapa deriva de la red oficial pública R082, CC BY 4.0. La petición actual
autoriza representación cartográfica; se publica solo redondeo a 0.01 grados,
sin nombres, identificadores oficiales, profundidades o localización de predios.
Esto sustituye la decisión interna anterior de omitir toda coordenada del booklet;
no modifica la licencia CONAGUA ni elimina restricciones sobre datos sensibles.
El contexto urbano usa INEGI serie V; contornos de tres estados, INEGI/geoBoundaries,
CC BY 3.0 IGO, misma distribución ya auditada. No hay nuevas fuentes descargadas.
''')
    anexo(docs/'reproduccion.md','\n## Revisión editorial vigente\n','''
Secuencia de actualización en copia de trabajo: src/preparar_editorial.py,
src/validar_editorial.py y src/cerrar_editorial.py. Entorno F2 ya documentado;
sin dependencias nuevas. Comandos completos en booklet/datos/FUENTES.md.
La escena 2 tiene ahora 413 filas. El plan B y la ficha histórica están en
docs/alternativas/; las pruebas F3 verifican allí las cifras de aquella fase,
y tests/test_editorial.py comprueba el producto actual desde el ZIP original.
El manifiesto vigente es manifest_editorial.csv; F3 y F4.6 siguen históricos.
No ejecutar sus generadores de cierre sobre la revisión actual para comprobarla.
Las ocho pruebas del paquete pueden ejecutarse sin laboratorio; las pruebas
completas (30) necesitan los originales y el estado F2 como antes.
La representación usa posiciones generalizadas, no geolocalización exacta.
''')
    guardar(docs/'estado_editorial.csv',[dict(escena=n,registros=filas,estado='LISTA_LOCAL_REVISION_PENDIENTE',alcance=alcance) for n,filas,alcance in ((1,12,'Drenaje México/Yucatán 2020, presentación a un decimal'),(2,413,'Mapa regional 3105, detalle cartográfico de 61 registros; no municipio'),(3,65,'Cobertura anual y balance administrativo; sin profundidad o presión RHA'))])
    manifest=[]
    for carpeta in ('booklet','visor_lidar'):
        for p in sorted((REPO/carpeta).rglob('*')):
            if p.is_file():manifest.append(dict(ruta=str(p.relative_to(REPO)),bytes=p.stat().st_size,sha256=sha(p)))
    guardar(docs/'manifest_editorial.csv',manifest)
    lin=tabla(docs/'linaje_datos.csv');campos=list(lin[0]);lin=[r for r in lin if not r['ejecucion_id'].startswith('EDITORIAL-')]
    entradas=[('laboratorio_local/raw/repositorio_original/08_datos_gob_mx/conagua_aguas_subterraneas/red_piezometrica.zip','booklet/datos/escena-2.csv','src/preparar_editorial.py','Filtro exacto 3105; PNE2025 no nulo; redondeo 0.01°, sin identificadores oficiales'),
        ('laboratorio_local/raw/repositorio_original/06_geoportal_merida/sustitutos_publicos/uso_suelo_inegi/F16-10_usv_serieV_s.zip','booklet/datos/contexto-pozos.geojson','src/preparar_editorial.py','ZU/AH 2010-2011; simplificación 80m; ITRF1992→WGS84 sin ballpark'),
        ('laboratorio_local/raw/metadatos/f46/mex_adm1_simplified.geojson','booklet/datos/contexto-pozos.geojson','src/preparar_editorial.py','Contornos de tres estados, no frontera del acuífero')]
    entradas.extend(('repo_publicable/booklet/datos/escena-'+str(n)+'.csv','booklet/ficha.md','src/preparar_editorial.py','Cifras recalculadas y redondeadas solo al presentar') for n in (1,2,3))
    entradas.append(('repo_publicable/booklet/datos/escena-2.csv','docs/evidencias_editorial/booklet-revision-Letter.pdf','src/validar_editorial.py','D3 desde CSV; gráfico y PDF con cuatro páginas no vacías'))
    for i,(entrada,salida,script,params) in enumerate(entradas,1):
        lin.append(dict(ejecucion_id=f'EDITORIAL-{i:03}',fecha_utc=ahora,dataset_entrada=entrada,sha256_entrada=sha(REPO.parent/entrada),
            script_transformacion='repo_publicable/'+script,version_codigo=sha(REPO/script),parametros=params,
            ambiente='Entorno F2; Chromium '+qa['navegador'],dataset_salida=salida,sha256_salida=sha(REPO/salida),ubicacion_salida='repo_publicable/'+salida,
            prueba_validacion='tests/test_editorial.py y validar_editorial.py',resultado='VALIDADA_LOCAL',observaciones='Revisión editorial pendiente; no Git/publicación'))
    guardar(docs/'linaje_datos.csv',lin,campos)
    log=evi/'pruebas.txt'
    if log.exists():log.write_text(log.read_text().replace(str(REPO.parent),'WORKSPACE'))
    r=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s',str(REPO/'tests'),'-v'],capture_output=True,text=True)
    log.write_text((r.stdout+r.stderr).replace(str(REPO.parent),'WORKSPACE'))
    assert r.returncode==0,r.stderr
    (docs/'informe_editorial.md').write_text(f'''# Revisión editorial y metodológica posterior a F4.6

Fecha UTC: {ahora}. No se reiniciaron las fases previas ni se inicializó Git o publicó.
Retroalimentación recibida del usuario: histórica de V1. Data Visualization Team
no ha revisado V2/F4.6 ni esta revisión. Ver retroalimentacion_visualizacion_v1.md.

## Decisión de escena 2

**Mapa de pozos viable y seleccionado**, con 413 registros reales del acuífero
3105, 31 con lectura y 382 sin lectura en 2025. No son 413 pozos de Mérida.
Coordenadas SHP y DBF coinciden, sin faltantes; WGS84 EPSG:4326 declarado.
Filtro por CVE_ACUI y unicidad NUM_POZO comprobados; filas sin lectura conservadas.
Los registros cubren Campeche (199), Quintana Roo (48) y Yucatán (166).
Morado con lectura, gris sin lectura. Contexto de tres estados y cobertura
urbana ZU/AH 2010–2011 de INEGI; detalle encuadrado sobre el mayor polígono ZU
de la carta F16-10 «Mérida», no límite municipal ni superficie urbana actual.
Transformación ITRF1992→WGS84 sin ballpark, exactitud declarada 2.2 m.
Ubicaciones publicadas generalizadas a 0.01° (~1 km), sin nombres o IDs oficiales.
74 registros comparten ubicación tras generalizar: se permiten superposiciones,
no se inventan desplazamientos y se conservan las 413 filas/símbolos regionales.
El detalle representa 61 registros, 3 con lectura; es subconjunto, no suma extra.
No se infiere cobertura total, contaminación ni causalidad. El plan B conserva
sus 17 filas y hash previo en docs/alternativas/escena-2-f16-10.csv.

## Cambios editoriales

Título: «El agua bajo los pies: 78.8 % de las viviendas de Yucatán usan fosa o tanque séptico».
CAPÍTULO 08 · ACTO 4 en portada, ficha y las tres escenas. Pregunta común
«¿Para quién está creciendo Mérida?» y puente explícito al Acto 5 · Salud.
Introducción, ficha, fuentes y rótulos coherentes con drenaje y cobertura de lectura.
Porcentajes visibles: 78.8 % en Yucatán, 16.2 % en México; 7.5 % de la red con
lectura. Se redondea una vez desde conteos, no desde los porcentajes del feedback.
CSV de escenas 1 y 3 intactos por SHA-256; se preservan cálculos y unidades.
Etiqueta «31» separada de la serie con línea guía y halo blanco; sin intersección.

## Página en blanco e impresión

Se exportó primero la versión F4.6 sin editar: ya tenía cuatro páginas con
contenido, sin página 5 vacía. La incidencia de V1 **no se reprodujo**; no se
atribuye a un error de CSS confirmado en aquella versión. El CSS anterior
forzaba break-after en cada sección y usaba :last-child aunque tenía un párrafo
hermano posterior; se eliminó ese patrón en la nueva composición, con saltos
solo entre secciones y título de portada dimensionado para el hallazgo largo.
La nueva estructura no deja un contenedor final vacío ni altura mínima de relleno.
Chromium exporta carta y A4: cuatro páginas cada uno, todas con contenido,
rótulo y cifras verificables. Cada escena individual ocupa una página.
PDF: docs/evidencias_editorial/booklet-revision-Letter.pdf y variante A4.
Evidencia previa: diagnostico_impresion_previo.json; evidencia final: navegador.json.
No es una prueba de todos los motores PDF o impresoras físicas.

## Validación y apoyos preservados

30 pruebas automáticas aprobadas: 26 del proyecto y 4 de esta revisión. Las
pruebas históricas F3 usan su ficha y plan B archivados para no confundir fases;
las actuales comparan mapa/ficha/CSV vigentes desde originales. Contrato nuevo
manifest_editorial.csv, sin reemplazar los manifiestos F3/F4.6 históricos.
Chromium {qa['navegador']}: tres HTML D3, CSV por ruta relativa, un decimal,
413 símbolos regionales con color y estado correspondientes al CSV, detalle
de 61, etiquetas sin solapamiento ni salida del viewBox, móvil sin desborde.
Cero errores JS, respuestas HTTP fallidas o solicitudes externas.

Todo visor_lidar/ conserva los hashes de F4.6: nube de 39,922 puntos, mapa,
brújula y explicaciones. Solo apoyo técnico; no sustituye escenas ni demuestra
cuevas o contaminación. El cenote documental se conserva sin expansión.
No hay descargas de nuevas fuentes, instalación, AR, malla nueva ni QR.
Catálogo, linaje, estado, inventario y pruebas documentan la selección actual.

## Reproducción y pendientes

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory repo_publicable
```

Abrir http://127.0.0.1:8000/booklet/ y /visor_lidar/; detener con Ctrl+C.
Scripts: preparar_editorial.py, validar_editorial.py y cerrar_editorial.py,
con comandos de entorno en booklet/datos/FUENTES.md. Para verificar sin cambios:
python3 -B repo_publicable/src/cerrar_auditoria_f4.py --verificar.

Pendiente: revisión del usuario y nueva aceptación editorial del equipo integrador,
destino y permisos de publicación, además de respaldo externo del laboratorio.
No se solicita ni asume autorización Git/publicación en esta fase.
''')
    anexo(docs/'diario_validaciones.md','\n## Revisión editorial posterior a F4.6\n',f'\n{ahora}: mapa real viable, plan B archivado, presentación a un decimal y PDF sin blancos. 30 pruebas y Chromium aprobados. Sin Git ni publicación.\n')
    inv=docs/'inventario_publicacion.csv';sello=docs/'inventario_publicacion.sha256'
    filas=[dict(ruta=str(p.relative_to(REPO)),rol=rol(str(p.relative_to(REPO))),bytes=p.stat().st_size,sha256=sha(p)) for p in archivos() if p not in (inv,sello)]
    guardar(inv,filas);sello.write_text(sha(inv)+'  inventario_publicacion.csv\n');verificar()


if __name__=='__main__':main()
