# Publicación F5-B · El agua bajo los pies

Versión: F5-B-QR. Registro UTC: 2026-11-27T04:34:39.930112+00:00.
Repositorio: https://github.com/EdgardoMay/vm-equipo7-agua-bajo-los-pies
Sitio: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/
Booklet: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/booklet/
LiDAR principal: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/visor_lidar/
Heidelberg secundario: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/visor_lidar/cenote.html
PDF: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/booklet/capitulo-08.pdf
Fuente Heidelberg: https://doi.org/10.11588/heidicon/1264341.

## Git e inventario

Commit F5-A preservado: 64638896be29dcc960bd3c1eba3b24407aecf7b5.
Commit de limpieza previo al QR: 2b16881c8749c85ff2126f05bf50c8358718a72d. Se necesitó un commit
adicional para excluir del árbol actual 29 PNG/PDF de revisión (7976299 bytes)
sin borrar copias locales ni reescribir el primer commit. Crecimiento 92→176
justificado en auditoria_previa_f5b.md. Los archivos históricos siguen en Git,
sin secretos ni materiales sin licencia; no se simula que .gitignore los borre.
El PDF definitivo con QR sí se versiona; los originales y ETL no cambian.
El SHA del commit final y su coincidencia remota se registran después del push
en laboratorio_local/logs/f5b/git_final.json e informe_final_publicacion.md,
fuera del árbol versionado para evitar autorreferencia. Consultar git rev-parse HEAD.

Cuenta autenticada: EdgardoMay; permisos admin/push confirmados. Repositorio nuevo
público creado vacío. Origin configurado solo en repo_publicable. Push normal,
sin force ni modificación del repositorio original. El primer main publicado
coincidió con el commit local; la versión QR se comprueba nuevamente al finalizar.

## Pages y validación

Configuración aplicada: Deploy from a branch, main, /(root); HTTPS activado.
URL real obtenida de API Pages, no inferida. Antes de QR: cuatro entradas HTTP 200,
D3 7.9.0, mapa regional/detalle, GeoJSON y CSV correctos, WebGL sin error,
39,922 puntos dibujados con hash público/local coincidente, clases/giro y
Heidelberg secundarios verificados. Cero solicitudes externas a otros orígenes
durante la visualización. Evidencia: evidencias_f5b/publico-inicial.json.
Después del commit QR se verifica el sitio, SVG/config y PDF públicos contra
los hashes locales. Esa prueba final se registra fuera del árbol Git.

42 pruebas automatizadas aprobadas, incluidos los originales, trazabilidad,
privacidad, integridad, límites metodológicos, representación y QR real.
Los tres CSV conservan sus hashes; mismo LiDAR real, sin nuevos indicadores,
simulaciones, AR, malla o atribuciones de contaminación. Licencias existentes
conservadas: INEGI, CONAGUA, NASA/Britton/OpenTopography y Heidelberg.

## QR y PDF

Destino real: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/visor_lidar/
SVG y CSS nominales 30 × 30 mm, mínimo requerido 28 × 28 mm. Medición de
impresión Chromium: 29.997 × 29.997 mm.
Cuatro módulos de margen blanco, corrección M y URL legible debajo. QR junto
a la captura LiDAR, con crédito NASA G-LiHT / OpenTopography, CC BY 4.0.
Heidelberg no se convierte en QR principal ni escena adicional.

PDF definitivo: booklet/capitulo-08.pdf, cuatro páginas carta 612×792 pt,
todas con contenido, ninguna vacía. QR decodificado desde la página 1 rasterizada
a 300 ppp mediante zxing-cpp; texto idéntico a la URL pública. El PDF servido
se compara por SHA-256 con este archivo decodificado.
Evidencia: evidencias_f5b/qr-pdf.json y qr_lidar_confirmado.json.
Dependencias nuevas solo de validación local: pypdfium2 y zxing-cpp; versiones
en requirements-publicacion.txt. No son dependencias del sitio web.

## Pendientes reales

Prueba física del QR impreso: **PENDIENTE_USUARIO**, hasta confirmación expresa.
Instrucciones en prueba_fisica_qr.md: imprimir al 100 %, medir, usar datos móviles,
escanear y confirmar URL y funcionamiento. Una lectura automática no prueba cámara,
impresora, papel o red móvil reales. No se declara completada esa prueba.
Queda por coordinar la secuencia 3D del booklet integrado y confirmar aceptación
por TI/Visualización de la URL sustituta para la recolección, si corresponde.
