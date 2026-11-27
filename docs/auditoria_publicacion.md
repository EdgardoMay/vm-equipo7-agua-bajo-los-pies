> Actualización posterior: F4.6 amplió únicamente el visor y las imágenes opcionales. El estado vigente y el inventario actualizado se describen en [informe_f46.md](informe_f46.md). Los resultados y tamaños F4 de este informe son históricos.

# Auditoría final de publicación · F4 · Equipo 7

Fecha de auditoría UTC: 2026-11-26T20:55:23.557349+00:00. Entrega: 27/11/2026, 23:59, America/Mexico_City.
Proyecto confirmado en el workspace VM_EQUIPO7; paquete: repo_publicable/.
Resultado: **PREPARADO TÉCNICAMENTE; PUBLICACIÓN CONDICIONADA** a destino,
autorización y aceptación editorial. No se ejecutó git init, commit, push ni
creación de remoto. El .git principal protegido no se modificó.

## Alcance y decisiones conservadas

Se leyeron AGENTS.md, PLAN_TRABAJO.md, CHECKLIST_ENTREGA_V3.md y los informes
F1/F2/F3. Se consultaron catálogos, linaje, fuentes y scripts. La secuencia F4
aplicada es la autorizada por el usuario, aunque el plan inicial enumera fases
de otra manera. V4 sigue vigente por confirmación escrita previa del usuario;
V3 no está disponible. No se renombraron carpetas ni se modificaron originales,
CSV, narrativa, visualizaciones o manifiesto congelado F3.

## Resultado de las verificaciones solicitadas

| N.º | Verificación | Resultado y evidencia |
|---:|---|---|
| 1 | Instrucciones e informes | Leídos; contradicciones V3/V4 y numeración conservadas como antecedentes |
| 2 | Estructura completa | 92 archivos publicables; roles, tamaños y hashes en inventario |
| 3 | Carácter definitivo y dependencias | 28 archivos F3 conservan hashes; D3/Outfit locales; ETL y navegador documentados |
| 4 | Tres HTML y rutas | HTTP 200 desde copia sin laboratorio; 28 referencias estáticas resueltas dentro del paquete |
| 5 | Simulaciones, privacidad y secretos | Sin hallazgos de patrones sensibles ni campos personales en CSV; excepciones documentales justificadas abajo |
| 6 | Tamaños y licencias | Todos bajo 100 MiB; licencias_publicacion.md y dependencias_publicacion.csv |
| 7 | Ficha, fuentes y cifras | CSV, DOM y ficha coinciden; pruebas de fórmulas e integridad aprobadas |
| 8 | Escena 2 | Carta F16-10 serie V, no crecimiento; aceptación editorial PENDIENTE |
| 9 | Visor LiDAR | Observaciones reales cotejadas con LAZ; atribución, superficie y límites visibles |
| 10 | Español | README nuevo e instrucciones/documentación en español; se preservan textos legales y nombres de procedencia originales |
| 11 | Autonomía y ETL | Visualización aislada aprobada; reproducción real en copia, sin reutilizar processed/logs |
| 12 | Exclusiones | .gitignore probado: raw, cachés, entornos, temporales y binarios pesados excluidos; puntos.bin permitido expresamente |
| 13 | Git propio/heredado | No hay .git dentro del paquete; git local devuelve 128 por .git principal inválido/protegido; no heredó remoto ni rama válidos |
| 14 | Informe | Este documento y evidencias_f4/ |
| 15 | Inventario | inventario_publicacion.csv y sello SHA-256; comprobación con --verificar |

## Tamaño y composición

**92 archivos, 2,690,645 bytes (2.566 MiB)**, incluyendo
documentación, evidencia y los dos archivos del inventario/sello.
Archivo mayor: `visor_lidar/puntos.bin`, 638,752 bytes.
Sin raws, entornos, cachés, fuentes geoespaciales pesadas ni historia Git.
`visor_lidar/puntos.bin` es el recurso ligero revisado de 638,752 bytes.

