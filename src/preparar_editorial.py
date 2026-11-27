"""Revisión editorial autorizada: mapa real 3105, presentación y ficha reproducibles."""
import csv
import json
from pathlib import Path
from collections import Counter
from pyproj import CRS
from pyproj.transformer import TransformerGroup
from shapely.geometry import shape,mapping,Polygon,MultiPolygon,box
from shapely.geometry.polygon import orient
from shapely.ops import transform
from shapely import make_valid
from comun import REPO,LAB,DATOS,entrada,capas,sha,tabla


def guardar(path,filas):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(filas[0]),lineterminator='\n');w.writeheader();w.writerows(filas)


def orientar(g):
    if isinstance(g,Polygon):return orient(g,sign=-1)
    if isinstance(g,MultiPolygon):return MultiPolygon([orient(p,sign=-1) for p in g.geoms])
    return g


def main():
    evidencia=REPO/'docs/evidencias_editorial';evidencia.mkdir(exist_ok=True)
    p,f=entrada('R082')
    registros=[]
    for _,l,wkt in capas(p):
        crs=CRS.from_wkt(wkt);assert crs.equals(CRS.from_epsg(4326),ignore_axis_order=True)
        for s in l.iterShapeRecords():
            r=s.record.as_dict()
            if str(r['CVE_ACUI'])!='3105':continue
            assert len(s.shape.points)==1
            lon,lat=s.shape.points[0]
            assert -180<=lon<=180 and -90<=lat<=90
            assert abs(lon-r['LONGITUD'])<1e-7 and abs(lat-r['LATITUD'])<1e-7
            registros.append((r,lon,lat))
    registros.sort(key=lambda x:x[0]['NUM_POZO'])
    assert len({r['NUM_POZO'] for r,_,_ in registros})==len(registros)
    anio=max(int(k.split('_')[1]) for k in registros[0][0] if k.startswith('PNE_'))
    red=tabla(DATOS/'escena-3.csv')
    anual=next(r for r in red if r['indicador']=='pozos_con_lectura' and int(r['anio'])==anio)
    assert len(registros)==int(anual['universo_pozos'])
    assert sum(r[f'PNE_{anio}'] is not None for r,_,_ in registros)==int(float(anual['valor']))
    # Posiciones derivadas generalizadas, no nuevas mediciones. Sin nombres ni IDs oficiales.
    filas=[dict(registro=f'p{i:04}',codigo_acuifero='3105',entidad=r['NOM_EDO'],anio=anio,
        longitud_aproximada=f'{lon:.2f}',latitud_aproximada=f'{lat:.2f}',lectura_disponible='si' if r[f'PNE_{anio}'] is not None else 'no',
        unidad='registro_de_red',resolucion_grados='0.01',fuente_id='R082',fecha_corte=str(anio)) for i,(r,lon,lat) in enumerate(registros,1)]
    guardar(DATOS/'escena-2.csv',filas)
    contexto=REPO/'booklet/datos/contexto-pozos.geojson'
    base=json.loads((LAB/'raw/metadatos/f46/mex_adm1_simplified.geojson').read_text())
    features=[]
    for f in base['features']:
        if f['properties']['shapeISO'] not in ('MX-CAM','MX-YUC','MX-ROO'):continue
        features.append(dict(type='Feature',properties=dict(tipo='entidad',nombre={'MX-CAM':'Campeche','MX-YUC':'Yucatán','MX-ROO':'Quintana Roo'}[f['properties']['shapeISO']]),geometry=mapping(orientar(shape(f['geometry'])))))
    urbano,fu=entrada('R161');zonas=[]
    for nombre,l,wkt in capas(urbano):
        if not nombre.endswith('f1610_usv250s5v.shp'):continue
        t=TransformerGroup(CRS.from_wkt(wkt),4326,always_xy=True,allow_ballpark=False).transformers[0]
        assert 0<=t.accuracy<=5
        for s in l.iterShapeRecords():
            clase=s.record.as_dict()['CVE_V']
            if clase not in ('ZU','AH'):continue
            g=make_valid(shape(s.shape.__geo_interface__)).simplify(80,preserve_topology=True)
            zonas.append((g.area,transform(t.transform,g),clase))
        operacion=dict(descripcion=t.description,exactitud_declarada_m=t.accuracy,crs_origen=wkt)
    principal=max((x for x in zonas if x[2]=='ZU'),key=lambda x:x[0])[1]
    minx,miny,maxx,maxy=principal.bounds
    dx=(maxx-minx)*.6;dy=(maxy-miny)*.6
    encuadre=box(minx-dx,miny-dy,maxx+dx,maxy+dy)
    for _,g,clase in zonas:
        features.append(dict(type='Feature',properties=dict(tipo='cobertura',clase=clase,periodo='2010-2011'),geometry=mapping(orientar(g))))
    features.append(dict(type='Feature',properties=dict(tipo='encuadre',nombre='Entorno del principal polígono ZU, carta F16-10'),geometry=mapping(orientar(encuadre))))
    contexto.write_text(json.dumps(dict(type='FeatureCollection',features=features),ensure_ascii=False,separators=(',',':'))+'\n')
    detalle=[r for r in filas if encuadre.covers(shape(dict(type='Point',coordinates=[float(r['longitud_aproximada']),float(r['latitud_aproximada'])])))]
    diagnostico=dict(decision='MAPA_DE_POZOS',fuentes=dict(R082=sha(p),R161=sha(urbano)),crs_pozos='EPSG:4326',
        coordenadas_sin_faltantes=True,coinciden_shp_y_dbf=True,registros=len(filas),con_lectura=sum(r['lectura_disponible']=='si' for r in filas),
        sin_lectura=sum(r['lectura_disponible']=='no' for r in filas),anio=anio,por_entidad=dict(Counter(r['entidad'] for r in filas)),
        coordenadas_generalizadas='Redondeo a 0.01 grados; aproximadamente 1 km, no localización exacta; sin jitter',
        ubicaciones_coincidentes_despues_de_generalizar=len(filas)-len({(r['longitud_aproximada'],r['latitud_aproximada']) for r in filas}),
        detalle_registros=len(detalle),detalle_con_lectura=sum(r['lectura_disponible']=='si' for r in detalle),
        referencia_urbana='Clases ZU/AH serie V, 2010-2011; encuadre del mayor polígono ZU; no límite municipal ni mancha urbana actual',
        transformacion_urbana=operacion,simplificacion_m=80,aceptacion_editorial='PENDIENTE; feedback histórico de V1, no aprobación de V2/F4.6/revisión actual')
    (evidencia/'validacion_mapa.json').write_text(json.dumps(diagnostico,ensure_ascii=False,indent=2)+'\n')
    c1=tabla(DATOS/'escena-1.csv')
    def fosa(c):
        r=next(r for r in c1 if r['codigo_territorial']==c and r['destino_drenaje']=='fosa_tanque_septico')
        return 100*int(r['viviendas'])/int(r['viviendas_total'])
    yuc,mex=fosa('31'),fosa('00');cobertura=100*diagnostico['con_lectura']/len(filas)
    titulo=f'El agua bajo los pies: {yuc:.1f} % de las viviendas de Yucatán usan fosa o tanque séptico'
    entrada_texto='¿Para quién está creciendo Mérida? La infraestructura sanitaria y la información del acuífero permiten examinar esa pregunta: una fosa cuenta como drenaje censal, pero no equivale a red pública; un pozo identificado no siempre tiene lectura.'
    def bloque(n,ruta):
        return f'''<section class="pagina escena" data-escena="{n}" data-csv="{ruta}" id="escena-{n}">
<p class="rotulo">CAPÍTULO 08 · ACTO 4 · Escena {n}</p><h2>Cargando hallazgo desde los datos…</h2><p class="subtitulo">Preparando datos verificados.</p>
<div class="grafica-scroll"><svg></svg></div><p class="lectura"></p><p class="contexto"></p><p class="limite"></p><p class="fuente"></p>
{('<p class="puente">Puente al Acto 5 · Salud: si el agua bajo los pies forma parte de nuestra salud, ¿qué tan lejos queda quien puede cuidarnos?</p>' if n==3 else '')}</section>'''
    portada=f'''<section class="pagina portada"><p class="ceja">CAPÍTULO 08 · ACTO 4 · Visual Modeling UPY · Equipo 7</p><h1>{titulo}</h1>
<p class="entrada">{entrada_texto}</p><div class="cifras">
<div class="cifra"><strong data-cifra-escena="1">…</strong><p>de viviendas de Yucatán con fosa o tanque séptico.</p><small>INEGI · Censo 2020 · R076</small></div>
<div class="cifra"><strong data-fosa-nacional>…</strong><p>de viviendas de México con ese destino del drenaje.</p><small>INEGI · Censo 2020 · R076</small></div>
<div class="cifra"><strong data-cifra-escena="3">…</strong><p>de los pozos identificados tienen lectura en 2025.</p><small data-lecturas>CONAGUA · Red del acuífero 3105 · R082</small></div></div>
<p>No se puede deducir contaminación ni causalidad a partir de estas cifras. La red regional no representa todos los pozos del acuífero ni el municipio de Mérida.</p>
<div class="anexo"><img src="img/relieve-lidar.png" alt="Nube LiDAR real de superficie al sur de Mérida, sin reconstrucción subterránea"><div><h3>Apoyo web: relieve con ubicación</h3><p>El visor LiDAR conserva mapa local, recorte y brújula. La superficie no demuestra cuevas ni contaminación.</p><p class="pie">NASA G-LiHT / Britton / OpenTopography · CC BY 4.0 · UC_BearcatAI_2025. Créditos en img/CREDITOS.md. Captura 2013, reprocesamiento 2026.</p><a class="solo-pantalla" href="../visor_lidar/">Abrir el apoyo LiDAR</a></div></div>
<nav class="navegacion"><a href="graficas/escena-1.html">Drenaje</a><a href="graficas/escena-2.html">Mapa de la red</a><a href="graficas/escena-3.html">Cobertura y balance</a><a href="ficha.md">Ficha</a><a href="datos/FUENTES.md">Fuentes</a></nav></section>'''
    (REPO/'booklet/index.html').write_text(f'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{titulo} · Capítulo 08</title><link rel="stylesheet" href="assets/booklet.css"><body><main>{portada}{''.join(bloque(n,f'datos/escena-{n}.csv') for n in (1,2,3))}</main><script src="assets/d3-7.9.0.min.js"></script><script type="module" src="assets/capitulo.js"></script></body></html>''')
    for n in (1,2,3):
        (REPO/f'booklet/graficas/escena-{n}.html').write_text(f'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Capítulo 08 · Escena {n} · El agua bajo los pies</title><link rel="stylesheet" href="../assets/booklet.css"><body><main>{bloque(n,f'../datos/escena-{n}.csv')}<p class="solo-pantalla"><a href="../index.html">Ver capítulo completo</a></p></main><script src="../assets/d3-7.9.0.min.js"></script><script type="module" src="escena-{n}.js"></script></body></html>''')
    (REPO/'booklet/ficha.md').write_text(f'''# CAPÍTULO 08 · ACTO 4

## {titulo}

Equipo 7 · Gustavo y Edgardo · Proyecto «El agua en la península».
Pregunta común: **¿Para quién está creciendo Mérida?**

## Pregunta del capítulo

¿Qué infraestructura sanitaria y qué información del acuífero acompañan el crecimiento de Mérida?

## Entrada narrativa

{entrada_texto}

## Tres cifras reproducidas desde los CSV

| Cifra | Significado y alcance | Fuente |
|---|---|---|
| {yuc:.1f} % | Viviendas de Yucatán con fosa o tanque séptico, 2020 | INEGI, R076, escena-1.csv |
| {mex:.1f} % | Viviendas de México con fosa o tanque séptico, 2020 | INEGI, R076, escena-1.csv |
| {cobertura:.1f} % | {diagnostico['con_lectura']} de {len(filas)} pozos identificados en la red del acuífero 3105 con lectura en {anio} | CONAGUA, R082, escenas 2 y 3 |

## Tres escenas

1. **Destino del drenaje.** México y Yucatán, Censo 2020. Red pública, fosa/tanque,
   sin drenaje y otros destinos, sobre total de viviendas. Un decimal visible,
   sin modificar conteos ni precisión del CSV original.
2. **Dónde hay lectura.** Mapa regional de {len(filas)} registros de la red del 3105,
   {diagnostico['con_lectura']} con lectura y {diagnostico['sin_lectura']} sin lectura en {anio}.
   Morado con lectura, gris sin lectura; localización generalizada a 0.01 grados.
   Contexto peninsular y detalle de {len(detalle)} registros en el encuadre cartográfico
   de la carta F16-10, no total de pozos de Mérida. Clases ZU/AH de 2010–2011 como
   referencia histórica fija de cobertura, sin medir crecimiento. El plan B F16-10
   queda archivado, no es una cuarta escena.
3. **La red observada es parcial.** Conteos anuales y balance administrativo del
   3105, corte 30/12/2022, publicado 09/11/2023. La etiqueta del último año se
   separa de la línea. No se presenta profundidad absoluta ni presión RHA.

## Interpretación y límites

Una fosa no equivale a red pública ni acredita tratamiento. México incluye a
Yucatán. No hay evidencia de conexión entre una vivienda y un pozo concreto.
Los {len(filas)} registros pertenecen al acuífero regional: no son {len(filas)} pozos de Mérida
ni inventario de todas las extracciones. Ausencia de lectura no significa pozo
seco. Las muestras anuales cambian y no prueban tendencias de profundidad.
El mapa usa coordenadas generalizadas, admite superposición y no permite ubicar
predios. Su detalle contiene un subconjunto, no registros adicionales. El contexto
urbano 2010–2011 no es un límite municipal ni una mancha urbana actual.
No se calcula crecimiento histórico, contaminación, riesgo individual ni causalidad.
El balance es administrativo; VEAS no es aforo directo. Las fechas no coinciden.
LiDAR: apoyo superficial real de 39,922 puntos, no prueba cavernas o calidad del agua.
Hells Bells queda como apoyo web documental secundario, sin AR ni malla nueva.

## Puente al Acto 5 · Salud

Si el agua bajo los pies forma parte de nuestra salud, ¿qué tan lejos queda quien puede cuidarnos?

## Revisión editorial y fuentes

La retroalimentación del Data Visualization Team corresponde a V1. V2 y F4.6
no han sido revisadas por ese equipo; tampoco se declara aceptación de esta nueva
escena 2. Reemplazo viable técnicamente, pendiente de revisión editorial del equipo.
Ver datos/FUENTES.md y docs/retroalimentacion_visualizacion_v1.md.
Las cifras se generan con src/preparar_editorial.py desde fuentes verificadas.
No se publicó ni inicializó Git.
''')
    print(json.dumps({k:v for k,v in diagnostico.items() if k!='transformacion_urbana'},ensure_ascii=False,indent=2))


if __name__=='__main__':main()
