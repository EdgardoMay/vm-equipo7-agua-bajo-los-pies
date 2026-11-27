# Licencias y atribuciones revisadas para F4

Se cotejaron los archivos y evidencias ya recuperados en F1/F3. F4 no descargó
fuentes ni renovó las consultas: las fechas son las registradas en el catálogo.
No se declara una licencia universal para materiales con titulares distintos.

| Recurso incluido | Titular/origen | Condición documentada | Aplicación en la entrega |
|---|---|---|---|
| Censo 2020, R076 | INEGI | Términos de Libre Uso con atribución | Agregaciones y porcentajes, fuente y periodo visibles |
| Carta F16-10 serie V, R161 | INEGI | Términos de Libre Uso con atribución | Áreas derivadas y método; no se publica el ZIP original |
| Red R082 y balance R081 | CONAGUA, conjunto aguas_subterraneas | CC BY 4.0 según ficha oficial/API revisada en F3 | Identificación y agregación declaradas; ubicaciones generalizadas autorizadas, sin coordenadas exactas ni IDs |
| puntos.bin y captura LiDAR | Britton/NASA Goddard/OpenTopography | CC BY 4.0; crédito y financiación | Reducción y traslación declaradas en metadatos, README y CREDITOS.md |
| D3 7.9.0 | Mike Bostock y contribuidores | ISC, texto original incluido | booklet/assets/D3-LICENSE.txt |
| Outfit | Autores de Outfit identificados en OFL | SIL Open Font License 1.1, texto original incluido | Fuente original sin modificar; booklet/assets/Outfit-OFL.txt |

Referencias y evidencia:

- [Términos INEGI](https://www.inegi.org.mx/inegi/terminos.html);
  PDF examinado en F1, URL y SHA en el catálogo de recuperaciones.
- [Conjunto CONAGUA](https://www.datos.gob.mx/es/dataset/aguas_subterraneas) y
  [API de metadatos](https://www.datos.gob.mx/api/3/action/package_show?id=aguas_subterraneas).
  El JSON preservado declara CC-BY-4.0 e incluye las URL exactas de R081/R082.
  Su SHA original figura en catálogo y evidencia pública de licencia F4.
  La ficha actual de F3 no sustituye los bytes históricos de los ZIP de F1.
- [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- [LiDAR, DOI 10.5069/G9TH8JX9](https://doi.org/10.5069/G9TH8JX9).
  Crédito: Britton (2026), NASA Goddard G-LiHT, OpenTopography;
  apoyo UC_BearcatAI_2025. Captura abril–mayo de 2013, reprocesada en 2026.
  NASA/OpenTopography cuentan como una sola captura.
- URLs, versiones y hashes de D3/Outfit en dependencias_publicacion.csv.
  Los textos legales y nombres originales se conservan en su idioma; la
  documentación operativa y las interfaces están en español.

## Material excluido y pendientes

R083/SINA conserva licencia específica PENDIENTE: no se publica su JSON ni sus
13 filas RHA en el CSV final. Las menciones históricas en informes F1/F2 no son
observaciones nuevas ni una aprobación para redistribuir aquel original.

Hells Bells pertenece a Quintana Roo, CC BY-SA 4.0; su malla no está incluida
ni convertida. Los nombres y enlaces del catálogo no implican permiso para
redistribuir todos los recursos catalogados. INEGI MDT fotogramétrico no se
presenta como nube LiDAR y tampoco está incluido como archivo bruto.

No se ha elegido una licencia general para el código y la narrativa propios:
corresponde a sus titulares decidirla antes de anunciar una licencia de software
libre. Esta ausencia no cambia las licencias de los componentes de terceros.
La autoría y permisos sobre contribuciones propias deben confirmarse al aprobar
la publicación; no se inventó una autorización ni una licencia del equipo.

El escaneo automático no sustituye revisión jurídica ni garantiza detectar
todo dato personal. No se incluyen observaciones individuales de personas ni
ubicaciones de pozos. Nombres de autores institucionales y créditos legítimos
se conservan por atribución.

## Ampliación F4.6

Se incorpora la vista PNG Hells Bells, no la malla. Fuente R022 y autores de
Heidelberg; CC BY-SA 4.0, incluida su adaptación documental/captura. Se declara
Quintana Roo y se preserva PNG sin cambios. Créditos en booklet/img/CREDITOS_F46.md.

Se incorpora un contorno generalizado INEGI/geoBoundaries 2020, CC BY 3.0 IGO,
https://creativecommons.org/licenses/by/3.0/igo/. Distribución fijada a snapshot
1c423398df24ddf6e730b116567d2181c9782778d0459c3f3b76ca2f9f12b6bc.
La selección de Yucatán y SVG derivados no sustituyen cartografía oficial de detalle.
Las imágenes compuestas deben conservar los créditos de todos sus componentes;
no se aplica una licencia general a todo el repositorio.

## Revisión editorial del mapa de registros

El nuevo mapa deriva de la red oficial pública R082, CC BY 4.0. La petición actual
autoriza representación cartográfica; se publica solo redondeo a 0.01 grados,
sin nombres, identificadores oficiales, profundidades o localización de predios.
Esto sustituye la decisión interna anterior de omitir toda coordenada del booklet;
no modifica la licencia CONAGUA ni elimina restricciones sobre datos sensibles.
El contexto urbano usa INEGI serie V; contornos de tres estados, INEGI/geoBoundaries,
CC BY 3.0 IGO, misma distribución ya auditada. No hay nuevas fuentes descargadas.
