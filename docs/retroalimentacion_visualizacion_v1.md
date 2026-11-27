# Retroalimentación histórica de V1 · Data Visualization Team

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
