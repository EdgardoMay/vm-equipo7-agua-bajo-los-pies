# Relieve LiDAR real · créditos y transformaciones

Identificador: LIDAR_OT_L1S446. DOI: https://doi.org/10.5069/G9TH8JX9.
Captura: abril–mayo 2013, NASA G-LiHT AMIGA-Carb. Reprocesamiento: Britton 2026;
publicación 2026-11-04. NASA/OpenTopography son una sola campaña.
Cobertura: una tesela parcial al sur de Mérida, aproximadamente 413 × 401 m;
no cobertura continua de Yucatán ni modelo de un cenote identificado.
CRS: EPSG:32616 + EPSG:5773, metros; WGS84 UTM16N y referencia vertical EGM96.
LAS 1.4, formato de punto 6 en LAZ; clases 2 y 8. No se generó geometría.
399,212 puntos originales; 39,922 usados.
Selección determinística: índices 0,10,20… del orden original, sin aleatoriedad.
Se resta un origen común y se convierte XYZ a float32. Error máximo de conversión:
0.000014648 m; cada punto se coteja con su original.
Origen absoluto y WKT completos se conservan en el informe privado F2 del laboratorio.
Recurso web: visor_lidar/puntos.bin, 638,752 bytes, SHA-256 cbb522debb1bcefb87dffd514fd337300bedd06adab817146f5dfbd519c0576b.

Licencia de datos y adaptación: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Crédito: Britton (2026), NASA Goddard G-LiHT, OpenTopography; apoyo UC_BearcatAI_2025. Captura de pantalla: Equipo 7, visor WebGL propio,
Chromium/SwiftShader, exageración vertical 1×, todos los puntos seleccionados.
PNG SHA-256: ffb459607d45367870bce2787371ddf511ceb33bac1c335991d307ca83bcb7c4.
La captura se genera con src/validar_booklet_f3.py a partir de los puntos reales.
El LiDAR aéreo muestra superficie, no cuevas, profundidad ni calidad del acuífero.
No se crea QR porque aún no existe URL pública funcional.

Heidelberg Hells Bells es una fuente independiente de Quintana Roo y requiere
seguir su licencia CC BY-SA 4.0. INEGI requiere comprobar origen LiDAR de cada
producto antes de contar una tercera captura; no se integraron modelos nuevos.
