# Informe F4.6 · Mejora narrativa del visor LiDAR/3D

Fecha UTC: 2026-11-26T21:29:31.534440+00:00. Fase adicional autorizada antes de Git. No se inicializó Git,
publicó, descargó una malla grande ni modificó originales. Todo el booklet
preexistente conserva su SHA-256; solo se agregaron imágenes y créditos opcionales.

## Mejoras realizadas

- LiDAR real conservado: 39,922 puntos de 399,212, mismo puntos.bin y metadatos.
  Panel geográfico sin tiles ni solicitudes externas. Contorno real de Yucatán
  (INEGI/geoBoundaries 2020), localizador del recorte al sur de Mérida y detalle
  de la envolvente de 412.85 × 401.06 m calculada desde el LAZ original.
- Norte geográfico en el mapa y norte de cuadrícula proyectado según la cámara
  en el visor. El rectángulo es bounding box, no huella exacta, parcela o cenote.
- Segundo módulo cenote.html: vista PNG auténtica de Hells Bells, El Zapote,
  Quintana Roo, Universidad de Heidelberg, autores y CC BY-SA 4.0 visibles.
  **No se integró una malla 3D interactiva**. NXZ 273,824,000 bytes y PLY
  1,192,805,845 bytes quedan sin descargar; no se inventó un modelo sustituto.
- Esquema conceptual separado: fosa/tanque, infiltración potencial, roca kárstica,
  acuífero/cenote. Leyenda explícita: «Esquema conceptual; no representa una
  medición directa de contaminación en este cenote». No diagnostica calidad
  del agua ni traza una conexión comprobada entre Mérida y El Zapote.

## Fuentes y límites

El contorno es una distribución generalizada de INEGI a través de HDX/geoBoundaries,
CC BY 3.0 IGO, año representado 2020, snapshot fijado en FUENTES_CONTEXTO.json.
La API devolvió 403 por terminal; se consultaron metadatos con herramienta web
y se recuperó su distribución enlazada de 4,002,824 bytes. Solo el contorno de
Yucatán (28,842 bytes) se publica; el archivo nacional queda en laboratorio/raw.
No se generaron coordenadas urbanas: «zona sur de Mérida» etiqueta la tesela
documentada, no un punto o polígono municipal inventado. El mapa no sirve para
mediciones catastrales, comparación de superficies ni litigios de límites.

La captura Heidelberg es el mismo PNG validado en F1, con hash coincidente R022.
La malla, escala física y conversión GLB/AR siguen sin validar. No se cuenta el
PNG como una nube LiDAR nueva ni se declara cubierta la tercera captura independiente.
NASA y OpenTopography siguen siendo una misma captura. El concepto se respalda
en el estudio técnico CONAGUA/DOF 5312870, de alcance regional; no en observaciones
de contaminación obtenidas por el equipo ni en un diagnóstico puntual de El Zapote.

## Archivos y uso

Visor: visor_lidar/index.html; segundo módulo: visor_lidar/cenote.html.
Recursos locales: recursos/yucatan.geojson, mapa-yucatan.svg, envolvente-lidar.geojson,
detalle-recorte.svg, hells-bells-vista.png, Outfit y licencia, FUENTES_CONTEXTO.json.
Scripts reproducibles: src/preparar_contexto_f46.py, probar_visor_f46.py y cerrar_f46.py.
Pruebas nuevas: tests/test_visor_f46.py; contrato de fases en src/estado_f46.py.

Capturas listas para uso opcional en booklet/img/:

- lidar-contexto-f46.png: visor real a 1× y mapa local.
- cenote-vulnerabilidad-f46.png: vista auténtica del modelo y explicación conceptual.
- CREDITOS_F46.md: autores, licencias, cambios y pies sugeridos obligatorios.

No se insertaron estas imágenes en el capítulo ni se alteró su narrativa. No hay
QR a localhost; faltan URL pública funcional y autorización para publicar.
Servidor desde el workspace:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory repo_publicable
```

Abrir /visor_lidar/ o /visor_lidar/cenote.html. Detener con Ctrl+C.

## Validación ejecutada

26 pruebas automáticas aprobadas: las 21 anteriores y 5 del nuevo módulo.
Se verifican nuevamente los originales y correspondencia exacta de cada punto
reducido, la imagen Heidelberg, las fuentes, los límites conceptuales y la
conservación de CSV/D3. 22 archivos previos del booklet conservan
sus hashes, incluidos los tres CSV, todas las escenas, ficha, fuentes y assets.
Manifiesto F3 preservado; manifest_visor_f46.csv contiene los nuevos recursos.
Solo cuatro archivos F3 del visor pueden cambiar por esta autorización:
visor_lidar/README.md, visor_lidar/index.html, visor_lidar/visor.css, visor_lidar/visor.js. No se reescribió la evidencia F3.

Chromium 159.0.8154.6: WebGL sin error, hash de nube correcto, 81,951
píxeles de puntos detectados; giro/brújula, clases y restablecer probados.
Mapa e imagen cargados, móvil 390 px sin desborde de página; el esquema conserva
desplazamiento horizontal propio para legibilidad. Tres HTML D3 siguen HTTP 200
y coinciden con sus CSV. Cero errores JavaScript, respuestas HTTP fallidas o
solicitudes externas. Capturas auténticas revisadas visualmente.

Evidencias: docs/evidencias_f46/navegador.json, pruebas.txt, capturas móviles,
estado_anterior.json. Catálogo y siete aristas F46 del linaje actualizados;
inventario_publicacion.csv y sello SHA-256 actualizados para el paquete vigente.
El informe F4 queda histórico. No se añadieron dependencias Python ni servicios.

## Pendientes

Malla Hells Bells y AR siguen pendientes; esta fase entrega una alternativa
documental declarada. No hay mediciones propias de calidad del agua ni rutas
hidrogeológicas observadas. Escena 2 sigue pendiente de aceptación editorial.
Destino/permiso de publicación, URL sustituta aceptada si aplica y respaldo
externo del laboratorio siguen pendientes. F4.6 termina con validación local.