Inventario: cada archivo de contenido tiene ruta, rol, bytes y SHA-256.
El inventario no se incluye a sí mismo ni a su sello para evitar autorreferencia;
su hash está en inventario_publicacion.sha256. El sello se verifica contra el
inventario y su propio hash se informa por consola. Son dos archivos de control
adicionales, contados en el total. El manifiesto F3 conserva su alcance histórico
de 28 archivos de booklet/ y visor_lidar/, sin ampliarlo retroactivamente.

## Escenas y cifras finales

| Escena | Registros | Cifra reproducida | Estado |
|---|---:|---|---|
| Drenaje | 12 | 78.81% de viviendas de Yucatán con fosa/tanque, 2020 | LISTA localmente |
| Territorio | 17 | 1.11% de la carta F16-10 en ZU, serie V, 2010–2011 | CONDICIONADA editorialmente |
| Acuífero | 65 | 7.51% de la red con lectura en 2025, 31 de 413 | LISTA localmente |

No se declara aprobado el cambio editorial de escena 2. Crecimiento I–V sigue
BLOQUEADO por CRS/clases/máscara no homologados. No se extrapola ciudad o municipio
desde la carta. Debe comunicarse y obtener aceptación del Data Visualization Team.
No se enviaron mensajes. Acuífero: sin profundidad absoluta ni presión RHA XII
atribuida al 3105. Los 31 registros no representan a todos los pozos del acuífero.

## Pruebas ejecutadas y reproducibilidad

- 21 pruebas completas aprobadas: 8 históricas F2, 5 F3 y 8 del paquete F4.
- 8 pruebas F4 repetidas en copia aislada con Python -S, sin paquetes externos
  ni laboratorio adyacente. Son distintas de las pruebas contra originales.
- Reconstrucción completa F2 + selección F3 en copia temporal: tres CSV, ficha,
  binario y metadatos LiDAR idénticos por SHA-256. 13 pruebas de datos aprobadas
  sobre esa reconstrucción. Los 50 originales F1 conservaron sus hashes antes
  y después. El laboratorio real no recibió salidas ni logs nuevos de F4.
- Chromium 159.0.8154.6: tres escenas, capítulo y visor mediante HTTP local,
  copia publicable como raíz, sin solicitudes externas, fallos HTTP ni errores JS.
  D3 7.9.0, Outfit local, etiquetas/cifras desde CSV, escritorio y móvil sin
  desborde de página. Impresión: cuatro páginas con las tres cifras verificadas
  en el texto del PDF. Se conservan capturas de las escenas y del visor.
- Visor: 39,922 puntos cargados, hash correcto, WebGL sin error,
  93,001 píxeles de puntos detectados; filtro y restablecer probados.

Comandos efectivamente ejecutados desde el workspace:

```sh
laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/reproducir_en_copia_f4.py
laboratorio_local/.venv_f2/bin/python -B -m unittest discover -s repo_publicable/tests -v
LD_LIBRARY_PATH=laboratorio_local/.venv_f2/runtime/usr/lib/x86_64-linux-gnu PLAYWRIGHT_BROWSERS_PATH=laboratorio_local/navegadores_f2 laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/probar_paquete_f4.py
python3 -B repo_publicable/src/cerrar_auditoria_f4.py
python3 -B repo_publicable/src/cerrar_auditoria_f4.py --verificar
```

La primera prueba F4 del texto «no representa cuevas» falló al encontrar un salto
de línea en README. Se corrigió la prueba para normalizar espacios, sin cambiar
la advertencia ni los datos, y se repitió la suite. Solo se cuentan ejecuciones
aprobadas posteriores. Evidencia en docs/evidencias_f4/.

## Licencias y dependencias

