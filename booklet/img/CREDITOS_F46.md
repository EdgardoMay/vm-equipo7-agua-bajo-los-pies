# Capturas complementarias F4.6

Estas imágenes son opcionales. No sustituyen las tres escenas D3 ni se insertaron
en el capítulo congelado. Para usarlas, conservar siempre los pies de figura.

## lidar-contexto-f46.png

Captura auténtica del visor WebGL y del panel cartográfico local. Nube real:
399,212 observaciones originales, 39,922 seleccionadas determinísticamente cada
décimo punto. Captura NASA G-LiHT abril–mayo de 2013; reprocesamiento Britton 2026.
Exageración vertical de la captura: 1×. Se conservan sin cambios puntos.bin y
metadatos.json. Crédito de datos: Britton / NASA Goddard G-LiHT / OpenTopography,
UC_BearcatAI_2025. LiDAR y adaptación de puntos: CC BY 4.0.

Mapa: contorno INEGI 2020 distribuido por HDX/geoBoundaries, MEX-ADM1-31927357,
CC BY 3.0 IGO. Solo se seleccionó Yucatán de la distribución generalizada.
El círculo es un localizador ampliado; el detalle es la envolvente UTM real,
no una huella de cueva ni límite urbano. CRS del LiDAR EPSG:32616 + EPSG:5773;
envolvente transformada a OGC:CRS84 para el mapa. Las coordenadas corresponden a
una tesela pública, no a pozos ni observaciones personales.

Pie sugerido: «Superficie LiDAR real al sur de Mérida y su localización en
Yucatán. No muestra cuevas ni calidad del agua. NASA G-LiHT/Britton/OpenTopography,
CC BY 4.0; contorno INEGI/geoBoundaries 2020, CC BY 3.0 IGO. Captura: Equipo 7».
Conservar ambas atribuciones/licencias al reutilizar la imagen compuesta.

## cenote-vulnerabilidad-f46.png

Captura auténtica de una página documental: contiene la vista PNG original del
modelo Hells Bells de Heidelberg y un esquema conceptual del equipo. No es un
visor local de malla ni una reconstrucción de la geometría realizada por el equipo.
El modelo es del cenote El Zapote, **Quintana Roo**, no Mérida ni estado de Yucatán.

Fuente: Universidad de Heidelberg, DOI https://doi.org/10.11588/heidicon/1264341.
Autores según registro: Simon Michael Ritter, Christian Seitz, Winniwarter Lukas
(grafía registrada), Bernhard Höfle, Jerónimo Avilés Olguín y Wolfgang Stinnesbeck.
Licencia de la vista y de la adaptación documental al redistribuir: **CC BY-SA 4.0**,
https://creativecommons.org/licenses/by-sa/4.0/. No implica licencia global del repo.
Cambios: composición de página y anotación conceptual; PNG fuente sin modificar.
No se descargó, convirtió ni validó una malla GLB/NXZ/PLY.

Pie sugerido: «Hells Bells, El Zapote, Quintana Roo: vista del modelo de la
Universidad de Heidelberg, Ritter y colaboradores, DOI 10.11588/heidicon/1264341,
CC BY-SA 4.0. Esquema conceptual; no representa una medición directa de
contaminación en este cenote. Composición documental: Equipo 7».

Referencia conceptual regional: CONAGUA/DOF,
https://sidof.segob.gob.mx/notas/docFuente/5312870. No prueba contaminación en
El Zapote, conexión con una fosa particular ni dirección o velocidad de flujo.

## Reproducción y QR

Generación de recursos: src/preparar_contexto_f46.py, con fuentes originales
preservadas en laboratorio. Captura: src/probar_visor_f46.py, Chromium local,
sin solicitudes externas y sin generación artificial de geometrías o imágenes.
Hashes y pruebas: docs/evidencias_f46/navegador.json y manifest_visor_f46.csv.
No se crea QR mientras no exista una URL pública HTTPS funcional y autorizada.
