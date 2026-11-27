# Auditoría F1 · Equipo 7 · El agua bajo los pies

Fecha: 26/11/2026, America/Mexico_City. Alcance autorizado: diagnóstico, recuperación selectiva, auditoría y propuesta de procesamiento. No se ejecutaron ETL de producción, visualizaciones, AR, creación de repositorio ni publicación.

## Especificación vigente y continuidad con F0

Se releyeron completos AGENTS.md, PLAN_TRABAJO.md, PROMPT_INICIAL_CODEX.md y CHECKLIST_ENTREGA_V3.md. Se leyó el PDF completo de 13 páginas Plan_Booklet_Visual_Modeling V4.pdf. El usuario confirmó que V4 es vigente; V3 no está disponible, por lo que no se puede presentar un diff literal de ambos PDF.

V4 (pp. 3, 6, 7, 11 y 13) mantiene entrega final el 27/11/2026, carpeta booklet/ en main, un CSV final por escena, todas las escenas en D3 7.9.0, datos reales y créditos. Se conserva 23:59 como límite operativo. El 04/12 es entrega integral, no prórroga. V4 distingue proyecto «El agua en la península» y capítulo «El agua bajo los pies»: los títulos son compatibles.

Los Markdown siguen nombrando V3 y el plan usa fuente_referencia/. No se alteraron: operativamente rigen V4 y los nombres reales fuentes_referencia/, laboratorio_local/ y repo_publicable/.

Se conservan los resultados F0: Ubuntu 24.04.2 sobre WSL2, Python 3.12.3, Git 2.43.0 y 213 GiB libres medidos entonces; esta cifra de espacio es histórica, no una nueva medición. No se modificó .git, protegido y sin repositorio válido en F0. fuentes_referencia/ permanece sin clon.

El origen se fijó al commit bcf3552537f0c401e4b0d714c746d076e3c09d7d de main. El conector volvió a confirmar ese commit. Los permisos de lectura sin publicación observados en F0 no equivalen a autorización de escritura del propietario. El repositorio limpio es destino de desarrollo previsto; todavía falta aceptación escrita de TI/Visualización para sustituir el oficial o autorización para publicar en su main.

## Diagnóstico de conectividad

Dentro del sandbox, DNS falla para GitHub, INEGI y NASA; TCP directo a 1.1.1.1:443 devuelve EPERM. ip route tampoco puede abrir netlink. Fuera del sandbox, en la misma sesión, funcionan DNS, TCP directo y HTTPS GitHub (200). La restricción de red de Codex explica la diferencia; no hay evidencia de avería global del DNS de WSL. No se modificaron resolv.conf, firewall, proxy, interfaces ni archivos del sistema.

Se usó el conector para comprobar main y HTTPS selectivo con ejecución externa permitida para archivos. CONAGUA/ATDT y SINA devolvieron HTTP 403; sus copias proceden del commit fijado, sin afirmar contraste actual con origen.

Evidencias: laboratorio_local/logs/diagnostico_red_sandbox.json y diagnostico_red_exterior.json.

## Recuperación, catálogo e integridad

Se recuperaron 50 archivos raw, 68,580,442 bytes, incluidas las copias de contraste. Dieciocho archivos únicos del manifiesto coinciden en SHA-256; otros ocho contrastes directos con INEGI también coinciden: dos Excel, cinco series y un MDT. No son 26 fuentes independientes.

archivos_recuperados_f1.csv contiene cada ruta, URL, tamaño, fecha UTC y hash completo. catalogo_fuentes.csv separa hashes declarados y medidos. Los hashes locales de NASA/OpenTopography no se presentan como checksums oficiales certificados.

Se conservaron los bytes originales en laboratorio_local/raw/. ZIP/GZIP permanecen intactos. La extracción BIL de inspección está en staging con hashes por miembro; no es un producto final. No se ejecutó el descargador grande original ni se recuperaron simulaciones.

El árbol remoto no truncado tiene 169 blobs. El manifiesto tiene 170 registros: 15 no están en GitHub y 14 blobs remotos no figuran en el manifiesto, incluidos noticias JAPAY/Diario de Yucatán, presión derivada e índice de teselas. El catálogo contiene 175 registros: los 170 originales más dos muestras LiDAR y tres recursos adicionales identificados. Una fila no es una captura independiente.

## Escena 1 · drenaje: lista para procesamiento