INEGI: libre uso con atribución. CONAGUA R081/R082: CC BY 4.0, evidencia del API
oficial preservada en F3 y extracto público sin identificadores administrativos
en evidencias_f4/licencia_conagua.json. LiDAR y adaptación: CC BY 4.0 con crédito
Britton/NASA/OpenTopography y UC_BearcatAI_2025. D3 ISC y Outfit OFL incluidos.
R083/SINA sin licencia específica confirmada: original y filas RHA no incluidos.
Hells Bells CC BY-SA 4.0, Quintana Roo, sin malla incluida. No se declara una
licencia global para código/narrativa propios sin decisión de sus titulares.

Mostrar requiere solo servidor HTTP y navegador; el visor necesita WebGL y
Web Crypto (localhost o HTTPS). ETL/pruebas visuales: Python 3.12.3 y versiones
fijadas en src/requirements-f2.txt, Chromium y, en este WSL, NSS/NSPR extraídas
localmente. No se instalaron dependencias en F4. No se incluyen navegador,
paquetes ni wheels. Las versiones están fijadas, pero no hay lock con hashes
de wheels ni garantía de disponibilidad futura de los servidores de origen.

Se documentan 52 entradas/insumos de reproducción: 50 recuperaciones F1 y dos
registros de metadatos F3. Fuentes con versión/commit, URL y hash; futuras
respuestas diferentes se revisan, no se aceptan automáticamente. Los scripts
históricos de ETL requieren conservar el nombre relativo repo_publicable/.

## Privacidad, simulaciones y alcance del escaneo

No hay archivos de observaciones simuladas. El catálogo referencia cuatro
SIMULADO_* del repositorio original únicamente para excluirlos (BLOQUEADA,
NO_ADQUIRIDA); no se descargaron ni se cuentan como datos propios reales.
D3 original incluye APIs aleatorias: no se usan para producir observaciones
ni geometrías; el JavaScript propio no usa Math.random ni fija las tres cifras.
Las menciones de prueba/advertencia no son ejecución de datos simulados.

No se detectaron rutas privadas, tokens GitHub, claves privadas, claves AWS o
credenciales incrustadas en URL según patrones revisados. Los CSV no contienen
campos de nombres, correos, teléfonos o coordenadas de pozos. Se conservan
autoría del equipo y créditos legales. Escaneo heurístico y revisión de campos,
no garantía absoluta de ausencia de todo secreto o dato personal posible.
Sin enlaces simbólicos publicables. Solo existe un enlace temporal al raw
durante la reconstrucción; se elimina junto con su copia al finalizar.

## Git y condiciones pendientes de publicación

No existe .git propio, anidado ni archivo .git heredado en repo_publicable/.
La raíz del workspace tiene .git protegido; se comprobó existencia/permisos,
sin editarlo ni inicializar otro allí. rev-parse, status, remote y branch
ejecutados sobre repo_publicable devuelven código 128: no hay repositorio válido.
No hay configuración local/remoto/historia que preservar dentro del paquete.
Se registraron nombres de claves globales/sistema y ausencia de variables de
redirección Git, sin publicar sus valores privados. Ver estado_git.json.

Antes de publicar:

1. Comunicar y recibir aceptación editorial de la alternativa de escena 2.
2. Confirmar destino y permiso del propietario. Main oficial o URL sustituta
   aceptada por TI y Visualización; repositorio limpio no sustituye al oficial.
3. Confirmar autoría/permisos y elegir, si se desea, licencia del código propio.
4. Respaldar laboratorio y fuentes exactas fuera de la máquina principal.
5. Obtener autorización específica de publicación; inicializar Git únicamente
   en repo_publicable/ según publicacion_git.md, revisar índice, diff y tamaños.
6. Tras publicación autorizada, verificar commit remoto main, booklet accesible
   y alojamiento HTTPS funcional. Solo entonces crear QR y comunicar URL.

La matriz extendida conserva pendientes estatal/local/scraping/propia/LiDAR;
no se inventaron recursos ni se usa esa cuota para fingir aprobación del booklet.
Se termina F4 sin publicación. Los comandos Git de publicacion_git.md son
recomendaciones condicionales, no acciones ejecutadas.
