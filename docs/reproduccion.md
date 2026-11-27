# Reproducción y dependencias · F4

## Visualización y pruebas sin laboratorio

El booklet y el visor son estáticos. Solo requieren HTTP y navegador moderno
con JavaScript; WebGL y Web Crypto para el visor. Web Crypto funciona en localhost
y normalmente exige HTTPS en alojamiento público. No hay CDN ni carga del laboratorio.

Desde la raíz del repositorio:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
python3 -B -m unittest discover -s tests -p test_publicacion_f4.py -v
python3 -B src/cerrar_auditoria_f4.py --verificar
```

El primer comando mantiene un servidor hasta Ctrl+C; ejecutar las pruebas en
otra terminal. Abrir `/booklet/` y `/visor_lidar/` bajo el servidor.
Las ocho pruebas F4 funcionan con la biblioteca estándar y sin laboratorio.
No ejecutar `unittest discover` sin filtro en una copia sin originales: F2/F3
son pruebas de datos y necesitan insumos externos explícitos.

## Fuentes externas para las ETL

Los originales no se publican. Los scripts históricos esperan esta estructura
relativa, independientemente de la ubicación de la computadora:

```text
workspace/
  repo_publicable/    # nombre requerido por los scripts F1/F2/F3 históricos
  laboratorio_local/
    raw/
    processed/
    logs/
