# Auditoría LiDAR, fotogrametría y 3D · F1

Fecha: 26/11/2026. Se investigaron las cuatro fuentes solicitadas y tres familias reales de adquisición: NASA AMIGA-Carb 2013, fotogrametría de terreno INEGI y fotogrametría subacuática Hells Bells. OpenTopography reprocesa NASA: no añade una captura independiente. La validación de una muestra no valida la colección completa.

| Recurso | Tipo de dato | Captura / publicación | Licencia | Validación real |
|---|---|---|---|---|
| NASA G-LiHT Norte NFI l1s446 | LiDAR aéreo original | abril–mayo 2013; archivo creado 2016 | Política abierta NASA Earth Science con atribución | LAS.GZ 9,800,016 bytes, todos los puntos abiertos |
| OpenTopography East l1s446 | Misma captura NASA, reclasificada | 2013 / 04/11/2026 | CC BY 4.0 | LAZ 610,449 bytes, todos los puntos abiertos |
| INEGI F16C52A2 MDT 5 m | Raster fotogramétrico; NO LiDAR | insumo creado 28/07/2015, no vuelo confirmado / 31/03/2016 | Libre uso INEGI | ZIP idéntico en origen/espejo; CRC y BIL abiertos |
| Hells Bells, Heidelberg | Malla fotogramétrica; NO LiDAR | captura registrada 2021 / DOI 2022 | CC BY-SA 4.0 | Metadata, PNG y acceso a mallas confirmados; mallas no abiertas |

## NASA y OpenTopography: muestras listas para preparar

