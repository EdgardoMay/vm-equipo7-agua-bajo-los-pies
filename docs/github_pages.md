# GitHub Pages · preparación F5-A

El paquete es un sitio estático, sin compilación, servidor Python de producción,
API privada ni archivos del laboratorio. Python se utiliza solo para preparar
datos o ensayar HTTP local. Entradas: index.html, booklet/index.html y
visor_lidar/index.html. Hells Bells permanece en visor_lidar/cenote.html como
referencia secundaria; el QR principal futuro apunta al visor LiDAR.

Todos los recursos de ejecución se incluyen: D3 7.9.0, Outfit, CSS, JS, CSV,
GeoJSON, puntos.bin y vistas licenciadas. Rutas relativas, sin depender de un
dominio o de la raíz `/`. `.nojekyll` vacío evita procesar el paquete con Jekyll.
No se define CNAME ni se inventa una dirección pública.

## Comprobación realizada

El servidor de ensayo solo admite `/ensayo-pages-equipo7/`. Una dependencia
que escapara a la raíz fallaría; Chromium verificó las entradas, tres escenas,
mapa, LiDAR, cenote, fuentes y PDF bajo ese prefijo. Sin solicitudes externas,
errores JS o HTTP. Evidencia en evidencias_f5a/navegador.json. Es una prueba local
de compatibilidad, no un despliegue real de GitHub Pages ni garantía de su servicio.

## F5-B · pasos posteriores, no ejecutados

1. Confirmar propietario, nombre y destino aceptado por TI/Data Visualization.
   La nueva indicación pide Pages desde main, pero no confirma una URL sustituta
   concreta para la recolección académica del repositorio oficial.
2. Con autorización F5-B, crear un repositorio remoto vacío. Conectar su URL real
   como origin y empujar main sin forzar ni mezclar el historial de las fuentes.
3. En Settings → Pages, seleccionar Source: Deploy from a branch, rama `main`,
   carpeta `/(root)`. Guardar y esperar el despliegue. Se requieren permisos
   adecuados del propietario; no se configuró nada remotamente durante F5-A.
4. Copiar la URL que GitHub confirme, abrir raíz, booklet/ y visor_lidar/ mediante
   HTTPS y comprobar recursos, WebGL, fuentes, CSV y atribuciones. No usar la URL
   de github.com que muestra el código HTML como destino del QR.
5. Confirmar la URL estable del visor, preparar su QR con el procedimiento QR.md,
   reexportar el PDF y verificar físicamente desde celular.

La raíz está preparada para ambas entradas; no hace falta servidor Python en Pages.
Web Crypto del visor necesita contexto seguro HTTPS, suministrado por el sitio.
El historial original no se reutiliza ni se altera.

Documentación oficial consultada:
[configurar la fuente](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
y [crear el sitio y desactivar Jekyll](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site).

## Ensayo local reproducible

Desde el workspace, con el entorno de pruebas ya documentado:

```sh
LD_LIBRARY_PATH=laboratorio_local/.venv_f2/runtime/usr/lib/x86_64-linux-gnu PLAYWRIGHT_BROWSERS_PATH=laboratorio_local/navegadores_f2 laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/validar_f5a.py
```

El script abre y cierra su servidor temporal; no inicializa Git ni publica.
Para revisión manual, las instrucciones de servidor local están en reproduccion.md;
no son una dependencia del producto público.

## Configuración F5-B aplicada

Cuenta/propietario: EdgardoMay. Repositorio nuevo público: https://github.com/EdgardoMay/vm-equipo7-agua-bajo-los-pies.
Pages habilitado mediante API: build_type legacy, source main, path /, HTTPS.
URL confirmada por GitHub: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/. Las cuatro entradas HTTP 200,
D3 y recursos, nube y vista Heidelberg fueron verificadas en Chromium público.
El destino del QR es el visor real. La prueba posterior al commit final verifica
la versión QR y el PDF servido; su evidencia se registra fuera del árbol Git
en laboratorio_local/logs/f5b/ para no crear commits autorreferentes.
No se usó force push ni se modificó el repositorio original de fuentes.
Sigue pendiente aceptación escrita de TI/Visualización de la URL sustituta para
la recolección académica, si aplica; la autorización de publicación del usuario
sí fue expresa. Escaneo físico del QR pendiente.
