# QR principal del LiDAR · preparado, sin destino público todavía

Estado F5-A: proceso implementado y probado; **QR definitivo no generado**.
No existe URL pública confirmada, ni qr-lidar.svg ni qr-config.js. El espacio
del QR en el capítulo permanece oculto y no añade una página vacía.

## Requisitos de salida

- Destino directo: URL HTTPS real y estable que termine en `/visor_lidar/`.
- SVG vectorial negro sobre fondo blanco, corrección de errores M.
- Tamaño impreso: **28 × 28 mm** incluyendo margen, superior al mínimo de 20 mm.
  El símbolo activo también mide al menos 20 mm; CSS impide reducirlo.
- Margen blanco: **cuatro módulos por lado**, incluido en el archivo SVG.
- URL real visible debajo, con corte de línea si es larga y texto de 9 pt.
- Imagen LiDAR con NASA G-LiHT / OpenTopography y CC BY 4.0 junto a ella.
- Hells Bells no es el destino del QR principal; conserva enlace secundario.

Segno 1.6.6 se instaló únicamente en el entorno virtual local, sin paquetes del
sistema ni dependencias transitivas nuevas. Versión en src/requirements-qr.txt.
El sitio estático no carga esa biblioteca ni necesita Python en producción.
En otra máquina se prepara con pip dentro de un entorno virtual, usando ese archivo.

## Ejecución reservada a F5-B

Después de confirmar Pages y obtener autorización F5-B, establecer en la terminal
`URL_PUBLICA_CONFIRMADA` con la URL real del visor copiada de Pages. No se
proporciona un valor hipotético en el producto. Desde el workspace:

```sh
laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/generar_qr_lidar.py --url "$URL_PUBLICA_CONFIRMADA" --confirmar-publicacion
```

El generador rechaza direcciones locales, privadas, ejemplos, credenciales y
destinos distintos del visor. Requiere DNS público, HTTP 200 sin redirección y
comprueba que metadatos y nube publicados coincidan por SHA-256 con los validados.
No usa servicios externos de generación de QR ni acortadores.

Escribe booklet/img/qr-lidar.svg, assets/qr-config.js, inserta su carga en index.html
y registra docs/qr_lidar_confirmado.json. El renderizador común integra la misma
figura y URL en web e impresión. Rechaza sobreescribir un QR existente sin revisión.
Luego deben actualizarse el manifiesto F5-B, pruebas, PDF y commit autorizado:
los verificadores F5-A detectarán el cambio, no lo aceptarán silenciosamente.

## Pruebas ya realizadas y pendientes

F5-A prueba el codificador con texto técnico **en memoria**, sin guardar un QR ni
codificar una URL hipotética. Verifica SVG, fondo blanco, margen y dimensiones.
Chromium mide la clase CSS impresa en aproximadamente 28 mm; no hay QR falso
en el PDF de revisión. No se ha realizado lectura de un QR público ni prueba física.

F5-B: imprimir a 100 %, medir con regla ambas dimensiones y margen blanco;
escanear desde celular real, comprobar URL HTTPS exacta, carga WebGL, movimiento,
mapa de contexto, enlace secundario y retorno al capítulo. Probar en más de una
condición de luz/distancia. No declarar esos controles aprobados ahora.

Referencias: [DENSO WAVE, margen de cuatro módulos](https://www.qrcode.com/en/howto/code.html/index.html)
y [documentación de Segno](https://segno.readthedocs.io/en/latest/).

## Estado F5-B vigente

QR definitivo: booklet/img/qr-lidar.svg. URL real: https://edgardomay.github.io/vm-equipo7-agua-bajo-los-pies/visor_lidar/
SVG y CSS nominales 30 mm; medición de impresión 29.997
× 29.997 mm, ≥28 mm requeridos, cuatro módulos de
margen blanco. PDF carta: booklet/capitulo-08.pdf, cuatro páginas con contenido.
QR decodificado desde rasterización del PDF a 300 ppp con zxing-cpp: destino
exacto coincidente con la URL pública. No se utilizó dirección hipotética o local.
Pendiente: impresión y escaneo físico por el usuario con datos móviles.
Los apartados F5-A anteriores son antecedentes del proceso, ya ejecutado en F5-B.
