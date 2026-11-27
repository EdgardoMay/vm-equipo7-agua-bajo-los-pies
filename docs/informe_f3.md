# Informe final F3 · El agua bajo los pies

Fecha UTC de cierre: 2026-11-26T20:43:23.237495+00:00. Entrega del equipo: 27/11/2026, 23:59, America/Mexico_City.
F3 termina en validación local. No se publicó, creó remoto ni cambió historia Git.
V4 es vigente por confirmación escrita previa del usuario; V3 no está en el workspace.
Se conservaron informes F1/F2 e instantánea F2. No se modificaron archivos raw.

## Estado de escenas y cifras comprobadas

| Escena | Registros | Estado y hallazgo |
|---|---:|---|
| Drenaje | 12 | LISTA: 78.81% de viviendas de Yucatán con fosa/tanque, 2020 |
| Territorio | 17 | Alternativa terminada, CONDICIONADA editorialmente: 1.11% de la carta F16-10 en ZU, 2010–2011 |
| Acuífero | 65 | LISTA: 7.51% de la red con lectura en 2025, 31 de 413 |

Las cifras proceden del CSV, no de constantes estadísticas en JavaScript.
Cada HTML carga su CSV por ruta relativa. D3 7.9.0 y Outfit se sirven localmente
con licencias incluidas. SVG viewBox, etiquetas visibles sin hover, paleta requerida.

## Resolución metodológica

El crecimiento urbano histórico I–V sigue BLOQUEADO: CRS específicos ausentes
en I/III/IV, clasificación y límite urbano no armonizados. Se examinó la auditoría
de cinco series, no se asignaron proyecciones por conjetura. La alternativa usa
la carta completa V en proyección equivalente, conserva ZU/AH y no extrapola.
El nombre «Mérida» corresponde a la carta F16-10, no al municipio o ciudad.
Se debe comunicar el cambio al Data Visualization Team antes de integración;
no se ha enviado mensaje ni se afirma aceptación académica del cambio.

La escena 3 usa solo 3105: 413 pozos identificados; muestra 2025 de 31, no 413
mediciones. Se separan conteos de red y balance hm³/año con corte 2022.
No hay profundidad absoluta ni indicador de presión exclusiva del 3105.
Se excluyeron 13 filas RHA del derivado F2: licencia específica SINA no confirmada.
El derivado anterior queda intacto en laboratorio, no en los CSV del booklet.

Licencias R081/R082: metadatos oficiales CONAGUA en datos.gob.mx declaran CC BY 4.0
y contienen URL exacta de ambos ZIP. JSON y hash en catálogo/FUENTES.md.
No se confunde validar una página con validar el archivo: los ZIP F1 y cálculos
fueron comprobados por las pruebas desde fuentes originales. INEGI: libre uso y
atribución. D3: ISC; Outfit: OFL; LiDAR/adaptación: CC BY 4.0 con créditos.

## Pruebas ejecutadas

13 pruebas unittest aprobadas (8 de F2 sobre su instantánea y 5 sobre entrega F3).
Cobertura: integridad raw/productos, denominadores, clases/superficies, filtro de
pozos, balance, cada punto LiDAR, selección final, esquema, duplicados, fuentes,
privacidad de campos, licencias y correspondencia ficha/CSV.
Evidencia: laboratorio_local/logs/f3/pruebas_automaticas.txt.

Chromium 159.0.8154.6: tres HTML individuales y capítulo completo HTTP 200;
sin errores JavaScript, respuestas fallidas ni solicitudes externas. Se bloquearon
recursos externos para verificar autonomía. Cifras/filas del DOM coinciden con CSV.
No hay etiquetas SVG fuera del viewBox ni solapamientos entre textos.
Escritorio 1280 px y móvil 390 px sin desborde de página; las gráficas conservan
desplazamiento horizontal propio en móvil. Revisión visual de capturas realizada.
PDF: tres escenas de una página y capítulo de cuatro páginas, con cifras extraídas
desde PDF. Evidencias PNG/PDF y JSON en laboratorio_local/logs/f3/.
La comprobación de paquete coteja todos los archivos del manifiesto, diez aristas
F3 y enlaces HTML locales; resultado en logs/f3/prueba_paquete.txt. Ejecutarla
después de cerrar_f3.py; falla si cambian archivos congelados o hashes del linaje.
La prueba no sustituye una impresión física ni prueba AR en dispositivo real.

Comandos de reproducción completos en booklet/datos/FUENTES.md.
También se ejecutó git status --short en la raíz: «fatal: not a git repository».
No se inicializó Git ni se alteró ningún directorio protegido.

## LiDAR

Visor F2 conservado, 39,922 de 399,212
puntos reales, cada décimo punto, sin interpolación ni alturas artificiales.
CRS EPSG:32616 + EPSG:5773. Captura real sin exageración vertical en
booklet/img/relieve-lidar.png; créditos completos en img/CREDITOS.md.
Recurso binario 638,752 bytes. WebGL cargado sin error, hash verificado.
Abrir /visor_lidar/ mediante el mismo servidor del booklet. NASA/OpenTopography
permanecen en una familia. INEGI y Heidelberg siguen pendientes para otras capturas
independientes; Hells Bells es Quintana Roo y CC BY-SA 4.0. Sin AR completo ni QR.

## Preparación de publicación

Revisar docs/manifest_entrega_f3.csv, docs/estado_f3.csv y booklet/ficha.md.
Confirmar destino escrito: main del repositorio oficial, o URL sustituta aceptada
por Data Visualization Team y TI, además de autorización del propietario.
repo_publicable limpio no sustituye automáticamente al oficial. Falta confirmar
permisos y autorización de publicación; no se realizaron comprobaciones remotas
de commit/main/booklet porque no se publicó. No presentar esos controles como aprobados.
Mantener laboratorio/raw, entornos y evidencias pesadas fuera del repositorio.
Antes de commit: revisar .gitignore, tamaños y git status/diff en el destino real.
No se incluyen datos personales ni coordenadas de pozos en el booklet; inspección
de campos y rutas ejecutada, sin afirmar un análisis automatizado exhaustivo de PII.
