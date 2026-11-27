# Acto 4 · El agua bajo los pies

Equipo 7 · Gustavo y Edgardo · Proyecto: El agua en la península.
Narrativa común: ¿para quién está creciendo Mérida?

## Pregunta principal

¿Qué infraestructura sanitaria y qué información del subsuelo acompañan el crecimiento de Mérida?

## Entrada

Mérida crece sobre un sistema de agua que no vemos desde la banqueta. El Censo
permite distinguir el drenaje conectado a la red del que termina en una fosa;
la cartografía describe un ámbito regional y la red piezométrica revela qué
parte de sus pozos tiene registro. Leídas juntas, estas fuentes muestran
infraestructura y huecos de información, sin demostrar una relación causal.

## La historia en diez segundos

| Cifra comprobada | Qué significa | Unidad, territorio y periodo | Fuente |
|---|---|---|---|
| 78.81% | Viviendas con fosa o tanque séptico | Porcentaje de viviendas de Yucatán, 2020 | R076 · INEGI Censo |
| 1.11% | Clase original zona urbana (ZU) | Porcentaje de la carta F16-10, serie V, 2010-2011; no ciudad ni municipio | R161 · INEGI USV |
| 7.51% | Pozos con lectura disponible | 31 de 413 pozos identificados en la red del acuífero 3105, 2025 | R082 · CONAGUA |

## Tres escenas

1. **Destino del drenaje.** México y Yucatán, Censo 2020: red pública, fosa o tanque
   séptico, sin drenaje y otros/no especificado. Las etiquetas muestran porcentajes
   calculados sobre viviendas totales, conservando las categorías originales.
2. **Cobertura territorial cartografiada.** Comparación de ZU y AH en la carta
   F16-10, serie V, con sus km² y proporciones. Se sustituye la comparación histórica
   I–V: no hay CRS específicos completos, homologación temporal ni máscara urbana
   que permitan defender ese crecimiento. Este cambio requiere comunicación al
   Data Visualization Team antes de integrar el capítulo. No se ha enviado mensaje.
3. **La red observada es parcial.** Pozos con lectura y sin lectura en el último
   año, evolución de cobertura anual y balance administrativo del 3105. Se separan
   cobertura de la red y volúmenes del balance. No se presenta profundidad absoluta
   ni presión de la RHA XII como indicador del acuífero.

## Interpretación

Una fosa cuenta como drenaje censal, pero no equivale a conexión a red pública ni
demuestra tratamiento efectivo. La carta territorial tiene una extensión mayor
que la ciudad: sus proporciones no miden expansión de Mérida. La red contiene
413 pozos identificados, pero solo 31 tienen lectura en 2025; no se
puede atribuir a todos los pozos el comportamiento de esa muestra.

## Lo que estos datos no dicen

- No se estima crecimiento urbano histórico, detalle por AGEB ni por colonia.
- No se infiere contaminación, disponibilidad local o causalidad a partir de fosas.
- Sin diccionario primario completo, la profundidad absoluta queda excluida.
- Una ausencia de registro no prueba que un pozo esté seco; cambios de cobertura
  no prueban descenso del nivel.
- El balance tiene corte 30/12/2022 y publicación 09/11/2023; no es un aforo directo
  ni mide agua accesible en cada localidad.
- La serie de presión SINA/RHA se conserva solo en el laboratorio: no se confirmó
  una licencia específica de esa distribución. El CSV final contiene solo 3105.
- Las fechas de las tres fuentes no coinciden: no se construye causalidad temporal.
- El LiDAR aéreo muestra relieve superficial; no demuestra cuevas ni profundidades.

## Puente al siguiente capítulo

Si el agua bajo los pies forma parte de nuestra salud, la siguiente pregunta es:
¿qué tan lejos queda quien puede cuidarnos?

## Fuentes y alcance de entrega

Ver datos/FUENTES.md para URL originales, periodos, licencias, hashes y métodos.
Las cifras se generan automáticamente desde los CSV mediante src/preparar_f3.py.
Entrega del equipo: 27/11/2026, 23:59, America/Mexico_City. Falta publicar con
autorización en el destino aceptado y comunicar la alternativa de la escena 2.
