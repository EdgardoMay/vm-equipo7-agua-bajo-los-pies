# Fuentes y procedimientos definitivos · F3

Entradas estadísticas y geométricas: exclusivamente originales recuperados en F1.
F3 recuperó metadatos de licencia, D3 y Outfit; no incorporó observaciones nuevas.
CSV UTF-8, coma, punto decimal; conservar códigos territoriales como cadenas.
Los porcentajes se recalculan desde conteos/áreas y solo se redondean al presentar.

## Escena 1 · destino del drenaje · lista

Censo de Población y Vivienda INEGI 2020, Excel nacional, hoja 14.
Seleccionar las dos filas Total/Total para México y Yucatán. Unidad: viviendas
particulares habitadas; porcentaje sobre total de viviendas de cada territorio.
Seis categorías excluyentes: red pública, fosa/tanque séptico, barranca/grieta,
río/lago/mar, sin drenaje y no especificado. Red+fosa+otros con drenaje = subtotal;
subtotal+sin drenaje+no especificado = denominador. México incluye Yucatán.
Fosa séptica no equivale a alcantarillado ni demuestra tratamiento.
Porcentaje = 100 × viviendas / viviendas_total; conservar precisión y redondear
solo al presentar. No usar los porcentajes redondeados del derivado como entrada.
Referencia 2020; elaboración del tabulado 25/01/2021. Libre uso INEGI con atribución.
Script: src/drenaje.py.

## Escena 2 · mapa de registros de la red 3105 · revisión editorial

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

## Escena 3 · red parcial y balance del acuífero 3105

65 registros finales: conteos y cobertura anual de lecturas no nulas de PNE,
y cinco términos del balance administrativo. Filtro exacto CVE_ACUI=3105;
identidad única NUM_POZO. Los 413 pozos identificados son los de esta red,
no un censo de todas las extracciones. En 2025, 31 tienen lectura y 382 no.
Cobertura = 100 × pozos con lectura / pozos identificados. No imputar faltantes.
Un cero registrado no se elimina. Cambios en muestra anual no prueban cambio
de nivel. No se publican coordenadas, nombres de pozos ni profundidades absolutas.
Definición y referencia vertical de PNE siguen pendientes para interpretar alturas.

Balance: recarga, descarga natural comprometida, volumen de extracción de aguas subterráneas (VEAS), VCAS y disponibilidad.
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


| ID | Archivo original | URL original | SHA-256 |
|---|---|---|---|
| R076 | cpv2020_b_eum_16_vivienda.xlsx | https://www.inegi.org.mx/contenidos/programas/ccpv/2020/tabulados/cpv2020_b_eum_16_vivienda.xlsx | 939a5143ffa27306074f75aee23472275df5a7240da40f3963bf7ac3dd601923 |
| R165 | F16-10_usv_serieI_s.zip | https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/tematicas/Uso_suelo_hist/1_250_00/serie_I/702825676490_s.zip | 589729355c157849a05ede99333fbf10f834094551dd9639f4324653459323a8 |
| R164 | F16-10_usv_serieII_s.zip | https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/tematicas/Uso_suelo_hist/1_250_00/serie_II/702825228736_s.zip | 16c4f446e613d30dc063f5a26a5ff42b80bd16ed35e973b6654cfe6e9bc525e5 |
| R163 | F16-10_usv_serieIII_s.zip | https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/tematicas/Uso_suelo_hist/1_250_00/serie_III/702825231965_s.zip | 044b89fadf56181bb5c94f5835b26b28520e519d3b99bac8e2ab46d7b567b778 |
| R162 | F16-10_usv_serieIV_s.zip | https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/tematicas/Uso_suelo_hist/1_250_00/serie_IV/702825233471_s.zip | f13c2a6b257f1e49f2cee43245fdae15389c12f8f783faa75eef57362bdcb64e |
| R161 | F16-10_usv_serieV_s.zip | https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/tematicas/uso_suelo/702825571009_s.zip | 86731dc6cfa1ffb5b4a422b857c06233558f296a30431148ab374ccf72f57819 |
| R082 | red_piezometrica.zip | https://repodatos.atdt.gob.mx/api_update/conagua/aguas_subterraneas/red_piezometrica.zip | 6e253e72b81c59b369ea11d1d92269b76ca6dc5efe7311bb8bffa8515cd9bc62 |
| R081 | disponibilidad_agua_subterranea.zip | https://repodatos.atdt.gob.mx/api_update/conagua/aguas_subterraneas/disponibilidad_agua_subterranea.zip | 14afa0c98cd17392f19882e8890c731571932c87b301a70b8dcd2cb0a30b63f9 |
| LIDAR_OT_L1S446 | Norte_NFI_l1s446_GND_v1.laz | https://opentopography.s3.sdsc.edu/pc-bulk/MX13E_Britton/Yuc_Norte/Norte_NFI/Norte_NFI_l1s446_GND_v1.laz | 38bd4866c2544dfe483c0c18951004bc7037c10a8924a86a20d3363b1cbb4f01 |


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

## Revisión editorial posterior a F4.6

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

## F5-A · presentación y contexto

Los tres CSV conservan sus hashes. Disponibilidad administrativa: 2059.634923000
hm³/año; presentación a un decimal: 2,059.6. Fuente R081,
fecha_corte literal: 2022-12-30 (publicación 2023-11-09). No es agua físicamente almacenada
ni extracción medida. Escena 2 destaca 3 de 61 del detalle y mantiene el total
regional 31 de 413; los encuadres y posiciones generalizadas no cambian.

Contexto del relieve: [CONAGUA, estudio técnico del 3105, sección 3.2](https://sidof.segob.gob.mx/notas/docFuente/5312870), planicie norte peninsular.
Es contexto cualitativo, no un nuevo indicador de pendiente de Mérida ni prueba
LiDAR de contaminación. No se adopta una afirmación de infiltración total de lluvia.

## F5-B · distribución publicada

URL del capítulo: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/booklet/. Los tres CSV y fuentes originales
conservan sus SHA-256. QR y PDF no introducen observaciones ni indicadores.
El PDF y QR servidos se cotejan por hash con los artefactos validados localmente.
