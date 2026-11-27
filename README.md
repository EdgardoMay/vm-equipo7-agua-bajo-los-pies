> Estado vigente F5-B: sitio publicado en https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/. [Booklet](https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/booklet/), [LiDAR](https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/visor_lidar/) y [PDF con QR](https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/booklet/capitulo-08.pdf). Las secciones de preparación anteriores describen fases históricas; ver docs/informe_publicacion_f5b.md.

# El agua bajo los pies · Equipo 7 · Visual Modeling UPY

Gustavo y Edgardo · Acto 4 · Narrativa común: «¿Para quién está creciendo Mérida?».
Entrega del equipo: 27 de noviembre de 2026, 23:59, America/Mexico_City.

## Ver el capítulo sin datos externos

Desde esta carpeta, con Python 3:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Abrir http://127.0.0.1:8000/booklet/ y http://127.0.0.1:8000/visor_lidar/.
Detener con Ctrl+C. También sirve cualquier servidor estático con rutas relativas.
No abrir los HTML con `file://`: CSV, módulos y binarios requieren HTTP.
No se necesita laboratorio, npm, compilación ni conexión a CDN para visualizar.
D3 7.9.0, Outfit y sus licencias están incluidos.

## Entrega y límites

| Escena | CSV | Alcance | Estado |
|---|---|---|---|
| Drenaje | booklet/datos/escena-1.csv | México/Yucatán, Censo 2020 | Lista localmente |
| Mapa de la red | booklet/datos/escena-2.csv | Acuífero 3105 regional; detalle cartográfico F16-10 | Viable; aceptación editorial PENDIENTE |
| Acuífero | booklet/datos/escena-3.csv | Red y balance del acuífero 3105 | Lista localmente |

La escena 2 muestra registros regionales de la red 3105 y un subconjunto en un detalle cartográfico; **no mide crecimiento histórico de Mérida** ni representa el municipio.
Debe comunicarse y confirmarse la alternativa con Data Visualization Team antes
de integrarla. No existe confirmación editorial registrada.
La escena 3 no publica profundidad absoluta ni atribuye presión RHA XII al 3105.
El visor muestra superficie LiDAR real; no reconstruye cuevas o cenotes bajo tierra.
NASA y OpenTopography distribuyen la misma captura de 2013, reprocesada en 2026.

## Contenido y pruebas

- `booklet/`: capítulo, ficha, tres CSV definitivos, tres escenas y recursos locales.
- `visor_lidar/`: WebGL, datos reducidos, metadatos y atribución.
- `src/`: transformaciones, pruebas de navegador y auditorías.
- `tests/`: pruebas desde originales y pruebas del paquete sin laboratorio.
- `scripts/`: herramientas históricas de recuperación y auditoría F1.
- `docs/`: catálogos, linaje, informes por fase e inventario publicable.

Prueba del paquete con biblioteca estándar, desde esta carpeta:

```sh
python3 -B -m unittest discover -s tests -p test_publicacion_f4.py -v
```

Las pruebas F2/F3 completas requieren los originales y evidencias del laboratorio.
Ver [reproducción](docs/reproduccion.md), [fuentes](booklet/datos/FUENTES.md),
[licencias](docs/licencias_publicacion.md) y [auditoría F4](docs/auditoria_publicacion.md).
Los informes F1/F2/F3 son históricos; no sustituyen el estado actual F4.
No ejecutar las ETL sobre la entrega congelada; reproducir en una copia de trabajo
y cotejar los hashes antes de aceptar cambios.

## Publicación pendiente

Este directorio todavía no está inicializado como repositorio Git. No se publicó.
El repositorio oficial académico es Audileleach/Water_situation_Sources, `main`.
Un nuevo repositorio limpio requiere aceptación escrita de URL sustituta por TI
y Data Visualization Team, además de permiso del propietario. Ver los comandos
condicionales en [preparación Git](docs/publicacion_git.md).
V4 es vigente por confirmación escrita del usuario; las referencias a V3 en los
documentos iniciales se conservan como antecedentes.

## Antecedente F4.6 (histórico)

