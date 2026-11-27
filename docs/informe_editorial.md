# Revisión editorial y metodológica posterior a F4.6

Fecha UTC: 2026-11-26T22:37:49.794175+00:00. No se reiniciaron las fases previas ni se inicializó Git o publicó.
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
Chromium 159.0.8154.6: tres HTML D3, CSV por ruta relativa, un decimal,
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
