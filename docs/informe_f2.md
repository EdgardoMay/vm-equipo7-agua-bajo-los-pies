# Resultado F2 · 26 de noviembre de 2026

Se aplicó el alcance F2 autorizado por el usuario (ETL y prueba LiDAR); las
gráficas completas D3 son F3 en esta secuencia. Se releyeron instrucciones y
evidencia F1; sigue vigente V4 por confirmación anterior. Plan_Booklet_V3.pdf
no está disponible. No se modificaron raw, .git ni el repositorio remoto.

| Producto | Estado | Filas/puntos | Límite |
|---|---|---:|---|
| escena_1 | lista | 12 |  |
| escena_2 | condicionada | 17 | No permite titular crecimiento urbano de Mérida; serie histórica bloqueada |
| escena_3 | condicionada | 78 | Profundidad absoluta fuera del CSV booklet hasta diccionario; licencia CONAGUA pendiente de revisión final |
| lidar | verificada_local | 39922 |  |


La escena 1 está lista. La serie de crecimiento I–V está bloqueada; se entrega
una alternativa transversal real V para carta F16-10, no crecimiento de Mérida.
La escena 3 reconstruye 3105 y permite cobertura, balance y contexto RHA;
profundidad absoluta sigue solo en laboratorio por falta de diccionario.

El filtro exacto produce 413 pozos.
En el último año de edición, 2025, hay 31 lecturas y 382 ausencias. La cobertura anual no implica tendencia
del nivel. Las medianas están calculadas sin imputación, pero no se promueven
a cifra de ficha mientras falte unidad/referencia vertical de la variable.

## Pruebas y reproducibilidad

La evidencia de tests se conserva en laboratorio_local/logs/f2/pruebas_datos.txt.
Incluye hashes de los 50 raw de F1, fuente original y fórmulas independientes,
sumas de territorios, duplicados, restricciones de ámbito, concordancia de
presión, identidad del balance y correspondencia de TODOS los puntos reducidos.
La segunda ejecución compara hashes de productos para verificar determinismo.
El resultado de navegador se conserva en prueba_visor.json, junto a capturas.
Resultado del navegador: APROBADO.

La primera ejecución de unittest falló por una variable de clase llamada run
que ocultaba el método del framework; se corrigió a manifiesto y se repitieron
los tests. Chromium necesitó bibliotecas NSS/NSPR: se extrajeron localmente,
sin instalar paquetes del sistema. Un índice Ubuntu obsoleto devolvió 404;
se recuperó la versión base disponible. Ningún intento fallido se contó
como una prueba aprobada.

## Archivos y ejecución

CSV finales de selección documentada en booklet/datos/; explicación y URLs en
booklet/datos/FUENTES.md. Scripts en src/, tests en tests/, dependencias fijadas
en src/requirements-f2.txt. Logs, copias F1 del catálogo/linaje, geometrías
intermedias, 413 pozos corregidos y profundidad condicionada permanecen en
laboratorio_local/. No se descargaron datasets nuevos.

    laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/ejecutar_f2.py
    laboratorio_local/.venv_f2/bin/python -B -m unittest discover -s repo_publicable/tests -v

Para abrir el visor, desde la raíz:

    python3 -m http.server 8000 --bind 127.0.0.1 --directory repo_publicable/visor_lidar

Visitar http://127.0.0.1:8000/ y detener el servidor con Ctrl+C al terminar.
El visor no depende de CDN ni necesita nuevos datos. No abrir mediante file://.
La prueba automatizada arranca y cierra su propio servidor local.

## Preparación de F3

Usar escena 1 para ficha/D3. Decidir entre la alternativa transversal de escena 2
y resolver CRS, homologación y máscara oficial para restaurar la pregunta de
crecimiento. Para profundidad del acuífero, obtener diccionario primario; no
convertir una mediana condicionada en cifra definitiva. Revisar licencia CONAGUA
antes de publicación externa. El balance y la presión llevan años/ámbitos
separados y no deben mezclarse en un eje.

Mantener pendiente la tercera familia LiDAR/3D con geometría abierta:
NASA/OpenTopography son un levantamiento; INEGI es fotogrametría independiente;
Heidelberg tiene licencia y acceso confirmados, pero la malla grande sigue
sin descargar. No se implementó AR.

Falta autorización de publicación en main oficial o aceptación escrita de URL
sustituta por TI/Visualización, respaldo externo del laboratorio y, en F3,
ficha final, escenas D3 y comprobación HTTP de entrega. No se hizo push, git init,
registro de sitio ni remoto nuevo. F2 termina aquí.