[NASA G-LiHT](https://gliht.gsfc.nasa.gov/index.php?section=34) ofrece descargas abiertas y pide reconocer programa y financiación. Se descargó directamente un transecto pequeño. Su PDF de campaña confirma abril–mayo 2013; no se comprobó el día de vuelo exacto.

El GZIP original se descomprimió y abrió como LAS 1.1, punto 1: 726,670 puntos, todos leídos y finitos; clase 1: 324,828; clase 2: 401,842. La cabecera identifica NASA G-LiHT / Riegl VQ-480 e incluye GeoKey VLR; la metadata respalda WGS84/UTM16N y altura EGM96. La creación del archivo en 2016 no es la fecha de captura.

La [ficha OpenTopography East](https://portal.opentopography.org/datasetMetadata?otCollectionID=OT.112026.32616.1), DOI 10.5069/G9TH8JX9, declara reprocesamiento de las capturas NASA. Su LAZ conserva suelo y puntos próximos al suelo; la clase 8 tiene una definición específica de este producto. Acceso HTTPS público sin pago ni cuenta. Citar Britton, NASA, OpenTopography y UC_BearcatAI_2025.

Comprobación local del LAZ: LAS 1.4, punto 6; 399,212 puntos leídos, finitos, con clase 2 = 263,277 y clase 8 = 135,935. Los conteos coinciden con la tabla por transecto. VLR WKT compuesto EPSG:32616 + EPSG:5773, metros. La escala de almacenamiento de 0.001 m no prueba precisión milimétrica. La fecha de creación de cabecera 07/04/2026 tampoco es un vuelo nuevo.

Muestra al sur de Mérida, en Yucatán, con envolvente aproximada de 413 × 401 m. No es cobertura continua de la ciudad ni se comprobó que intersecte un cenote inventariado. Sirve para explorar relieve superficial kárstico; no demuestra cuevas sumergidas ni profundidad del acuífero. Las coordenadas detalladas permanecen en el laboratorio.

No se obtuvo checksum independiente del proveedor para las muestras NASA/OT. Se conservan SHA locales y contraste con conteos/metadata, sin afirmar certificación externa. El manifiesto de checksums mencionado por el README del producto conjunto no se recuperó. Su README incluye East+West: no mezclar esos totales con East.

Preparación posterior: copiar al área de trabajo, mantener CRS y escala, documentar transformación reversible a coordenadas relativas y reducir puntos con criterios registrados. Si se interpola, registrar algoritmo, resolución y vacíos; no rellenar cavernas como observadas. F1 no creó superficie, malla ni visor.

## INEGI: terreno fotogramétrico de Mérida

El [visor oficial](https://www.inegi.org.mx/app/geo2/elevacionesmex/) distingue fuentes LiDAR y fotogrametría. La metadata interna de F16C52A2 declara nube fotogramétrica a partir de imágenes ópticas. Los [términos INEGI](https://www.inegi.org.mx/contenidos/inegi/doc/terminos_info.pdf) permiten reutilización con crédito y conservación de metadatos.

Se abrió BIL float32, una banda, 1243 × 1467 celdas, resolución 5 m; 1,763,310 celdas válidas. CRS ITRF2008/UTM16N, metros. Alturas referidas al nivel medio del mar según metadata, pero no se identificó un datum vertical EPSG inequívoco; no asignar EGM96 por analogía con NASA. Nodata declarado y enmascarado.

Cubre parte de Mérida. Sirve como alternativa de terreno regional, sin garantizar detección de cenotes estrechos ni nivel de calle. No se comprobó exactitud contra control de campo. Está listo para procesamiento técnico, siempre rotulado como fotogrametría.

## Hells Bells: conversión viable, pendiente de malla y escala

Se revisaron [Heidelberg](https://heidicon.ub.uni-heidelberg.de/detail/1264341), su [registro público JSON](https://heidicon.ub.uni-heidelberg.de/api/v1/objects/uuid/4326af99-cb79-4bca-bb10-4572873510d7) y [DataCite](https://api.datacite.org/dois/10.11588/heidicon/1264341). La ficha documenta Structure from Motion con 3,640 fotografías subacuáticas; no proporciona CRS ni unidad geométrica del archivo. Las medidas contextuales de la descripción no sustituyen una calibración del modelo.

Autores: Simon Michael Ritter, Christian Seitz, «Winniwarter Lukas» (grafía registrada), Bernhard Höfle, Jerónimo Avilés Olguín y Wolfgang Stinnesbeck. Captura registrada: 2021; DOI emitido: 2022; hay eventos de catálogo en 2021 y 2022, que se distinguen de la captura. DataCite devuelve creador NN: para el crédito personal se usa el registro Heidelberg, sin inventar un autor desde ese marcador.

El Zapote está en Quintana Roo, dentro de la península. No presentarlo como cenote del estado de Yucatán ni de Mérida. DOI 10.11588/heidicon/1264341; licencia [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/legalcode) comprobada para recursos del modelo y vista.

HEAD devuelve 200 y tamaños de 1,192,805,845 bytes para PLY y 273,824,000 para NXZ, sin pago ni autenticación en estas consultas. No se descargaron sus cuerpos ni se validó geometría con HEAD. Se decodificó la vista PNG de 688 × 529 píxeles; es imagen de referencia, no una muestra de malla. La tabla PANGAEA recuperada es geoquímica y no añade una geometría.

PLY → GLB es una ruta técnicamente viable para evaluar después: obtener malla con autorización adicional, abrir y revisar topología/colores/normales, confirmar escala y orientación, simplificar una copia y exportar. Atribuir autores/DOI/licencia, indicar modificaciones y distribuir la malla adaptada bajo CC BY-SA 4.0. No se ha probado conversión ni AR; la compatibilidad y escala física requieren pruebas reales de dispositivo. No están instalados Blender ni conversores de malla.

## Decisión para F2

Listo para preparación: LAZ OpenTopography l1s446 de 399,212 puntos, con LAS NASA original como referencia de la misma captura. Alternativa lista: MDT fotogramétrico INEGI F16C52A2. Trabajo adicional: elegir una cobertura sobre cenote concreto, verificar exactitud geodésica y obtener/abrir Hells Bells con autorización para su tamaño.

La meta de tres familias con geometría/raster abiertos sigue PENDIENTE: 2/3. Hay al menos tres familias reales identificadas, sin contar NASA y OT por separado. Puuc es un cuarto candidato documental; no se validó una nube abierta de ese levantamiento.

| Muestra | SHA-256 local |
|---|---|
| AMIGACarb_Yuc_Norte_NFI_Apr2013_l1s446.las.gz | 26e6646b3fd14eab3c9794193532e79ed3eb5828d5f407a12e458f35687efb72 |
| Norte_NFI_l1s446_GND_v1.laz | 38bd4866c2544dfe483c0c18951004bc7037c10a8924a86a20d3363b1cbb4f01 |

Las URLs, fechas y demás hashes completos están en archivos_recuperados_f1.csv; la evidencia de apertura, en laboratorio_local/logs/validacion_archivos_f1.json. No se copiaron raw ni mallas al repositorio publicable.
