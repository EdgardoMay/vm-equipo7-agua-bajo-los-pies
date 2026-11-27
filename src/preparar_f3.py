"""Congela la selección F3, genera ficha y páginas desde los CSV reales."""
import csv
import hashlib
import json
import shutil
from datetime import datetime,timezone
from pathlib import Path
from comun import RAIZ,REPO,LAB,DATOS,tabla,sha

LOG=LAB/'logs/f3'
SNAP=LOG/'estado_f2'


def escribir_csv(path,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)


def porcentaje(x):
    return f'{x:,.2f}%'


def bloque(n,ruta):
    return f'''<section class="pagina escena" data-escena="{n}" data-csv="{ruta}" id="escena-{n}">
<p class="rotulo">Acto 4 · El agua bajo los pies · Escena {n}</p>
<h2>Cargando hallazgo desde los datos…</h2><p class="subtitulo">Preparando datos verificados.</p>
<div class="grafica-scroll"><svg></svg></div>
<p class="lectura"></p><p class="contexto"></p><p class="limite"></p><p class="fuente"></p>
</section>'''


def main():
    LOG.mkdir(parents=True,exist_ok=True);SNAP.mkdir(exist_ok=True)
    fuente_f2=json.loads((LAB/'logs/f2/ultima_ejecucion.json').read_text())
    # Copia derivada de F2, nunca reemplaza los originales raw.
    for n in [1,2,3]:
        name=f'escena-{n}.csv';dest=SNAP/name
        esperado=next(x['sha256'] for x in fuente_f2['salidas'] if x['ruta'].endswith('/'+name))
        if not dest.exists():
            assert sha(DATOS/name)==esperado,'F2 debe existir antes de congelar selección'
            shutil.copyfile(DATOS/name,dest)
        assert sha(dest)==esperado
    (SNAP/'manifiesto_f2.json').write_text(json.dumps(fuente_f2,ensure_ascii=False,indent=2))
    metadatos=json.loads((LAB/'raw/metadatos/f3/aguas_subterraneas_api.json').read_text())['result']
    assert metadatos['license_id']=='CC-BY-4.0'
    urls={r['url'] for r in metadatos['resources']}
    catalogo=tabla(REPO/'docs/catalogo_fuentes.csv')
    for id_ in ['R081','R082']:
        assert next(r['url_oficial'] for r in catalogo if r['fuente_id']==id_) in urls
    origen3=tabla(SNAP/'escena-3.csv')
    rows3=[r for r in origen3 if r['nivel_geografico']=='acuifero' and r['codigo_territorial']=='3105']
    assert rows3 and not any('profundidad' in r['indicador'] for r in rows3)
    escribir_csv(DATOS/'escena-3.csv',rows3)
    c1=tabla(DATOS/'escena-1.csv');c2=tabla(DATOS/'escena-2.csv')
    fosa=next(r for r in c1 if r['codigo_territorial']=='31' and r['destino_drenaje']=='fosa_tanque_septico')
    zu=next(r for r in c2 if r['clase_original']=='ZU')
    ultimo=max((r for r in rows3 if r['indicador']=='pozos_con_lectura'),key=lambda r:int(r['anio']))
    k1=100*int(fosa['viviendas'])/int(fosa['viviendas_total'])
    k2=100*float(zu['area_km2'])/float(zu['area_ambito_km2'])
    k3=100*float(ultimo['valor'])/int(ultimo['universo_pozos'])
    cifras=[
      dict(id='fosa_yucatan',escena=1,valor=k1,presentacion=porcentaje(k1),unidad='porcentaje de viviendas',
           fuente_id=fosa['fuente_id'],periodo=fosa['anio'],formula='100 × viviendas fosa / viviendas totales'),
      dict(id='zona_urbana_carta',escena=2,valor=k2,presentacion=porcentaje(k2),unidad='porcentaje de carta F16-10',
           fuente_id=zu['fuente_id'],periodo=zu['periodo_referencia'],formula='100 × área ZU / área de la carta'),
      dict(id='cobertura_lecturas',escena=3,valor=k3,presentacion=porcentaje(k3),unidad='porcentaje de pozos de la red',
           fuente_id=ultimo['fuente_id'],periodo=ultimo['anio'],formula='100 × pozos con lectura / pozos identificados')]
    n=int(float(ultimo['valor']));total=int(ultimo['universo_pozos'])
    ficha=f'''# Acto 4 · El agua bajo los pies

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
| {porcentaje(k1)} | Viviendas con fosa o tanque séptico | Porcentaje de viviendas de Yucatán, {fosa['anio']} | {fosa['fuente_id']} · INEGI Censo |
| {porcentaje(k2)} | Clase original zona urbana (ZU) | Porcentaje de la carta F16-10, serie V, {zu['periodo_referencia']}; no ciudad ni municipio | {zu['fuente_id']} · INEGI USV |
| {porcentaje(k3)} | Pozos con lectura disponible | {n} de {total} pozos identificados en la red del acuífero 3105, {ultimo['anio']} | {ultimo['fuente_id']} · CONAGUA |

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
{total} pozos identificados, pero solo {n} tienen lectura en {ultimo['anio']}; no se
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
'''
    (REPO/'booklet/ficha.md').write_text(ficha,encoding='utf-8')
    graficas=REPO/'booklet/graficas';graficas.mkdir(exist_ok=True)
    for n in [1,2,3]:
        html=f'''<!doctype html><html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Escena {n} · El agua bajo los pies</title>
<link rel="stylesheet" href="../assets/booklet.css"><body><main>
{bloque(n,f'../datos/escena-{n}.csv')}
<p class="solo-pantalla"><a href="../index.html">Ver capítulo completo</a></p></main>
<script src="../assets/d3-7.9.0.min.js"></script><script type="module" src="escena-{n}.js"></script></body></html>'''
        (graficas/f'escena-{n}.html').write_text(html,encoding='utf-8')
    portada='''<section class="pagina portada">
<p class="ceja">Visual Modeling · UPY · Equipo 7 · Acto 4</p>
<h1>El agua<br>bajo los pies</h1>
<p class="entrada">¿Para quién está creciendo Mérida? Antes de responder, miremos el destino del drenaje, el territorio cartografiado y qué parte de la red del acuífero tiene lectura.</p>
<div class="cifras">
<div class="cifra"><strong data-cifra-escena="1">…</strong><p>de viviendas de Yucatán con fosa o tanque séptico.</p><small>INEGI · Censo 2020 · R076</small></div>
<div class="cifra"><strong data-cifra-escena="2">…</strong><p>de la carta F16-10 clasificada como zona urbana.</p><small>INEGI · Serie V, 2010–2011 · R161<br>Ámbito regional, no ciudad ni municipio.</small></div>
<div class="cifra"><strong data-cifra-escena="3">…</strong><p>de la red del acuífero con lectura disponible.</p><small data-lecturas>CONAGUA · R082</small></div>
</div>
<p>Las fuentes permiten ver infraestructura y huecos de información. No demuestran que una fosa contamine un pozo ni cuánto creció Mérida entre dos fechas.</p>
<div class="anexo"><img src="img/relieve-lidar.png" alt="Captura real de la nube LiDAR de superficie, con suelo y retornos próximos al suelo">
<div><h3>Una mirada al relieve</h3><p>Datos LiDAR reales de NASA G-LiHT, reprocesados por Britton y distribuidos por OpenTopography. Superficie parcial al sur de Mérida; sin inferencia de cuevas o profundidad del acuífero.</p>
<p class="pie">CC BY 4.0 · NASA G-LiHT / Britton / OpenTopography · UC_BearcatAI_2025. Captura y reducción documentadas en img/CREDITOS.md. Sin QR: todavía no hay URL pública.</p></div></div>
<nav class="navegacion"><a href="graficas/escena-1.html">Escena 1 · Drenaje</a><a href="graficas/escena-2.html">Escena 2 · Territorio</a><a href="graficas/escena-3.html">Escena 3 · Acuífero</a><a href="ficha.md">Ficha</a><a href="datos/FUENTES.md">Fuentes</a></nav>
</section>'''
    html='''<!doctype html><html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>El agua bajo los pies · Equipo 7 · UPY</title>
<link rel="stylesheet" href="assets/booklet.css"><body><main>'''+portada+''.join(bloque(n,f'datos/escena-{n}.csv') for n in [1,2,3])+'''
<p class="solo-pantalla pie">Gustavo y Edgardo · Si el agua bajo los pies forma parte de nuestra salud, ¿qué tan lejos queda quien puede cuidarnos?</p>
</main><script src="assets/d3-7.9.0.min.js"></script><script type="module" src="assets/capitulo.js"></script></body></html>'''
    (REPO/'booklet/index.html').write_text(html,encoding='utf-8')
    (LOG/'cifras_principales.json').write_text(json.dumps(cifras,ensure_ascii=False,indent=2))
    manifest=dict(fecha_utc=datetime.now(timezone.utc).isoformat(),
        codigo_sha256=sha(Path(__file__)),seleccion='Solo acuífero 3105; RHA fuera de entrega por licencia específica pendiente',
        entrada_f2=sha(SNAP/'escena-3.csv'),licencia_metadata_sha256=sha(LAB/'raw/metadatos/f3/aguas_subterraneas_api.json'),
        cifras=cifras,csv=[dict(ruta=f'booklet/datos/escena-{n}.csv',filas=len(tabla(DATOS/f'escena-{n}.csv')),
            sha256=sha(DATOS/f'escena-{n}.csv')) for n in [1,2,3]])
    (LOG/'preparacion.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
    print(json.dumps(manifest,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
