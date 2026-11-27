# Entorno de proyecto para F2

Se necesita un entorno virtual local para reutilizar los lectores de F1 y añadir:

- pyproj: interpretar los WKT que sí acompañan las capas y calcular áreas en una proyección métrica consistente.
- shapely: inspeccionar, seleccionar e intersectar geometrías reales, sin dibujar una máscara geográfica ficticia.
- playwright con Chromium local: comprobar que el visor WebGL carga puntos reales, dibuja y responde a controles en navegador.

Ubicación prevista: laboratorio_local/.venv_f2. Navegador: laboratorio_local/navegadores_f2. Sin instalación de paquetes del sistema. No son nuevos datasets. Las versiones efectivamente instaladas se fijarán para reproducibilidad.

No se autoriza ni se realiza publicación. Los datos de entrada se limitan a los archivos recuperados en F1.

La primera prueba Chromium detectó únicamente libnspr4 y libnss3/libnssutil3 ausentes. Para no instalar paquetes del sistema se recuperarán los paquetes Ubuntu como archivos y se extraerán bajo laboratorio_local/.venv_f2/runtime/. El navegador usará esa ruta mediante LD_LIBRARY_PATH solo durante la prueba; no se modifica el cargador ni bibliotecas del sistema.