```

Para visualizar, el repositorio puede tener cualquier nombre; para reproducir
los scripts históricos, conservar `repo_publicable` o preparar una copia con
ese nombre. No hay rutas privadas incrustadas ni necesidad de un usuario concreto.

`entradas_reproduccion.csv` identifica los archivos recuperados F1 y los dos
metadatos adicionales necesarios para preparar/probar F3: URL, versión o commit,
bytes, SHA-256 y ubicación relativa. `catalogo_fuentes.csv` aporta institución,
licencia, corte, distribución oficial y copia fijada a commit. Los originales
del repositorio de fuentes están fijados a
`bcf3552537f0c401e4b0d714c746d076e3c09d7d`.

Para generar los CSV se necesitan R076, las cinco series R165–R161, R081, R082
y, por el pipeline histórico F2, R083; para la reducción, LIDAR_OT_L1S446.
La suite F2 comprueba además los 50 archivos recuperados en F1, no solo esas
entradas analíticas. Para repetir F3 se necesitan los metadatos preservados
`raw/metadatos/f3/aguas_subterraneas_api.json` y `recuperacion_recursos.json`.
Este último describe los recursos de software y sus hashes; no es un dataset.

No asumir que una API mutable devuelve hoy los bytes de la consulta de F3.
Cuando una recuperación no coincida en SHA, detenerse: usar el respaldo exacto
del equipo o registrar y validar una nueva versión antes de incorporarla.
No reconstituir archivos raw manualmente ni sustituir observaciones por simulaciones.
La disponibilidad pública futura de todos los originales no está garantizada;
CONAGUA/SINA requirieron una copia de GitHub durante F1. Sigue pendiente respaldo
externo del laboratorio. Las herramientas F1 no se ejecutaron de nuevo en F4.

## Entorno de proyecto

Python comprobado: 3.12.3. Dependencias Python fijadas en `src/requirements-f2.txt`;
las de auditoría histórica F1, en `scripts/requirements-f1.txt`.
Con los originales presentes, crear un entorno virtual local fuera del repositorio:

```sh
python3 -m venv laboratorio_local/.venv_f2
laboratorio_local/.venv_f2/bin/python -m pip install -r repo_publicable/src/requirements-f2.txt
```

Son comandos de preparación para otra máquina; F4 no instaló dependencias.
El archivo fija versiones, pero no es un almacén de wheels ni un lock con hashes
de cada distribución binaria. Anotar plataforma y versiones al reproducir.

Playwright requiere además su navegador Chromium, no incluido en Git. En un
entorno nuevo, si se desea la prueba visual y con autorización de instalación:

```sh
PLAYWRIGHT_BROWSERS_PATH=laboratorio_local/navegadores_f2 laboratorio_local/.venv_f2/bin/python -m playwright install chromium
```

En el WSL auditado, las bibliotecas NSS/NSPR se extrajeron bajo el entorno virtual
sin modificar el sistema. Ver entorno_f2.md. Las rutas LD_LIBRARY_PATH siguientes
son relativas y específicas de ese entorno: no son dependencias del booklet web.

## Reproducción comprobada, preservando la entrega

Desde el workspace, con fuentes y entorno existentes:

```sh
laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/reproducir_en_copia_f4.py
laboratorio_local/.venv_f2/bin/python -B -m unittest discover -s repo_publicable/tests -v
LD_LIBRARY_PATH=laboratorio_local/.venv_f2/runtime/usr/lib/x86_64-linux-gnu PLAYWRIGHT_BROWSERS_PATH=laboratorio_local/navegadores_f2 laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/probar_paquete_f4.py
```

El primer script copia el código a un workspace desechable excluido de Git;
comparte raw solo para lectura y coteja sus 50 hashes antes/después. Ejecuta
ejecutar_f2.py y preparar_f3.py desde cero, sin reutilizar logs/processed, y
compara los tres CSV finales, ficha, binario y metadatos LiDAR con la entrega.
Ejecuta las 13 pruebas F2/F3 sobre esa reconstrucción. No sobrescribe el booklet
congelado. Para nuevos originales solo se autoriza una versión tras validación.

El segundo comando necesita el laboratorio completo y agrega las ocho pruebas
del paquete. El tercero sirve exclusivamente una copia publicable sin laboratorio
adyacente, bloquea solicitudes externas y valida Chromium, impresión y WebGL.
Los servidores y copias temporales se cierran/eliminan al terminar; la carpeta
vacía `.auditoria_temporal/` queda excluida. Evidencias en docs/evidencias_f4/.

Los scripts de cierre F2/F3 son históricos y reescriben documentos/manifest de
su fase. No ejecutarlos sobre el paquete ya auditado para una simple comprobación.
La validación y el inventario final F4 se ejecutan con `cerrar_auditoria_f4.py`.

## Reproducción de la ampliación F4.6

Los archivos finales de recursos/ permiten abrir ambos módulos sin laboratorio.
Para regenerarlos, con el entorno F2 y el GeoJSON original F4.6 ya disponible:

```sh
laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/preparar_contexto_f46.py
LD_LIBRARY_PATH=laboratorio_local/.venv_f2/runtime/usr/lib/x86_64-linux-gnu PLAYWRIGHT_BROWSERS_PATH=laboratorio_local/navegadores_f2 laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/probar_visor_f46.py
laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/cerrar_f46.py
python3 -B repo_publicable/src/cerrar_auditoria_f4.py --verificar
```

Entrada adicional: laboratorio_local/raw/metadatos/f46/mex_adm1_simplified.geojson,
4,002,824 bytes, SHA-256 b423203a468351f334077096fc28a2e3cc6851c68d7a0710e341e780955b8425.
URL fijada y metadatos: visor_lidar/recursos/FUENTES_CONTEXTO.json.
El archivo nacional permanece fuera de Git; se publica solo Yucatán (28,842 bytes).
También requiere el LAZ y la vista Heidelberg ya recuperados en F1. No se
requieren dependencias nuevas: las de preparación son las mismas de F2.

Las pruebas F4 evolucionaron para comprobar el manifiesto F4.6 sin relajar la
inmutabilidad de todo el booklet previo, incluida la ficha y sus CSV/D3.
Cuatro archivos originales del visor pueden cambiar por autorización F4.6;
los demás del manifiesto F3 deben conservar su hash. Los verificadores históricos
F3 que exigen exactamente su conjunto original corresponden a aquel cierre:
usar el verificador vigente F4/F4.6 para esta ampliación.

## Revisión editorial vigente

Secuencia de actualización en copia de trabajo: src/preparar_editorial.py,
src/validar_editorial.py y src/cerrar_editorial.py. Entorno F2 ya documentado;
sin dependencias nuevas. Comandos completos en booklet/datos/FUENTES.md.
La escena 2 tiene ahora 413 filas. El plan B y la ficha histórica están en
docs/alternativas/; las pruebas F3 verifican allí las cifras de aquella fase,
y tests/test_editorial.py comprueba el producto actual desde el ZIP original.
El manifiesto vigente es manifest_editorial.csv; F3 y F4.6 siguen históricos.
No ejecutar sus generadores de cierre sobre la revisión actual para comprobarla.
Las ocho pruebas del paquete pueden ejecutarse sin laboratorio; las pruebas
completas (30) necesitan los originales y el estado F2 como antes.
La representación usa posiciones generalizadas, no geolocalización exacta.

## F5-A vigente

Después de preparar_editorial.py se aplica preparar_f5a.py. No cambian los CSV.
Prueba de subruta Pages y nuevo PDF: src/validar_f5a.py. Cierre e inventario:
src/cerrar_f5a.py. Los cierres previos corresponden a fases históricas.
La suite completa tiene ahora 37 pruebas y requiere también requirements-qr.txt
en el entorno virtual. Segno 1.6.6 solo prepara el futuro QR: no es dependencia web.
No ejecutar generar_qr_lidar.py sin autorización F5-B y URL pública estable.
La verificación read-only es src/cerrar_auditoria_f4.py --verificar.

## Verificación de publicación F5-B

Además de requirements-f2.txt y requirements-qr.txt, la suite de publicación usa
requirements-publicacion.txt (zxing-cpp y pypdfium2), instalados solo en entorno
virtual. No son dependencias web. src/validar_qr_pdf_f5b.py exporta y decodifica
el PDF, src/comprobar_sitio_publico.py valida HTTPS inicial/final y
src/cerrar_f5b.py prepara el manifiesto e inventario. La prueba pública final
se guarda fuera del repositorio para registrar el SHA desplegado sin autorreferencia.
Los PDF/PNG históricos excluidos siguen localmente. Prueba física solo se marca
aprobada cuando el usuario confirma impresión y escaneo real.