Origen: INEGI, cpv2020_b_eum_16_vivienda.xlsx, hoja 14; elaboración 25/01/2021, referencia censal 2020. Las copias de INEGI y GitHub son idénticas. Hoja de 570 filas y 19 columnas; seleccionar Estados Unidos Mexicanos y 31 Yucatán, con los dos campos de clasificación del sanitario en Total. No sumar subtotales ni usar ocupantes como viviendas.

Columnas: D total; E con drenaje; F red pública; G fosa/tanque séptico; H barranca/grieta; I río/lago/mar; J sin drenaje; K no especificado. En las dos filas no faltan conteos. Se comprobó F+G+H+I=E y E+J+K=D. Fórmula: porcentaje = 100 × viviendas_destino / viviendas_total. Conservar seis categorías terminales para cubrir el total.

| Territorio | Total viviendas | Red pública | Fosa/tanque séptico | Sin drenaje |
|---|---:|---:|---:|---:|
| México | 35,156,897 | 27,445,659 | 5,678,333 | 1,498,766 |
| Yucatán | 656,907 | 85,720 | 517,693 | 50,040 |

Estos conteos fueron reproducidos desde el Excel, no copiados del README. Yucatán: 85,720/656,907 × 100 = 13.049031… %; México: 78.066215… %. Evitar doble redondeo: 13.05 % a dos decimales, pero 13.0 % redondeando directamente a uno. No tomar 13.1 % del README como cifra exacta.

El CSV derivado coincide en los conteos seleccionados y sirve como contraste. El Excel estatal tiene otra estructura: su hoja 14 trata bienes/TIC; hojas 09/10 incluyen disponibilidad de drenaje, sin este mismo desglose de destino. México incluye Yucatán; es contexto nacional, no comparación entre grupos independientes. Fosa séptica cuenta como drenaje censal, pero no prueba conexión a red ni tratamiento efectivo.

## Escena 2 · series urbanas: datos presentes, bloqueos metodológicos

Se descargaron los cinco ZIP y sus copias oficiales INEGI. Pasan CRC, incluidos archivos anidados; se abrieron DBF y recorrieron geometrías SHP.

| Serie | Capa temática | Filas | Clasificación | CRS observado |
|---|---|---:|---|---|
| I | f1610u1v.shp | 837 | CLAVEFOT=ZU | Sin .prj |
| II | agricultura_y_vegetacion.shp | 792 | clavefot=ZU | .prj ITRF2008/UTM16N; metadata heredada NAD27 |
| III | us250s3v.shp | 670 | CLAVE/CLAVEFOT: ZU, AH | Sin .prj |
| IV | us250s4v.shp | 704 | CLAVEFOT/CVE_V: ZU, AH | Sin .prj |
| V | f1610_usv250s5v.shp | 938 | CVE_V; homologación por comprobar | .prj ITRF1992/UTM16N; metadata genérica Lambert |

No sumar las capas A/C/D/etc. a V ni contarlas como capturas nuevas. Serie I tiene una entidad ZU y II tiene 115: el número de polígonos no mide crecimiento. AH/ZU requieren equivalencia documentada por serie. V no tiene CLAVEFOT en la capa V. Campos AREA heredados incluyen ceros; no son superficie validada.

Escala 1:250,000. El README menciona periodos generales I 1968–1986, II años 90, III 2002–2005, IV 2007–2010 y V 2011, todavía por confirmar para cada carta. Metadata III respalda imágenes 2002/campo 2002–2004 y V imágenes 2011/campo 2012. No reemplazar esos periodos por fechas de publicación ni inventar un año puntual.

Antes del CSV final falta resolver CRS de I/III/IV y contradicciones, confirmar fechas por carta y obtener una máscara territorial oficial constante. Sumar todo F16-10 no representa solo Mérida. Una máscara municipal mide «superficie urbana cartografiada dentro del municipio»; una componente conectada es otra definición. No inferir detalle por colonia/AGEB desde esta escala.

Fórmulas futuras: area_km2 = área geométrica válida / 1,000,000; cambio_pct = 100 × (area_t / area_base − 1), solo con base válida positiva. No se calcularon superficies definitivas en F1.

## Escena 3 · profundidad y presión: recalculables con condiciones

Red original red_piezometrica.zip: 19,600 pozos, campos PNE_1996…PNE_2025, .prj EPSG:4326. CRC y lectura correctos. El acceso primario devuelve 403; la copia GitHub coincide con su manifiesto.

