# Preparación Git · comandos propuestos, no ejecutados

F4 no inicializa Git, no crea remotos ni publica. No modificar el `.git` protegido
del workspace. Ejecutar cualquier inicialización exclusivamente dentro de
`repo_publicable/`, después de revisar esta auditoría y recibir autorización.

## Condiciones previas

1. Comunicar la alternativa F16-10 y recibir su aceptación editorial.
2. Confirmar por escrito propietario, permisos y destino. La entrega académica
   exige `booklet/` en `main` del repositorio oficial; una URL sustituta requiere
   aceptación de TI y Data Visualization Team.
3. Para un repositorio limpio separado, usar un remoto nuevo, vacío y autorizado.
   No apuntarlo al historial existente del repositorio de fuentes para empujar
   este historial independiente sobre su `main`.
4. Revisar inventario, hashes, licencias y exclusiones; preservar el laboratorio
   y su respaldo fuera del repositorio. Ningún original se agrega al commit.

## Inicialización local del nuevo repositorio

Comandos para una futura sesión autorizada, desde el workspace:

```sh
cd repo_publicable
test ! -e .git
git init --initial-branch=main
git status --short
git branch --show-current
git remote -v
git check-ignore -v laboratorio_local/raw/datos.csv .venv/lib/mod.py nube.laz
git check-ignore visor_lidar/puntos.bin
```

El último comando debe terminar con código 1, sin salida: el binario pequeño
permitido no debe estar ignorado. Si cualquier resultado contradice la auditoría,
detenerse y revisar. Verificar también que la identidad de autor Git sea correcta;
no configurar correos personales ni credenciales en archivos versionados.

```sh
python3 -B -m unittest discover -s tests -p test_publicacion_f4.py -v
python3 -B src/cerrar_auditoria_f4.py --verificar
git add --dry-run .
git add .
git diff --cached --check
git diff --cached --stat
git diff --cached --name-only
git status --short
```

Revisar el índice real: `.gitignore` no retira archivos que ya estuvieran
rastreados. Confirmar que coincide con el inventario y que no contiene raw,
entornos, cachés ni credenciales. No continuar ante diferencias no explicadas.

```sh
git commit -m "Prepara booklet del Equipo 7 y visor LiDAR con trazabilidad"
```

## Publicación futura, solo con autorización específica

El remoto debe existir y ser el destino aceptado. Sustituir el ejemplo; no
incluir tokens ni contraseñas en la URL. Estos comandos **no se ejecutaron**:

```sh
URL_DESTINO_ACEPTADO='https://github.com/ORGANIZACION/REPOSITORIO_NUEVO.git'
git ls-remote "$URL_DESTINO_ACEPTADO"
git remote add origin "$URL_DESTINO_ACEPTADO"
git remote -v
git push --dry-run origin main
git push -u origin main
git status --short
git rev-parse HEAD
git ls-remote origin refs/heads/main
```

Si el remoto contiene historia previa, detenerse: no forzar ni reemplazarla.
Después del push autorizado, comparar SHA local/remoto, comprobar la ruta pública
`booklet/` y habilitar/revisar el alojamiento web autorizado. Un enlace al archivo
HTML en github.com no equivale al visor servido como sitio estático. Comprobar
las tres escenas y el visor por HTTP público antes de crear QR o enviar la URL.

Si se mantiene el repositorio oficial como destino, acordar con su propietario
una rama/PR basada en su historia existente y replicar el `booklet/` validado,
con sus licencias. No empujar el historial limpio sobre el `main` original.
El enlace al equipo integrador se envía únicamente con instrucciones explícitas.
