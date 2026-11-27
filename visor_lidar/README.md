# Visor LiDAR real · prueba local F2

Desde la raíz VM_EQUIPO7:

    python3 -m http.server 8000  --directory repo_publicable/visor_lidar

Abrir la entrada HTML del módulo en un navegador con WebGL. No usar file://.
Detener el servidor con Ctrl+C. El visor no necesita CDN ni instalación de
paquetes: solo HTML, CSS, JavaScript y los recursos pequeños incluidos.

Arrastrar gira la nube; la rueda acerca. Hay controles de giro, inclinación,
zoom y clases, además de restablecer. La exageración vertical inicia en 1× y
cambia exclusivamente la vista, con indicación visible del factor.

## Datos y adaptación

Origen: NASA G-LiHT AMIGA-Carb, captura abril–mayo de 2013; reprocesamiento
Benjamin Britton 2026, distribuido por OpenTopography:
https://doi.org/10.5069/G9TH8JX9

Selección determinista de una observación cada diez del LAZ recuperado en F1,
sin aleatoriedad, interpolación ni puntos agregados. Formato puntos.bin:
cuatro float32 little-endian por observación, este relativo, norte relativo,
altura relativa y clase. Metadatos, cantidad, licencia y SHA en metadatos.json.
Se aplica una traslación común para precisión numérica; el origen y los índices
se conservan en el laboratorio para reproducir la transformación.

CRS fuente EPSG:32616 + EPSG:5773. Unidades métricas. La clase 2 es suelo;
la clase 8 se utiliza en este producto para retornos próximos al suelo, según
su propia definición. No aplicar automáticamente la etiqueta genérica LAS.

Crédito: Britton (2026), NASA Goddard G-LiHT, OpenTopography; apoyo del programa
University of Cincinnati Bearcat AI, UC_BearcatAI_2025. Datos adaptados bajo
CC BY 4.0: https://creativecommons.org/licenses/by/4.0/
Cambios: submuestreo, traslación y conversión float32 documentados.

La captura NASA y su reprocesamiento OpenTopography cuentan como una adquisición.
Esta porción al sur de Mérida no confirma cobertura de un cenote y no representa
cuevas ni profundidad del acuífero.

## Reproducción técnica

Con el entorno virtual ya preparado:

    laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/ejecutar_f2.py

Prueba de navegador en este entorno WSL, con bibliotecas locales ya extraídas:

    LD_LIBRARY_PATH=laboratorio_local/.venv_f2/runtime/usr/lib/x86_64-linux-gnu PLAYWRIGHT_BROWSERS_PATH=laboratorio_local/navegadores_f2 laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/probar_visor.py

El servidor de prueba se cierra automáticamente. Prueba mediante Chromium
con SwiftShader; no sustituye una prueba AR o en un teléfono físico.
Capturas y evidencia quedan en laboratorio_local/logs/f2/.

## F4.6 · contexto y cenote

El visor tiene dos módulos enlazados: index.html (LiDAR real) y cenote.html
(vista auténtica del modelo Hells Bells con esquema conceptual). Ambos funcionan
sin solicitudes externas, incluso sirviendo únicamente esta carpeta. Outfit
y su licencia OFL están incluidos en recursos/ para mantener esa autonomía.

El mapa SVG/GeoJSON local muestra Yucatán, una referencia de la zona sur de
Mérida y la envolvente calculada del LAZ. No se inventó una coordenada de centro
urbano ni se ubicó El Zapote sobre este mapa. La flecha del visor sigue el
norte de cuadrícula según el giro; el mapa regional tiene norte geográfico.
La proyección equirectangular del mapa es de localización, no para medir áreas.

Hells Bells: El Zapote, Quintana Roo; Universidad de Heidelberg; CC BY-SA 4.0.
La imagen es la vista original ya validada. Malla interactiva, conversión a GLB
y AR permanecen pendientes; el módulo no se presenta como una malla cargada.
La explicación trata vulnerabilidad potencial, sin atribuir contaminación medida.

Recursos y procedencia: recursos/FUENTES_CONTEXTO.json. Capturas complementarias
en booklet/img/lidar-contexto-f46.png y cenote-vulnerabilidad-f46.png; sus créditos
y pies de figura están en booklet/img/CREDITOS_F46.md. No se genera QR a localhost.
Informe vigente: docs/informe_f46.md. Los informes F2/F3/F4 se conservan como historia.

## F5-A · publicación estática preparada

El sitio funciona en alojamiento estático y rutas de proyecto; no requiere Python
de producción, API privada o laboratorio. Entradas relativas desde la raíz del
paquete. Git local inicializado en main;
sin remoto ni publicación. Ver docs/github_pages.md para el procedimiento posterior.
QR principal pendiente de URL pública confirmada del visor en F5-B. No hay QR
definitivo. Fuente de la imagen LiDAR: NASA G-LiHT / OpenTopography, CC BY 4.0;
Heidelberg queda como referencia secundaria. No se amplió AR o malla 3D.

## F5-B · destino público real

Sitio: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/
Capítulo: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/booklet/
LiDAR principal: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/visor_lidar/
Heidelberg secundario: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/visor_lidar/cenote.html
PDF carta: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/booklet/capitulo-08.pdf
QR definitivo generado, nominal 30 × 30 mm y margen de cuatro módulos.
Decodificación automática del PDF aprobada; escaneo físico PENDIENTE_USUARIO.
Los apartados anteriores documentan la preparación histórica, no el estado actual.
