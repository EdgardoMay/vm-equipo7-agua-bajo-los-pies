# Propuesta F2 · procesamiento mínimo pendiente de autorización

Esta propuesta sigue el nombre F2 usado por el usuario para la siguiente fase. El plan inicial llama F2 al entorno y F3 al ETL: registrar el alcance aprobado antes de ejecutar. No hay ETL de producción ni CSV finales todavía. No se infiere permiso para git init, crear remotos, publicar ni descargar mallas grandes.

## Orden para la entrega del 27/11/2026

1. Confirmar canal de entrega: main oficial autorizado o aceptación escrita de URL alternativa por TI/Visualización. El desarrollo local puede avanzar, pero no declarar entrega pública completada.
2. Congelar entradas por hash y procesar escena 1 desde el Excel nacional.
3. Resolver bloqueos de CRS, fechas y máscara territorial de escena 2 antes de calcular superficies.
4. Regenerar escena 3 desde la red original; completar diccionario, unidades y licencia.
5. Preparar copia de la muestra LiDAR validada sin bloquear los CSV. D3/AR quedan fuera de esta propuesta de procesamiento.

## Contratos de salida propuestos

| Salida | Columnas mínimas en español | Controles |
|---|---|---|
| booklet/datos/escena-1.csv | territorio, anio, destino_drenaje, viviendas, viviendas_total, porcentaje, fuente_id, fecha_corte | Dos territorios × seis destinos; conteos enteros no negativos; sumas exactas; porcentajes sin doble redondeo |
| booklet/datos/escena-2.csv | serie, periodo_referencia, fecha_publicacion, ambito, definicion_urbana, area_urbana_km2, cambio_base_pct, fuente_id, fecha_corte | Una fila por serie; máscara fija; clases homologadas; geometrías válidas y CRS justificado; no forzar crecimiento monótono |
| booklet/datos/escena-3.csv | indicador, territorio, nivel_geografico, codigo_territorial, anio, unidad, valor, n_observaciones, metodo, fuente_id, fecha_corte | Formato largo; profundidad y presión con unidades/coberturas distintas; no inventar n para presión |
| booklet/datos/FUENTES.md | Por CSV: fuente_id, productor, URL, periodo/corte, licencia, archivos/hashes, script/versión, parámetros, fórmulas y límites | Explicar espejos GitHub, 403 y diferencias de escala territorial y temporal |

UTF-8, encabezados minúsculos con guion bajo y punto decimal. Conservar códigos como texto con ceros iniciales. Definir faltantes en diccionario; no reemplazarlos por cero. No incluir nombres de pozos ni coordenadas sensibles en productos agregados. Descarga no sustituye fecha de corte.

## Procedimientos y pruebas

Escena 1: comprobar cabeceras y hoja, seleccionar las dos condiciones Total, extraer seis destinos y calcular 100 × viviendas/viviendas_total. Verificar sumas e identidad con el original. Recalcular las cifras de ficha desde el CSV futuro.

Escena 2: abrir archivos anidados sin duplicar capas; documentar codificación DBF. Obtener respaldo específico de CRS para I/III/IV, resolver contradicciones y fechas; no inventar datum. Homologar ZU/AH mediante diccionarios; fijar máscara oficial constante. Una máscara municipal exige titular «superficie urbana cartografiada dentro del municipio»; no equivale automáticamente a ciudad continua. Reproyectar, validar, disolver e intersectar antes de calcular área/1,000,000 y variación porcentual con base positiva. No usar AREA heredada ni interpretar el conteo de polígonos como crecimiento.

Escena 3: filtrar CVE_ACUI normalizado como texto por 3105; si se limita a Yucatán aplicar además CVE_EDO=31 y declararlo. Pasar PNE_YYYY a largo; conservar ausencias/n anual; confirmar unidad y referencia vertical. Para cambios usar pozos pareados y reportar n. No usar como entrada el CSV mal filtrado. Presión: 100 × voltotal/aguarenov, denominador positivo y concordancia con grado. RHA XII no es el acuífero 3105: explicitar diferencia y no atribuir el porcentaje a descenso subterráneo.

LiDAR: preparar copia del LAZ real con transformación reversible al sistema local de visualización; preservar CRS compuesto, clases y escala. Registrar reducción de puntos y cualquier interpolación. No generar alturas ni cuevas inventadas. Hells Bells requiere autorización de descarga grande, apertura, escala y créditos/licencia de la adaptación.

En una fase posterior de entrega: parsear tres CSV, verificar unidades/fórmulas, recalcular tres cifras de ficha, comprobar D3 por HTTP y rutas relativas, privacidad/peso/licencias y enlace público booklet/ en main. No se ejecutaron esas pruebas en F1 porque no existen los productos.
