"""Cierre documentado F4.6; conserva la entrega estadística y actualiza inventario."""
import csv
import json
from datetime import datetime,timezone
from pathlib import Path
import subprocess
import sys
from auditoria_f4 import REPO,archivos,sha,tabla,hallazgos
from estado_f46 import verificar_fases,CAMBIOS_F3_PERMITIDOS
from cerrar_auditoria_f4 import rol


def escribir_csv(path,filas,campos=None):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=campos or list(filas[0]),lineterminator='\n');w.writeheader();w.writerows(filas)


def anexar(path,marca,texto):
    anterior=path.read_text().split(marca)[0]
    path.write_text(anterior+marca+texto,encoding='utf-8')


def main():
    docs=REPO/'docs';evi=docs/'evidencias_f46'
    qa=json.loads((evi/'navegador.json').read_text())
    assert qa['resultado']=='APROBADO'
    for c in qa['capturas']:assert sha(REPO/c['ruta'])==c['sha256']
    contexto=json.loads((REPO/'visor_lidar/recursos/FUENTES_CONTEXTO.json').read_text())
    anterior=json.loads((evi/'estado_anterior.json').read_text())['archivos']
    # Se conserva todo el booklet preexistente, no solo los CSV y las escenas.
    protegidos=[r for r in anterior if r['ruta'].startswith('booklet/')]
    for r in protegidos:assert sha(REPO/r['ruta'])==r['sha256'],r['ruta']
    ahora=datetime.now(timezone.utc).isoformat()
    (REPO/'booklet/img/CREDITOS_F46.md').write_text('''# Capturas complementarias F4.6

Estas imágenes son opcionales. No sustituyen las tres escenas D3 ni se insertaron
en el capítulo congelado. Para usarlas, conservar siempre los pies de figura.

## lidar-contexto-f46.png

Captura auténtica del visor WebGL y del panel cartográfico local. Nube real:
399,212 observaciones originales, 39,922 seleccionadas determinísticamente cada
décimo punto. Captura NASA G-LiHT abril–mayo de 2013; reprocesamiento Britton 2026.
Exageración vertical de la captura: 1×. Se conservan sin cambios puntos.bin y
metadatos.json. Crédito de datos: Britton / NASA Goddard G-LiHT / OpenTopography,
UC_BearcatAI_2025. LiDAR y adaptación de puntos: CC BY 4.0.

Mapa: contorno INEGI 2020 distribuido por HDX/geoBoundaries, MEX-ADM1-31927357,
CC BY 3.0 IGO. Solo se seleccionó Yucatán de la distribución generalizada.
El círculo es un localizador ampliado; el detalle es la envolvente UTM real,
no una huella de cueva ni límite urbano. CRS del LiDAR EPSG:32616 + EPSG:5773;
envolvente transformada a OGC:CRS84 para el mapa. Las coordenadas corresponden a
una tesela pública, no a pozos ni observaciones personales.

Pie sugerido: «Superficie LiDAR real al sur de Mérida y su localización en
Yucatán. No muestra cuevas ni calidad del agua. NASA G-LiHT/Britton/OpenTopography,
CC BY 4.0; contorno INEGI/geoBoundaries 2020, CC BY 3.0 IGO. Captura: Equipo 7».
Conservar ambas atribuciones/licencias al reutilizar la imagen compuesta.

## cenote-vulnerabilidad-f46.png

Captura auténtica de una página documental: contiene la vista PNG original del
modelo Hells Bells de Heidelberg y un esquema conceptual del equipo. No es un
visor local de malla ni una reconstrucción de la geometría realizada por el equipo.
El modelo es del cenote El Zapote, **Quintana Roo**, no Mérida ni estado de Yucatán.

Fuente: Universidad de Heidelberg, DOI https://doi.org/10.11588/heidicon/1264341.
Autores según registro: Simon Michael Ritter, Christian Seitz, Winniwarter Lukas
(grafía registrada), Bernhard Höfle, Jerónimo Avilés Olguín y Wolfgang Stinnesbeck.
Licencia de la vista y de la adaptación documental al redistribuir: **CC BY-SA 4.0**,
https://creativecommons.org/licenses/by-sa/4.0/. No implica licencia global del repo.
Cambios: composición de página y anotación conceptual; PNG fuente sin modificar.
No se descargó, convirtió ni validó una malla GLB/NXZ/PLY.

Pie sugerido: «Hells Bells, El Zapote, Quintana Roo: vista del modelo de la
Universidad de Heidelberg, Ritter y colaboradores, DOI 10.11588/heidicon/1264341,
CC BY-SA 4.0. Esquema conceptual; no representa una medición directa de
contaminación en este cenote. Composición documental: Equipo 7».

Referencia conceptual regional: CONAGUA/DOF,
https://sidof.segob.gob.mx/notas/docFuente/5312870. No prueba contaminación en
El Zapote, conexión con una fosa particular ni dirección o velocidad de flujo.

## Reproducción y QR

Generación de recursos: src/preparar_contexto_f46.py, con fuentes originales
preservadas en laboratorio. Captura: src/probar_visor_f46.py, Chromium local,
sin solicitudes externas y sin generación artificial de geometrías o imágenes.
Hashes y pruebas: docs/evidencias_f46/navegador.json y manifest_visor_f46.csv.
No se crea QR mientras no exista una URL pública HTTPS funcional y autorizada.
''',encoding='utf-8')
    anexar(REPO/'visor_lidar/README.md','\n## F4.6 · contexto y cenote\n','''
El visor tiene dos módulos enlazados: index.html (LiDAR real) y cenote.html
(vista auténtica del modelo Hells Bells con esquema conceptual). Ambos funcionan
sin solicitudes externas, incluso sirviendo únicamente esta carpeta. Outfit
y su licencia OFL están incluidos en recursos/ para mantener esa autonomía.

El mapa SVG/GeoJSON local muestra Yucatán, una referencia de la zona sur de
Mérida y la envolvente calculada del LAZ. No se inventó una coordenada de centro
urbano ni se ubicó El Zapote sobre este mapa. La flecha del visor sigue el
norte de cuadrícula según el giro; el mapa regional tiene norte geográfico.
La proyección equirectangular del mapa es de localización, no para medir áreas.

Hells Bells: El Zapote, Quintana Roo; Universidad de Heidelberg; CC BY-SA 4.0.
La imagen es la vista original ya validada. Malla interactiva, conversión a GLB
y AR permanecen pendientes; el módulo no se presenta como una malla cargada.
La explicación trata vulnerabilidad potencial, sin atribuir contaminación medida.

Recursos y procedencia: recursos/FUENTES_CONTEXTO.json. Capturas complementarias
en booklet/img/lidar-contexto-f46.png y cenote-vulnerabilidad-f46.png; sus créditos
y pies de figura están en booklet/img/CREDITOS_F46.md. No se genera QR a localhost.
Informe vigente: docs/informe_f46.md. Los informes F2/F3/F4 se conservan como historia.
''')
    anexar(REPO/'README.md','\n## Ampliación F4.6\n','''
El visor añade un mapa local y un módulo documental de Hells Bells en
`/visor_lidar/cenote.html`. La vista de Heidelberg es una captura auténtica:
la malla interactiva no está integrada. Quintana Roo, CC BY-SA 4.0; explicación
de vulnerabilidad, sin afirmar contaminación medida. Los CSV y las escenas D3
permanecen intactos. Ver [informe F4.6](docs/informe_f46.md) y
[créditos de capturas](booklet/img/CREDITOS_F46.md).

F4 es una auditoría histórica. El inventario de publicación se actualiza en F4.6;
el manifiesto F3 se conserva y se documentan cuatro archivos del visor autorizados
para cambiar. La validación vigente es `cerrar_auditoria_f4.py --verificar` más
la suite completa (26 pruebas). No ejecutar el generador del cierre F4 histórico
sobre este paquete ampliado; usar `src/cerrar_f46.py` para regenerar su documentación.
''')
    anexar(docs/'licencias_publicacion.md','\n## Ampliación F4.6\n','''
Se incorpora la vista PNG Hells Bells, no la malla. Fuente R022 y autores de
Heidelberg; CC BY-SA 4.0, incluida su adaptación documental/captura. Se declara
Quintana Roo y se preserva PNG sin cambios. Créditos en booklet/img/CREDITOS_F46.md.

Se incorpora un contorno generalizado INEGI/geoBoundaries 2020, CC BY 3.0 IGO,
https://creativecommons.org/licenses/by/3.0/igo/. Distribución fijada a snapshot
1c423398df24ddf6e730b116567d2181c9782778d0459c3f3b76ca2f9f12b6bc.
La selección de Yucatán y SVG derivados no sustituyen cartografía oficial de detalle.
Las imágenes compuestas deben conservar los créditos de todos sus componentes;
no se aplica una licencia general a todo el repositorio.
''')
    anexar(docs/'reproduccion.md','\n## Reproducción de la ampliación F4.6\n','''
Los archivos finales de recursos/ permiten abrir ambos módulos sin laboratorio.
Para regenerarlos, con el entorno F2 y el GeoJSON original F4.6 ya disponible:

```sh
laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/preparar_contexto_f46.py
LD_LIBRARY_PATH=laboratorio_local/.venv_f2/runtime/usr/lib/x86_64-linux-gnu PLAYWRIGHT_BROWSERS_PATH=laboratorio_local/navegadores_f2 laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/probar_visor_f46.py
laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/cerrar_f46.py
python3 -B repo_publicable/src/cerrar_auditoria_f4.py --verificar
```

Entrada adicional: laboratorio_local/raw/metadatos/f46/mex_adm1_simplified.geojson,
4,002,824 bytes, SHA-256 b423203a468351f334077096fc28a2e3cc6851c68d7a0710e341e780955b8425.
URL fijada y metadatos: visor_lidar/recursos/FUENTES_CONTEXTO.json.
El archivo nacional permanece fuera de Git; se publica solo Yucatán (28,842 bytes).
También requiere el LAZ y la vista Heidelberg ya recuperados en F1. No se
requieren dependencias nuevas: las de preparación son las mismas de F2.

Las pruebas F4 evolucionaron para comprobar el manifiesto F4.6 sin relajar la
inmutabilidad de todo el booklet previo, incluida la ficha y sus CSV/D3.
Cuatro archivos originales del visor pueden cambiar por autorización F4.6;
los demás del manifiesto F3 deben conservar su hash. Los verificadores históricos
F3 que exigen exactamente su conjunto original corresponden a aquel cierre:
usar el verificador vigente F4/F4.6 para esta ampliación.
''')
    # Catálogo: nueva distribución de contexto, sin contar una captura LiDAR nueva.
    cat=tabla(docs/'catalogo_fuentes.csv');campos=list(cat[0])
    cat=[r for r in cat if r['fuente_id']!='CTX_GB_MEX_ADM1_2020']
    c={k:'NO_APLICA' for k in campos}
    c.update(fuente_id='CTX_GB_MEX_ADM1_2020',familia_origen='INEGI_CONTORNO_ADMIN_2020',categoria_cobertura='federal',nivel_institucional='federal',
        productor='INEGI; distribución generalizada HDX/geoBoundaries',alcance_geografico='México ADM1; selección de Yucatán para contexto',
        metodo_obtencion='descarga',metodo_adquisicion_local='HTTPS selectivo con límite 5 MiB; sin tiles en ejecución',modalidad='vector',naturaleza='derivado_tercero',
        nombre_dataset='geoBoundaries-MEX-ADM1_simplified.geojson',url_oficial=contexto['contorno']['metadata_url'],
        procedencia_declarada='INEGI 2020; HDX/geoBoundaries, boundaryID MEX-ADM1-31927357',url_copia=contexto['contorno']['archivo_original']['url'],
        fecha_publicacion='2026-11-02 (build de distribución)',fecha_corte='2020 (año representado)',fecha_consulta_utc=ahora,
        fecha_descarga_local=datetime.fromtimestamp((REPO.parent/'laboratorio_local/raw/metadatos/f46/mex_adm1_simplified.geojson').stat().st_mtime,timezone.utc).isoformat(),
        licencia='CC BY 3.0 IGO; según metadatos geoBoundaries',restricciones='Atribuir INEGI/HDX/geoBoundaries; contexto generalizado, no medición catastral',
        independencia_origen='No es captura LiDAR ni dato propio; no se recalcula cuota por distribuciones derivadas',crs='OGC:CRS84 (GeoJSON lon/lat)',formato='geojson',
        bytes_locales=str(contexto['contorno']['archivo_original']['bytes']),sha256=contexto['contorno']['archivo_original']['sha256'],
        ubicacion_local='laboratorio_local/raw/metadatos/f46/mex_adm1_simplified.geojson',estado_acceso='DESCARGADA',estado_validacion='VALIDADA',
        evidencia_verificacion='visor_lidar/recursos/FUENTES_CONTEXTO.json; src/preparar_contexto_f46.py; tests/test_visor_f46.py',
        alcance_validacion='GeoJSON abierto, selección MX-YUC y contención del centro de envolvente LiDAR; no validez jurídica del límite',
        observaciones='API por terminal 403; metadata consultada con herramienta web; distribución snapshot descargada, hash local no certificado externo',en_arbol_remoto='NO')
    cat.append(c)
    for r in cat:
        if r['fuente_id']=='R022':
            nota='F4.6: PNG fuente copiado sin cambios a visor_lidar/recursos/hells-bells-vista.png, CC BY-SA 4.0; malla no integrada'
            if nota not in r['observaciones']:r['observaciones']+=' | '+nota
    escribir_csv(docs/'catalogo_fuentes.csv',cat,campos)
    # Contrato nuevo de recursos; el manifiesto F3 permanece intacto como antecedente.
    recursos=[]
    for carpeta in ('booklet','visor_lidar'):
        for p in sorted((REPO/carpeta).rglob('*')):
            if p.is_file():recursos.append(dict(ruta=str(p.relative_to(REPO)),bytes=p.stat().st_size,sha256=sha(p)))
    escribir_csv(docs/'manifest_visor_f46.csv',recursos)
    verificar_fases()
    linaje=tabla(docs/'linaje_datos.csv');campos_linaje=list(linaje[0])
    linaje=[r for r in linaje if not r['ejecucion_id'].startswith('F46-')]
    entradas=[
        ('laboratorio_local/raw/metadatos/f46/mex_adm1_simplified.geojson','visor_lidar/recursos/yucatan.geojson','src/preparar_contexto_f46.py','Selección MX-YUC de geometría generalizada'),
        ('laboratorio_local/raw/metadatos/f46/mex_adm1_simplified.geojson','visor_lidar/recursos/mapa-yucatan.svg','src/preparar_contexto_f46.py','Contorno, localizador ampliado y proyección equirectangular de contexto'),
        ('laboratorio_local/raw/lidar/Norte_NFI_l1s446_GND_v1.laz','visor_lidar/recursos/envolvente-lidar.geojson','src/preparar_contexto_f46.py','Extremos UTM reales; pyproj EPSG:32616→4326'),
        ('laboratorio_local/raw/lidar/Norte_NFI_l1s446_GND_v1.laz','visor_lidar/recursos/detalle-recorte.svg','src/preparar_contexto_f46.py','Rectángulo de extremos, no geometría de cenote'),
        ('laboratorio_local/raw/repositorio_original/01_AR_cenotes/hells_bells/hells_bells_model_preview.png','visor_lidar/recursos/hells-bells-vista.png','src/preparar_contexto_f46.py','Copia PNG exacta; no malla; CC BY-SA 4.0'),
        ('repo_publicable/visor_lidar/puntos.bin','booklet/img/lidar-contexto-f46.png','src/probar_visor_f46.py','Captura de visor real, vertical 1×, con mapa de contexto'),
        ('repo_publicable/visor_lidar/recursos/hells-bells-vista.png','booklet/img/cenote-vulnerabilidad-f46.png','src/probar_visor_f46.py','Captura de página documental y esquema conceptual; sin medición de contaminación')]
    for i,(entrada,salida,script,params) in enumerate(entradas,1):
        p=REPO.parent/entrada;q=REPO/salida
        linaje.append(dict(ejecucion_id=f'F46-{i:03}',fecha_utc=ahora,dataset_entrada=entrada,sha256_entrada=sha(p),
            script_transformacion='repo_publicable/'+script,version_codigo=sha(REPO/script),parametros=params,
            ambiente='Entorno F2; Chromium '+qa['navegador']+'; sin nuevas dependencias',dataset_salida=salida,sha256_salida=sha(q),
            ubicacion_salida='repo_publicable/'+salida,prueba_validacion='tests/test_visor_f46.py; probar_visor_f46.py',resultado='VALIDADA',observaciones='No cambia cifras ni escenas; no publicación'))
    escribir_csv(docs/'linaje_datos.csv',linaje,campos_linaje)
    diario=docs/'diario_validaciones.md'
    anexar(diario,'\n## F4.6 · contexto local\n',f'\n{ahora}: nube intacta, contexto calculado, vista Heidelberg auténtica y esquema conceptual. Pruebas y capturas en evidencias_f46/. No Git ni publicación.\n')
    aviso='> Actualización posterior: F4.6 amplió únicamente el visor y las imágenes opcionales. El estado vigente y el inventario actualizado se describen en [informe_f46.md](informe_f46.md). Los resultados y tamaños F4 de este informe son históricos.\n\n'
    audit=docs/'auditoria_publicacion.md'
    if not audit.read_text().startswith('> Actualización posterior:'):audit.write_text(aviso+audit.read_text())
    r=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s',str(REPO/'tests'),'-v'],capture_output=True,text=True)
    (evi/'pruebas.txt').write_text(r.stdout+r.stderr)
    assert r.returncode==0,r.stderr
    assert not hallazgos(),hallazgos()
    informe=f'''# Informe F4.6 · Mejora narrativa del visor LiDAR/3D

Fecha UTC: {ahora}. Fase adicional autorizada antes de Git. No se inicializó Git,
publicó, descargó una malla grande ni modificó originales. Todo el booklet
preexistente conserva su SHA-256; solo se agregaron imágenes y créditos opcionales.

## Mejoras realizadas

- LiDAR real conservado: 39,922 puntos de 399,212, mismo puntos.bin y metadatos.
  Panel geográfico sin tiles ni solicitudes externas. Contorno real de Yucatán
  (INEGI/geoBoundaries 2020), localizador del recorte al sur de Mérida y detalle
  de la envolvente de 412.85 × 401.06 m calculada desde el LAZ original.
- Norte geográfico en el mapa y norte de cuadrícula proyectado según la cámara
  en el visor. El rectángulo es bounding box, no huella exacta, parcela o cenote.
- Segundo módulo cenote.html: vista PNG auténtica de Hells Bells, El Zapote,
  Quintana Roo, Universidad de Heidelberg, autores y CC BY-SA 4.0 visibles.
  **No se integró una malla 3D interactiva**. NXZ 273,824,000 bytes y PLY
  1,192,805,845 bytes quedan sin descargar; no se inventó un modelo sustituto.
- Esquema conceptual separado: fosa/tanque, infiltración potencial, roca kárstica,
  acuífero/cenote. Leyenda explícita: «Esquema conceptual; no representa una
  medición directa de contaminación en este cenote». No diagnostica calidad
  del agua ni traza una conexión comprobada entre Mérida y El Zapote.

## Fuentes y límites

El contorno es una distribución generalizada de INEGI a través de HDX/geoBoundaries,
CC BY 3.0 IGO, año representado 2020, snapshot fijado en FUENTES_CONTEXTO.json.
La API devolvió 403 por terminal; se consultaron metadatos con herramienta web
y se recuperó su distribución enlazada de 4,002,824 bytes. Solo el contorno de
Yucatán (28,842 bytes) se publica; el archivo nacional queda en laboratorio/raw.
No se generaron coordenadas urbanas: «zona sur de Mérida» etiqueta la tesela
documentada, no un punto o polígono municipal inventado. El mapa no sirve para
mediciones catastrales, comparación de superficies ni litigios de límites.

La captura Heidelberg es el mismo PNG validado en F1, con hash coincidente R022.
La malla, escala física y conversión GLB/AR siguen sin validar. No se cuenta el
PNG como una nube LiDAR nueva ni se declara cubierta la tercera captura independiente.
NASA y OpenTopography siguen siendo una misma captura. El concepto se respalda
en el estudio técnico CONAGUA/DOF 5312870, de alcance regional; no en observaciones
de contaminación obtenidas por el equipo ni en un diagnóstico puntual de El Zapote.

## Archivos y uso

Visor: visor_lidar/index.html; segundo módulo: visor_lidar/cenote.html.
Recursos locales: recursos/yucatan.geojson, mapa-yucatan.svg, envolvente-lidar.geojson,
detalle-recorte.svg, hells-bells-vista.png, Outfit y licencia, FUENTES_CONTEXTO.json.
Scripts reproducibles: src/preparar_contexto_f46.py, probar_visor_f46.py y cerrar_f46.py.
Pruebas nuevas: tests/test_visor_f46.py; contrato de fases en src/estado_f46.py.

Capturas listas para uso opcional en booklet/img/:

- lidar-contexto-f46.png: visor real a 1× y mapa local.
- cenote-vulnerabilidad-f46.png: vista auténtica del modelo y explicación conceptual.
- CREDITOS_F46.md: autores, licencias, cambios y pies sugeridos obligatorios.

No se insertaron estas imágenes en el capítulo ni se alteró su narrativa. No hay
QR a localhost; faltan URL pública funcional y autorización para publicar.
Servidor desde el workspace:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory repo_publicable
```

Abrir /visor_lidar/ o /visor_lidar/cenote.html. Detener con Ctrl+C.

## Validación ejecutada

26 pruebas automáticas aprobadas: las 21 anteriores y 5 del nuevo módulo.
Se verifican nuevamente los originales y correspondencia exacta de cada punto
reducido, la imagen Heidelberg, las fuentes, los límites conceptuales y la
conservación de CSV/D3. {len(protegidos)} archivos previos del booklet conservan
sus hashes, incluidos los tres CSV, todas las escenas, ficha, fuentes y assets.
Manifiesto F3 preservado; manifest_visor_f46.csv contiene los nuevos recursos.
Solo cuatro archivos F3 del visor pueden cambiar por esta autorización:
{', '.join(sorted(CAMBIOS_F3_PERMITIDOS))}. No se reescribió la evidencia F3.

Chromium {qa['navegador']}: WebGL sin error, hash de nube correcto, {qa['pixeles_puntos']:,}
píxeles de puntos detectados; giro/brújula, clases y restablecer probados.
Mapa e imagen cargados, móvil 390 px sin desborde de página; el esquema conserva
desplazamiento horizontal propio para legibilidad. Tres HTML D3 siguen HTTP 200
y coinciden con sus CSV. Cero errores JavaScript, respuestas HTTP fallidas o
solicitudes externas. Capturas auténticas revisadas visualmente.

Evidencias: docs/evidencias_f46/navegador.json, pruebas.txt, capturas móviles,
estado_anterior.json. Catálogo y siete aristas F46 del linaje actualizados;
inventario_publicacion.csv y sello SHA-256 actualizados para el paquete vigente.
El informe F4 queda histórico. No se añadieron dependencias Python ni servicios.

## Pendientes

Malla Hells Bells y AR siguen pendientes; esta fase entrega una alternativa
documental declarada. No hay mediciones propias de calidad del agua ni rutas
hidrogeológicas observadas. Escena 2 sigue pendiente de aceptación editorial.
Destino/permiso de publicación, URL sustituta aceptada si aplica y respaldo
externo del laboratorio siguen pendientes. F4.6 termina con validación local.
'''
    (docs/'informe_f46.md').write_text(informe,encoding='utf-8')
    inv=docs/'inventario_publicacion.csv';sello=docs/'inventario_publicacion.sha256'
    filas=[]
    for p in archivos():
        if p in (inv,sello):continue
        ruta=str(p.relative_to(REPO));filas.append(dict(ruta=ruta,rol=rol(ruta),bytes=p.stat().st_size,sha256=sha(p)))
    escribir_csv(inv,filas,['ruta','rol','bytes','sha256'])
    sello.write_text(sha(inv)+'  inventario_publicacion.csv\n')
    from cerrar_auditoria_f4 import verificar
    verificar()


if __name__=='__main__':main()