El derivado piezometria_acuifero_3105_peninsula_1996_2025.csv tiene 505 filas: 413 de 3105, 11 de 0405, 43 de 2301 y 38 de 2305. Es selección de tres estados, no del 3105 exclusivamente. Está BLOQUEADO para reutilización analítica sin regenerar el filtro desde el SHP.

Se identificaron 166 pozos de Yucatán; en 2025 solo siete tienen PNE. Su mediana reproducida es 4.17, con metros como unidad reportada por el repositorio. Falta un diccionario primario suficiente que confirme referencia vertical de PNE, temporada y agregación intraanual. No interpretar PNE como cota sobre el mar, volumen almacenado o profundidad de cenote.

Cobertura anual desigual: 94 lecturas en 2010 frente a siete en 2025. Comparar medianas de pozos distintos no demuestra descenso ni estabilidad. Para cambios usar pozos pareados y reportar n; no imputar ausencias ni convertir cero en faltante.

Presión: JSON SINA_gradoPresion_RHA_2023_raw.json, 13 RHA, 2023. Campos id, anio, clvrha, rha, voltotal, aguarenov, grado y tipopresion. Se recalculó 100 × voltotal/aguarenov y coincide a dos decimales con grado en las 13 filas; sin campos nulos. XII Península de Yucatán: 28.75 %. Corresponde a la región hidrológico-administrativa, no exclusivamente al acuífero 3105 ni a Mérida. La unidad del cociente es porcentaje; las unidades/definiciones de volúmenes no vienen en el JSON y requieren ficha SINA. No llamar extracción medida a volumen concesionado.

Un CSV largo puede reunir ambos indicadores, con filas/paneles, unidades, años y coberturas diferenciados. No sumar metros y porcentaje ni usar el porcentaje RHA como presión exclusiva del acuífero.

Disponibilidad auxiliar: 653 registros; para 3105 se conservan RECARGA_TO, DESCARGA_N, VEAS y DMA_POSITI. Usar recarga − descarga natural comprometida − VEAS; VCAS no sustituye VEAS. Hay conflicto .prj WGS84 / .qmd NAD27, pendiente para mapas. Licencia específica CONAGUA y diccionarios siguen pendientes antes de declarar publicación definitiva.

## Matriz, ambiente y trazabilidad

La meta de tres fuentes por categoría procede de instrucción verbal reportada; no es cita literal de V4. La matriz usa familias, no archivos. SINA JSON es API: no cuenta como scraping solo por su carpeta. El territorio cubierto no cambia el nivel institucional del productor. VALIDADA significa únicamente el alcance técnico explícito en cada fila; no equivale a PUBLICABLE.

| Categoría | Familias identificadas | Con archivo abierto | Independencia justificada | Meta | Resultado |
|---|---:|---:|---:|---:|---|
| Federal | 15 | 6 | 4 | 3 | Meta técnica cubierta; límites por recurso |
| Estatal | 4 | 0 | 0 | 3 | PENDIENTE |
| Local | 2 | 0 | 0 | 3 | PENDIENTE |
| Scraping | 2 | 0 | 0 | 3 | PENDIENTE |
| Propia | 0 | 0 | 0 | 3 | PENDIENTE; simulados excluidos |
| LiDAR/3D/AR | 4, incluido artículo Puuc | 2 | 2 | 3 | PENDIENTE; NASA y OT cuentan juntos |

Para la cuota estricta federal se cuentan Censo, cartografía USV (todas las series como una familia), red piezométrica y captura fotogramétrica MDT. Disponibilidad y SINA abren correctamente, pero pueden compartir insumos REPDA: no se añaden como independientes sin justificar ese linaje.

Para los archivos recuperados, se instalaron lectores solo en laboratorio_local/herramientas_python/: pypdf, openpyxl, pyshp, laspy, lazrs y rasterio, más dependencias transitivas fijadas en scripts/requirements-f1.txt. Sin cambios globales ni Blender/PDAL.

linaje_datos.csv registra recuperaciones, inspección y extracción, hashes, ambiente y pruebas. En recuperaciones iniciales no se estampó la versión del helper: se indica NO_REGISTRADA_EN_RECUPERACION_INICIAL, sin atribuir retroactivamente la versión actual. Auditorías y recuperaciones posteriores sí registran SHA del script. Falta respaldo externo: no se afirma redundancia ni migración.

No se generaron CSV finales ni se declara ningún dataset PUBLICABLE. Ver propuesta_f2.md y auditoria_lidar_3d.md. F1 termina sin avanzar de fase.
