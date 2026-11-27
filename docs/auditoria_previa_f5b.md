# Auditoría previa F5-B

Se confirmó main, árbol limpio y HEAD 64638896be29dcc960bd3c1eba3b24407aecf7b5.
37 pruebas aprobadas, hashes de los tres CSV y nube íntegros, escaneo sin hallazgos.
Cuenta autenticada por conector y CLI: EdgardoMay. Repositorio nuevo público vacío
creado por autorización: https://github.com/EdgardoMay/vm-equipo7-agua-bajo-los-pies.

## Inventario y crecimiento

F4: 92 archivos. F4.6: 116 (+24 por contexto local, vista Heidelberg, capturas y
validación). Revisión editorial: 146 (+30 por mapa real, fuentes, retroalimentación
y pruebas). F5-A: 176 (+30 por Pages, QR reproducible, atributos Git y evidencias).
No se incorporaron los originales pesados del laboratorio. Máximo: 768739 bytes;
total F5-A: 12725854 bytes. Los archivos son código, datos derivados autorizados,
recursos/licencias y documentación; referencias a simulados documentan su exclusión,
no contienen observaciones ficticias. Coordenadas de pozos generalizadas sin nombres
ni IDs oficiales. Los titulares y permisos están en licencias_publicacion.md.

F5-B excluye 29 PNG/PDF de revisión, 7976299 bytes, conservando cada archivo local
con SHA-256 en exclusiones_publicacion_f5b.csv y manteniendo evidencias JSON/texto.
El PDF final con QR se publicará por separado en booklet/. No se borraron originales
ni evidencias locales. El primer commit ya contiene esas revisiones históricas:
.gitignore y git rm --cached no las eliminan del historial. No son datos sensibles
ni archivos sobre el límite de GitHub; no se reescribe ese historial autorizado.

Esta limpieza requiere un commit adicional anterior al commit final QR para
publicar un árbol actual reducido sin alterar el commit F5-A confirmado. Los CSV,
la ETL y el LiDAR no cambian. No se anuncia Pages ni QR como completados aquí.
