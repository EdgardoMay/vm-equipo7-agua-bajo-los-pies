"""Cierra pruebas locales de publicación y prepara commit QR; no ejecuta push."""
import csv
import json
import subprocess
import sys
from datetime import datetime,timezone
from pathlib import Path
from auditoria_f4 import REPO,sha,tabla,archivos,hallazgos
from cerrar_auditoria_f4 import rol,verificar


def guardar(p,filas,campos=None):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=campos or list(filas[0]),lineterminator='\n');w.writeheader();w.writerows(filas)


def anexo(p,marca,texto):p.write_text(p.read_text().split(marca)[0]+marca+texto)


def main():
    docs=REPO/'docs';out=docs/'evidencias_f5b';ahora=datetime.now(timezone.utc).isoformat()
    publico=json.loads((out/'publico-inicial.json').read_text());qr=json.loads((docs/'qr_lidar_confirmado.json').read_text());pdf=json.loads((out/'qr-pdf.json').read_text())
    assert publico['resultado']==pdf['resultado']=='APROBADO' and qr['url']==pdf['url_codificada']==publico['base_url']+'visor_lidar/'
    assert sha(REPO/pdf['pdf'])==pdf['pdf_sha256']
    base=json.loads((out/'estado_anterior.json').read_text())
    for r in base['archivos']:
        if r['ruta']=='visor_lidar/README.md':continue  # Se actualiza la documentación de publicación.
        if r['ruta'].startswith('visor_lidar/') or r['ruta'].startswith('booklet/datos/escena-') or r['ruta']=='booklet/graficas/escenas.js':
            assert sha(REPO/r['ruta'])==r['sha256'],r['ruta']
    destino=dict(repositorio='https://github.com/EdgardoMay/vm-equipo7-agua-bajo-los-pies',sitio=publico['base_url'],
        booklet=publico['base_url']+'booklet/',lidar=qr['url'],heidelberg_secundario=publico['base_url']+'visor_lidar/cenote.html',
        pdf=publico['base_url']+'booklet/capitulo-08.pdf',rama='main',carpeta='/',version='F5-B-QR',prueba_fisica='PENDIENTE_USUARIO')
    (docs/'destino_publicacion.json').write_text(json.dumps(destino,ensure_ascii=False,indent=2)+'\n')
    estado=dict(estado='GENERADO_PARA_URL_PUBLICA_VERIFICADA',qr_definitivo_generado=True,url_publica=qr['url'],formato='SVG',tamano_mm=qr['tamano_mm'],margen_modulos=qr['margen_modulos'],
        decodificacion_pdf='APROBADA_300_PPP',prueba_fisica='PENDIENTE_USUARIO')
    (docs/'qr_preparacion.json').write_text(json.dumps(estado,ensure_ascii=False,indent=2)+'\n')
    aviso=f'''> Estado vigente F5-B: sitio publicado en {destino['sitio']}. [Booklet]({destino['booklet']}), [LiDAR]({destino['lidar']}) y [PDF con QR]({destino['pdf']}). Las secciones de preparación anteriores describen fases históricas; ver docs/informe_publicacion_f5b.md.\n\n'''
    p=REPO/'README.md';s=p.read_text()
    if s.startswith('> Estado vigente F5-B:'):s=s.split('\n\n',1)[1]
    p.write_text(aviso+s)
    anexo(p,'\n## F5-B · publicación y QR\n',f'''
Repositorio nuevo: {destino['repositorio']}. Pages main y /(root), HTTPS real
comprobado, sin API privada o laboratorio en ejecución. QR principal de 30 mm
hacia el visor LiDAR; Heidelberg sigue secundario. PDF: booklet/capitulo-08.pdf.
Fuentes, CSV y nube sin cambios. Revisión visual histórica conservada localmente,
excluida del árbol actual mediante .gitignore; no se reescribe historia Git.
Validación vigente: src/validar_qr_pdf_f5b.py y src/comprobar_sitio_publico.py.
42 pruebas completas requieren también src/requirements-publicacion.txt en el
entorno virtual; las dependencias de pruebas no se cargan en el sitio estático.
La comprobación física del QR impreso permanece PENDIENTE hasta confirmación del usuario.
''')
    for nombre in ('booklet/README.md','visor_lidar/README.md'):
        anexo(REPO/nombre,'\n## F5-B · destino público real\n',f'''
Sitio: {destino['sitio']}
Capítulo: {destino['booklet']}
LiDAR principal: {destino['lidar']}
Heidelberg secundario: {destino['heidelberg_secundario']}
PDF carta: {destino['pdf']}
QR definitivo generado, nominal 30 × 30 mm y margen de cuatro módulos.
Decodificación automática del PDF aprobada; escaneo físico PENDIENTE_USUARIO.
Los apartados anteriores documentan la preparación histórica, no el estado actual.
''')
    anexo(REPO/'booklet/ficha.md','\n## F5-B · publicación y acceso\n',f'''
Booklet público: {destino['booklet']}
Visor LiDAR público: {destino['lidar']}
PDF carta con QR: {destino['pdf']}
El QR principal dirige al LiDAR. Heidelberg queda como enlace secundario dentro
del visor, no como escena principal o QR alternativo. Conservados créditos
NASA G-LiHT / OpenTopography y CC BY 4.0. Decodificación automática validada;
prueba física de escaneo pendiente de confirmación del usuario.
No se modifican los CSV, hallazgos, clases, encuadres ni ETL.
''')
    anexo(REPO/'booklet/datos/FUENTES.md','\n## F5-B · distribución publicada\n',f'''
URL del capítulo: {destino['booklet']}. Los tres CSV y fuentes originales
conservan sus SHA-256. QR y PDF no introducen observaciones ni indicadores.
El PDF y QR servidos se cotejan por hash con los artefactos validados localmente.
''')
    anexo(docs/'QR.md','\n## Estado F5-B vigente\n',f'''
QR definitivo: booklet/img/qr-lidar.svg. URL real: {qr['url']}
SVG y CSS nominales 30 mm; medición de impresión {pdf['tamano_impreso']['ancho_mm']:.3f}
× {pdf['tamano_impreso']['alto_mm']:.3f} mm, ≥28 mm requeridos, cuatro módulos de
margen blanco. PDF carta: booklet/capitulo-08.pdf, cuatro páginas con contenido.
QR decodificado desde rasterización del PDF a 300 ppp con zxing-cpp: destino
exacto coincidente con la URL pública. No se utilizó dirección hipotética o local.
Pendiente: impresión y escaneo físico por el usuario con datos móviles.
Los apartados F5-A anteriores son antecedentes del proceso, ya ejecutado en F5-B.
''')
    anexo(docs/'github_pages.md','\n## Configuración F5-B aplicada\n',f'''
Cuenta/propietario: EdgardoMay. Repositorio nuevo público: {destino['repositorio']}.
Pages habilitado mediante API: build_type legacy, source main, path /, HTTPS.
URL confirmada por GitHub: {destino['sitio']}. Las cuatro entradas HTTP 200,
D3 y recursos, nube y vista Heidelberg fueron verificadas en Chromium público.
El destino del QR es el visor real. La prueba posterior al commit final verifica
la versión QR y el PDF servido; su evidencia se registra fuera del árbol Git
en laboratorio_local/logs/f5b/ para no crear commits autorreferentes.
No se usó force push ni se modificó el repositorio original de fuentes.
Sigue pendiente aceptación escrita de TI/Visualización de la URL sustituta para
la recolección académica, si aplica; la autorización de publicación del usuario
sí fue expresa. Escaneo físico del QR pendiente.
''')
    anexo(docs/'reproduccion.md','\n## Verificación de publicación F5-B\n','''
Además de requirements-f2.txt y requirements-qr.txt, la suite de publicación usa
requirements-publicacion.txt (zxing-cpp y pypdfium2), instalados solo en entorno
virtual. No son dependencias web. src/validar_qr_pdf_f5b.py exporta y decodifica
el PDF, src/comprobar_sitio_publico.py valida HTTPS inicial/final y
src/cerrar_f5b.py prepara el manifiesto e inventario. La prueba pública final
se guarda fuera del repositorio para registrar el SHA desplegado sin autorreferencia.
Los PDF/PNG históricos excluidos siguen localmente. Prueba física solo se marca
aprobada cuando el usuario confirma impresión y escaneo real.
''')
    (docs/'prueba_fisica_qr.md').write_text(f'''# Prueba física del QR · PENDIENTE_USUARIO

La decodificación automática del PDF no sustituye esta prueba.

1. Descargar {destino['pdf']} e imprimir en carta, escala 100 %, sin ajustar a página.
2. Medir ambos lados: nominal 30 mm, nunca menos de 28 mm; conservar margen blanco
   completo y URL legible debajo, sin recortar ni colocar elementos sobre el QR.
3. Desactivar Wi-Fi y usar datos móviles. Escanear el QR impreso con la cámara
   o lector del celular; comprobar destino exacto: {destino['lidar']}
4. Confirmar HTTPS, nube de 39,922 puntos, mapa local, brújula y funcionamiento
   de giro/clases/restablecer. Abrir el enlace secundario de Heidelberg y verificar
   Quintana Roo/CC BY-SA 4.0, sin afirmación de contaminación medida.
5. Probar otra distancia y condición de luz, y abrir el capítulo desde su URL.
6. Comunicar fecha, celular/navegador, medidas y resultado. Hasta entonces:
   **PENDIENTE**, sin simular validación física.
''')
    # Archivo de contenido final; los manifiestos previos quedan como historia.
    manifest=[]
    for c in ('booklet','visor_lidar'):
        for p in sorted((REPO/c).rglob('*')):
            if p.is_file():manifest.append(dict(ruta=str(p.relative_to(REPO)),bytes=p.stat().st_size,sha256=sha(p)))
    guardar(docs/'manifest_f5b.csv',manifest)
    lin=tabla(docs/'linaje_datos.csv');campos=list(lin[0]);lin=[r for r in lin if not r['ejecucion_id'].startswith('F5B-')]
    for i,(entrada,salida,script,params) in enumerate([
        ('visor_lidar/puntos.bin','booklet/img/qr-lidar.svg','src/generar_qr_lidar.py','URL pública verificada, nube pública con hash coincidente; Segno QR M, 30mm, margen 4'),
        ('booklet/img/qr-lidar.svg','booklet/capitulo-08.pdf','src/validar_qr_pdf_f5b.py','Chromium carta, cuatro páginas; decodificación QR de PDF a 300 ppp')],1):
        lin.append(dict(ejecucion_id=f'F5B-{i:03}',fecha_utc=ahora,dataset_entrada='repo_publicable/'+entrada,sha256_entrada=sha(REPO/entrada),script_transformacion='repo_publicable/'+script,
            version_codigo=sha(REPO/script),parametros=params,ambiente='Entorno virtual; requirements-publicacion.txt',dataset_salida=salida,sha256_salida=sha(REPO/salida),ubicacion_salida='repo_publicable/'+salida,
            prueba_validacion='test_publicacion_f5b.py; qr-pdf.json',resultado='VALIDADA',observaciones='No cambia datos originales; escaneo físico PENDIENTE_USUARIO'))
    guardar(docs/'linaje_datos.csv',lin,campos)
    log=out/'pruebas.txt'
    if log.exists():log.write_text(log.read_text().replace(str(REPO.parent),'WORKSPACE'))
    r=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s',str(REPO/'tests'),'-v'],capture_output=True,text=True)
    log.write_text((r.stdout+r.stderr).replace(str(REPO.parent),'WORKSPACE'));assert r.returncode==0,r.stderr
    assert 'Ran 42 tests' in r.stderr
    anexo(docs/'diario_validaciones.md','\n## F5-B · publicación y QR definitivo\n',f'\n{ahora}: repositorio nuevo, push normal y Pages main/(root). Sitio público inicial aprobado; QR real y PDF carta de cuatro páginas decodificados. 42 pruebas; CSV y LiDAR intactos. Ver informe y prueba pública final externa. Escaneo físico pendiente.\n')
    (docs/'informe_publicacion_f5b.md').write_text(f'''# Publicación F5-B · El agua bajo los pies

Versión: F5-B-QR. Registro UTC: {ahora}.
Repositorio: {destino['repositorio']}
Sitio: {destino['sitio']}
Booklet: {destino['booklet']}
LiDAR principal: {destino['lidar']}
Heidelberg secundario: {destino['heidelberg_secundario']}
PDF: {destino['pdf']}
Fuente Heidelberg: https://doi.org/10.11588/heidicon/1264341.

## Git e inventario

Commit F5-A preservado: 64638896be29dcc960bd3c1eba3b24407aecf7b5.
Commit de limpieza previo al QR: {base['commit_base']}. Se necesitó un commit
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

Destino real: {qr['url']}
SVG y CSS nominales 30 × 30 mm, mínimo requerido 28 × 28 mm. Medición de
impresión Chromium: {pdf['tamano_impreso']['ancho_mm']:.3f} × {pdf['tamano_impreso']['alto_mm']:.3f} mm.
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
''')
    inv=docs/'inventario_publicacion.csv';sello=docs/'inventario_publicacion.sha256'
    filas=[dict(ruta=str(p.relative_to(REPO)),rol=rol(str(p.relative_to(REPO))),bytes=p.stat().st_size,sha256=sha(p)) for p in archivos() if p not in (inv,sello)]
    guardar(inv,filas);sello.write_text(sha(inv)+'  inventario_publicacion.csv\n');assert not hallazgos(),hallazgos();verificar()


if __name__=='__main__':main()
