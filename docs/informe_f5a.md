# Informe F5-A · ajustes finales, Pages y Git local

Fecha UTC: 2026-11-27T04:19:10.675451+00:00. Alcance autorizado: preparación estática, QR reproducible y
primer commit local en repositorio nuevo; no crear remoto ni ejecutar push.
Documento académico disponible: V4, confirmado vigente previamente por el usuario.
El PDF V3 solicitado no está en el workspace; no se afirma haberlo leído.

## Resultado editorial

- Escena 1: comparación del drenaje, 78.8 % frente a 16.2 % con fosa/tanque.
- Escena 2: «3 de 61 pozos del detalle tienen lectura en 2025». El detalle mantiene 61 registros, 3 con lectura;
  el mapa regional conserva 413 y 31. No se convierten en totales municipales.
- Escena 3: «2,059.6 hm³/año de disponibilidad administrativa». Valor original R081 en CSV: 2059.634923 hm³/año,
  corte 30/12/2022, publicación 09/11/2023. No se confunde con extracción efectiva,
  recarga, profundidad, agua físicamente almacenada o suministro local.
- Volumen de extracción de aguas subterráneas (VEAS) se desarrolla antes de la
  gráfica; término administrativo y no aforo. Cobertura regional 31 de 413 visible.
- Introducción: relieve relativamente plano y contexto kárstico, sin estimar que
  toda la lluvia se infiltra ni atribuir contaminación a partir del LiDAR.
- NASA G-LiHT / OpenTopography y CC BY 4.0 junto a imagen. Heidelberg es enlace
  secundario; no se expande. Orden de 3D entre capítulos pendiente de coordinar
  con Data Visualization; no se envió mensaje ni se supone su decisión.

Los tres CSV conservan sus hashes, así como puntos.bin, metadatos y recursos
geográficos/Heidelberg. Los cambios se enumeran en cambios_f5a.csv. No hay datos
nuevos, simulados, personales, AR o malla nueva. Sin modificación de originales.

## Validación

37 pruebas aprobadas, incluidos originales, cálculos, mapa, integridad, ámbitos,
licencias, QR en memoria y protección de datos. Chromium 159.0.8154.6 ensayó
raíz, tres escenas D3, mapa, LiDAR y cenote bajo /ensayo-pages-equipo7/.
Cero errores JS, HTTP fallidos o solicitudes externas; títulos distintos y
fuentes locales. PDF carta: 4 páginas con contenido, ninguna vacía; las tres
escenas individuales ocupan una página. Etiquetas legibles y sin solapamiento;
giro/relieve y créditos conservados. Prueba móvil de las escenas sin desborde.

Evidencias: evidencias_f5a/navegador.json, pruebas.txt, PNG y PDF de revisión.
En el primer ensayo, Playwright rechazó inner_text sobre SVG; se corrigió a
text_content y se repitió. Solo se cuenta la ejecución aprobada.

## GitHub Pages

Preparado para main y /(root), .nojekyll y entrada raíz añadidos, sin Jekyll,
API privada o servidor Python de producción. CSS/JS/CSV/GeoJSON/binario se sirven
por rutas relativas bajo proyecto. No se fijó dominio ni URL hipotética.
Instrucciones en github_pages.md, basadas en documentación oficial de GitHub.
La prueba local no sustituye comprobar el despliegue real durante F5-B.

## QR preparado, pendiente de URL

Segno 1.6.6 instalado solo en entorno virtual del proyecto;
versión independiente en requirements-qr.txt. No necesita Pillow ni servicio
externo. Generador exige URL HTTPS pública confirmada directamente al visor,
HTTP 200, DNS público y hash de nube publicado coincidente. No se ejecutó para
un destino real y no hay QR definitivo. Prueba de texto técnico en memoria,
SVG negro/blanco, quiet zone de 4 módulos, tamaño 28 mm y símbolo activo ≥20 mm.
La clase CSS impresa midió 27.996 mm, superior al mínimo.
URL debajo prevista. El espacio oculto no añade una página vacía.
Proceso y controles físicos pendientes en QR.md; generación definitiva solo F5-B.

## Git y límites de esta entrega

Git propio: inicializado en main.
Este informe forma parte del entregable para el primer commit local autorizado.
Su SHA se registra al concluir en el reporte al usuario y en
laboratorio_local/logs/f5a/git_final.json, fuera del árbol versionado para evitar
autorreferencia del commit. Consultar con git rev-parse HEAD.
No se reutiliza la historia de fuentes ni se toca el .git principal protegido.
Sin remoto y sin push. Revisar status, diff, inventario y exclusiones antes de
commit; inicialización restringida a repo_publicable/.
La primera comprobación de espacios detectó CRLF en dos catálogos históricos
y un espacio final de los textos legales Outfit. .gitattributes conserva bytes
sin conversión, reconoce CRLF en CSV y exceptúa únicamente esos textos legales;
no se alteraron sus hashes para silenciar avisos. Se repite diff --cached --check
y se coteja cada blob del índice con el archivo auditado antes del commit.

F5-B debe confirmar destino y permisos, crear remoto vacío, conectar origin,
publicar main, habilitar Pages main/(root), comprobar HTTPS real, generar QR,
revalidar PDF y escanear físicamente desde celular. La aceptación de una URL
sustituta para la recolección académica por TI/Visualización sigue pendiente.
No se declara escaneo físico, dispositivo AR o sitio público ya comprobados.