El visor añade un mapa local y un módulo documental de Hells Bells en
`/visor_lidar/cenote.html`. La vista de Heidelberg es una captura auténtica:
la malla interactiva no está integrada. Quintana Roo, CC BY-SA 4.0; explicación
de vulnerabilidad, sin afirmar contaminación medida. Los CSV y las escenas D3
permanecen intactos. Ver [informe F4.6](docs/informe_f46.md) y
[créditos de capturas](booklet/img/CREDITOS_F46.md).

F4 es una auditoría histórica. El inventario de publicación se actualiza en F4.6;
el manifiesto F3 se conserva y se documentan cuatro archivos del visor autorizados
para cambiar. La validación vigente es `cerrar_auditoria_f4.py --verificar` más
la suite completa (26 pruebas). No ejecutar el generador del cierre F4 histórico
sobre este paquete ampliado; usar `src/cerrar_f46.py` para regenerar su documentación.

## Revisión editorial vigente

La escena 2 vigente es el mapa regional de registros del acuífero 3105, con detalle
cartográfico de la carta F16-10; no crecimiento urbano ni inventario de Mérida.
La carta de 17 clases queda archivada como plan B. Aceptación editorial PENDIENTE.
El título incorpora el hallazgo censal, los porcentajes visibles usan un decimal
y el puente al Acto 5 queda impreso. CSV1/3 y visor F4.6 conservan sus hashes.
Las descripciones anteriores de fases y sus garantías corresponden a esos cierres.
Validación vigente: `src/cerrar_auditoria_f4.py --verificar`; regeneración:
`src/preparar_editorial.py`, `src/validar_editorial.py`, `src/cerrar_editorial.py`.
Informe y PDF en docs/informe_editorial.md y docs/evidencias_editorial/.
No se declara que Data Visualization Team haya revisado V2, F4.6 o esta revisión.

## F5-A · estado vigente

Entradas estáticas en index.html, booklet/ y visor_lidar/. Preparación para
GitHub Pages: main y /(root), .nojekyll incluido; instrucciones en docs/github_pages.md.
No se creó remoto ni se ejecutó push. Git local: inicializado en main; este entregable forma parte de su primer commit.
El SHA se consulta con `git rev-parse HEAD` y se registra al concluir, fuera del
árbol versionado para evitar la autorreferencia del commit.

Títulos distintos: 3 de 61 pozos del detalle y disponibilidad administrativa del
3105. Los tres CSV conservan sus hashes; 31 de 413 sigue siendo el total regional.
VEAS se desarrolla al aparecer. El relieve relativamente plano es contexto,
sin estimación de infiltración total o contaminación. Nuevo feedback registrado
en docs/retroalimentacion_f5a.md; los informes anteriores son históricos.

QR definitivo pendiente de URL pública estable F5-B. Preparación: docs/QR.md y
src/generar_qr_lidar.py; no hay un QR falso ni URL pública supuesta. Hells Bells
es enlace secundario del visor. Falta coordinar el orden 3D del booklet integrado.
Validación vigente: src/validar_f5a.py, tests/ y src/cerrar_auditoria_f4.py --verificar.
Para nuevas máquinas: instalar en entorno virtual src/requirements-f2.txt y
src/requirements-qr.txt si se ejecutará la suite completa. No son dependencias web.

## F5-B · publicación y QR

Repositorio nuevo: https://github.com/EdgardoMay/vm-equipo7-agua-bajo-los-pies. Pages main y /(root), HTTPS real
comprobado, sin API privada o laboratorio en ejecución. QR principal de 30 mm
hacia el visor LiDAR; Heidelberg sigue secundario. PDF: booklet/capitulo-08.pdf.
Fuentes, CSV y nube sin cambios. Revisión visual histórica conservada localmente,
excluida del árbol actual mediante .gitignore; no se reescribe historia Git.
Validación vigente: src/validar_qr_pdf_f5b.py y src/comprobar_sitio_publico.py.
42 pruebas completas requieren también src/requirements-publicacion.txt en el
entorno virtual; las dependencias de pruebas no se cargan en el sitio estático.
La comprobación física del QR impreso permanece PENDIENTE hasta confirmación del usuario.
