# Diario de validaciones · F1

26/11/2026. Comandos ejecutados desde la raíz del proyecto. No se ejecutaron comandos Git de mutación ni se modificó configuración del sistema.

| Comando / herramienta | Resultado real |
|---|---|
| cat AGENTS.md PLAN_TRABAJO.md PROMPT_INICIAL_CODEX.md CHECKLIST_ENTREGA_V3.md | Relectura íntegra |
| rg --files --hidden con exclusiones de directorios protegidos | Detectó PDF V4, no V3 |
| Python socket.getaddrinfo / create_connection; lectura resolv.conf; presencia de variables proxy | Sandbox: DNS falla, TCP IP EPERM; sin proxies declarados |
| ip route; getent hosts github.com | Netlink EPERM, sin resolución en sandbox |
| Mismos diagnósticos con ejecución externa permitida | DNS de tres dominios, TCP OK, GitHub HTTP 200 |
| Conector GitHub fetch_commit(main) | Commit bcf3552537f0c401e4b0d714c746d076e3c09d7d |
| python3 -m pip --version; python3 -m venv --help; búsqueda de binarios/módulos | pip disponible; faltaban lectores; sin PDAL/Blender/GDAL CLI |
| python3 -m pip install --target laboratorio_local/herramientas_python --no-compile --disable-pip-version-check pypdf openpyxl pyshp laspy lazrs rasterio | Instalación local correcta, dependencias transitivas incluidas; versiones en scripts/requirements-f1.txt |
| python3 -B repo_publicable/scripts/recuperar_f1.py | Selección de originales y metadata, sin clon |
| python3 -B repo_publicable/scripts/recuperar_metadatos_f1.py | Fichas y listados oficiales pequeños recuperados |
| Invocaciones Python del helper recover(url,ruta,sha) | Contrastes directos INEGI concordantes; CONAGUA/ATDT/SINA 403; muestras reales NASA/OT recuperadas; URL/hashes/fechas en JSONL |
| urllib.request HEAD a Mesh_seg_bright.ply / .nxz | 200; tamaños 1,192,805,845 y 273,824,000 bytes; no cuerpos descargados |
| Navegación pública de solo lectura a heidICON; GET público JSON/DataCite | Licencia, método y fechas comprobados; sin login, envío ni modificación |
| PYTHONPATH=laboratorio_local/herramientas_python python3 -B repo_publicable/scripts/auditar_archivos_f1.py | CRC ZIP, XLSX, DBF/SHP, BIL, PNG, LAS/LAZ; puntos completos, conteos y fórmulas; evidencia en validacion_archivos_f1.json |
| python3 -B repo_publicable/scripts/generar_catalogos_f1.py | Catálogo, relaciones N:M, matriz, linaje e inventario recuperado creados |

Los metadatos descargados se guardan en laboratorio_local/raw/metadatos/; el registro inmutable de copias y relecturas es laboratorio_local/logs/recuperacion_f1.jsonl. El helper y sus scripts están en repo_publicable/scripts/. Para repetir la auditoría local no hace falta red ni nuevas descargas.

Incidencias corregidas en los scripts: la etiqueta DBF 88591 requería mapearse a ISO-8859-1; el CSV derivado del Censo tenía BOM UTF-8 y se ajustó su lectura a utf-8-sig. La auditoría y el generador se repitieron después; no se presentan las ejecuciones fallidas iniciales como correctas. Los archivos raw no se alteraron.

Rasterio advierte que la vista PNG no tiene georreferencia: es esperado para una imagen ilustrativa; el MDT sí tiene transformación y CRS. En el catálogo, VALIDADA tiene alcance técnico expresamente limitado; no significa exactitud científica ni licencia definitiva resuelta.

Limitaciones: las primeras copias no registraron versión de helper al instante de recuperación; se declara esa ausencia, sin inventar un commit. La auditoría final guarda el SHA del script; el código posterior de recuperación también estampa su versión. No se hizo respaldo fuera de la máquina, no se creó un remoto y no se publicaron archivos.

La comprobación de cierre se ejecuta con python3 -B repo_publicable/scripts/verificar_f1.py. Su resultado real se guarda en laboratorio_local/logs/verificacion_cierre_f1.json; consultar ese archivo para distinguir controles aprobados de pendientes.


## F2 · F2-20261126T202037Z

Entorno virtual local creado, lectores F1 fijados y pyproj/shapely/playwright instalados solo ahí. ETL ejecutada con src/ejecutar_f2.py; resultados y comandos en informe_f2.md. Pruebas en tests/test_f2.py y src/probar_visor.py; hashes/ambiente/entradas/salidas en laboratorio_local/logs/f2/ultima_ejecucion.json. No se modificaron originales ni sistema; sin publicación. Informe de reparación de geometría y restricciones de PNE conservados.


## F2 · F2-20261126T202134Z

Entorno virtual local creado, lectores F1 fijados y pyproj/shapely/playwright instalados solo ahí. ETL ejecutada con src/ejecutar_f2.py; resultados y comandos en informe_f2.md. Pruebas en tests/test_f2.py y src/probar_visor.py; hashes/ambiente/entradas/salidas en laboratorio_local/logs/f2/ultima_ejecucion.json. No se modificaron originales ni sistema; sin publicación. Informe de reparación de geometría y restricciones de PNE conservados.


## F2 · F2-20261126T202342Z

Entorno virtual local creado, lectores F1 fijados y pyproj/shapely/playwright instalados solo ahí. ETL ejecutada con src/ejecutar_f2.py; resultados y comandos en informe_f2.md. Pruebas en tests/test_f2.py y src/probar_visor.py; hashes/ambiente/entradas/salidas en laboratorio_local/logs/f2/ultima_ejecucion.json. No se modificaron originales ni sistema; sin publicación. Informe de reparación de geometría y restricciones de PNE conservados.

## Cierre F3

2026-11-26T20:43:23.237495+00:00: 13 pruebas y QA Chromium aprobados. Escenas 12/17/65 filas; alternativa editorial pendiente. Ver informe_f3.md. No publicación.

## F4.6 · contexto local

2026-11-26T21:29:31.534440+00:00: nube intacta, contexto calculado, vista Heidelberg auténtica y esquema conceptual. Pruebas y capturas en evidencias_f46/. No Git ni publicación.

## Revisión editorial posterior a F4.6

2026-11-26T22:37:49.794175+00:00: mapa real viable, plan B archivado, presentación a un decimal y PDF sin blancos. 30 pruebas y Chromium aprobados. Sin Git ni publicación.

## F5-A · preparación Pages y Git local

2026-11-27T04:19:10.675451+00:00: 37 pruebas aprobadas, ensayo bajo subruta y PDF carta de 4 páginas; tres CSV intactos, QR pendiente F5-B. Primer commit local autorizado tras pruebas; sin remoto ni push.

## F5-B · publicación y QR definitivo

2026-11-27T04:34:39.930112+00:00: repositorio nuevo, push normal y Pages main/(root). Sitio público inicial aprobado; QR real y PDF carta de cuatro páginas decodificados. 42 pruebas; CSV y LiDAR intactos. Ver informe y prueba pública final externa. Escaneo físico pendiente.
