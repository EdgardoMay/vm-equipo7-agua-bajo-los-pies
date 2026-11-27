# CAPÍTULO 08 · ACTO 4

## El agua bajo los pies: 78.8 % de las viviendas de Yucatán usan fosa o tanque séptico

Equipo 7 · Gustavo y Edgardo · Proyecto «El agua en la península».
Pregunta común: **¿Para quién está creciendo Mérida?**

## Pregunta del capítulo

¿Qué infraestructura sanitaria y qué información del acuífero acompañan el crecimiento de Mérida?

## Entrada narrativa

¿Para quién está creciendo Mérida? Su relieve relativamente plano y su subsuelo kárstico hacen relevante mirar el drenaje y la información del acuífero. Una fosa cuenta como drenaje censal, pero no equivale a red pública; un pozo identificado no siempre tiene lectura. Aquí no se cuantifica la infiltración de lluvia ni se deduce contaminación a partir del LiDAR.

## Tres cifras reproducidas desde los CSV

| Cifra | Significado y alcance | Fuente |
|---|---|---|
| 78.8 % | Viviendas de Yucatán con fosa o tanque séptico, 2020 | INEGI, R076, escena-1.csv |
| 16.2 % | Viviendas de México con fosa o tanque séptico, 2020 | INEGI, R076, escena-1.csv |
| 7.5 % | 31 de 413 pozos identificados en la red del acuífero 3105 con lectura en 2025 | CONAGUA, R082, escenas 2 y 3 |

## Tres escenas

1. **Destino del drenaje.** México y Yucatán, Censo 2020. Red pública, fosa/tanque,
   sin drenaje y otros destinos, sobre total de viviendas. Un decimal visible,
   sin modificar conteos ni precisión del CSV original.
2. **Tres de 61 en el detalle cartográfico.** Mapa regional de 413 registros de la red del 3105,
   31 con lectura y 382 sin lectura en 2025.
   Morado con lectura, gris sin lectura; localización generalizada a 0.01 grados.
   Contexto peninsular y detalle de 61 registros en el encuadre cartográfico
   de la carta F16-10, no total de pozos de Mérida. Clases ZU/AH de 2010–2011 como
   referencia histórica fija de cobertura, sin medir crecimiento. El plan B F16-10
   queda archivado, no es una cuarta escena.
3. **2,059.6 hm³/año de disponibilidad administrativa.** Conteos anuales y balance administrativo del
   3105, corte 30/12/2022, publicado 09/11/2023. La etiqueta del último año se
   separa de la línea. No se presenta profundidad absoluta ni presión RHA.

## Interpretación y límites

Una fosa no equivale a red pública ni acredita tratamiento. México incluye a
Yucatán. No hay evidencia de conexión entre una vivienda y un pozo concreto.
Los 413 registros pertenecen al acuífero regional: no son 413 pozos de Mérida
ni inventario de todas las extracciones. Ausencia de lectura no significa pozo
seco. Las muestras anuales cambian y no prueban tendencias de profundidad.
El mapa usa coordenadas generalizadas, admite superposición y no permite ubicar
predios. Su detalle contiene un subconjunto, no registros adicionales. El contexto
urbano 2010–2011 no es un límite municipal ni una mancha urbana actual.
No se calcula crecimiento histórico, contaminación, riesgo individual ni causalidad.
El volumen de extracción de aguas subterráneas (VEAS) es un término del balance administrativo, no un aforo directo. Las fechas no coinciden.
LiDAR: apoyo superficial real de 39,922 puntos, no prueba cavernas o calidad del agua.
Hells Bells queda como apoyo web documental secundario, sin AR ni malla nueva.

## Puente al Acto 5 · Salud

Si el agua bajo los pies forma parte de nuestra salud, ¿qué tan lejos queda quien puede cuidarnos?

## Revisión editorial y fuentes

Se recibió nueva retroalimentación del Data Visualization Team sobre la revisión
reciente. Se aplican títulos diferentes para detalle (3 de 61) y conjunto regional
(31 de 413), sin cambiar los CSV ni sus ámbitos. Integración pendiente de revisión editorial final; no se declara aprobación
final o publicación concluida. Ver docs/retroalimentacion_f5a.md.

LiDAR es el apoyo principal enlazable por QR futuro; Hells Bells permanece como
enlace secundario en el visor. Pendiente coordinar con Data Visualization la
secuencia del booklet integrado para evitar dos visualizaciones 3D consecutivas.
No se ha enviado mensaje ni se conoce el orden final de los demás capítulos.

El dato de disponibilidad administrativa se verifica en escena-3.csv, R081,
corte 30/12/2022 y publicación 09/11/2023. No es extracción efectiva, recarga,
profundidad o suministro disponible en cada localidad.
Fuentes y cálculos: datos/FUENTES.md. La preparación de F5-A se reproduce con
src/preparar_f5a.py después de la generación editorial. QR pendiente de URL
pública estable en F5-B; no se codifica una dirección hipotética.

## F5-B · publicación y acceso

Booklet público: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/booklet/
Visor LiDAR público: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/visor_lidar/
PDF carta con QR: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/booklet/capitulo-08.pdf
El QR principal dirige al LiDAR. Heidelberg queda como enlace secundario dentro
del visor, no como escena principal o QR alternativo. Conservados créditos
NASA G-LiHT / OpenTopography y CC BY 4.0. Decodificación automática validada;
prueba física de escaneo pendiente de confirmación del usuario.
No se modifican los CSV, hallazgos, clases, encuadres ni ETL.
