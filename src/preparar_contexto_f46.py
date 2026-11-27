"""Mapa local desde contorno documentado y coordenadas observadas, sin puntos ficticios."""
import hashlib
import json
import shutil
from pathlib import Path
import laspy
from pyproj import Transformer
from shapely.geometry import shape

REPO=Path(__file__).resolve().parents[1]
RAIZ=REPO.parent
RAW=RAIZ/'laboratorio_local/raw'
OUT=REPO/'visor_lidar/recursos'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    OUT.mkdir(exist_ok=True)
    contorno=RAW/'metadatos/f46/mex_adm1_simplified.geojson'
    coleccion=json.loads(contorno.read_text())
    entidad=next(f for f in coleccion['features'] if f['properties']['shapeISO']=='MX-YUC')
    (OUT/'yucatan.geojson').write_text(json.dumps(entidad,ensure_ascii=False,separators=(',',':'))+'\n')
    laz=RAW/'lidar/Norte_NFI_l1s446_GND_v1.laz'
    nube=laspy.read(laz)
    xmin,ymin,_=nube.header.mins;xmax,ymax,_=nube.header.maxs
    convertir=Transformer.from_crs(32616,4326,always_xy=True)
    anillo=[list(convertir.transform(x,y)) for x,y in ((xmin,ymin),(xmax,ymin),(xmax,ymax),(xmin,ymax),(xmin,ymin))]
    huella=dict(type='Feature',properties=dict(tipo='envolvente_rectangular_no_huella_exacta',fuente_id='LIDAR_OT_L1S446',crs_origen='EPSG:32616 + EPSG:5773',crs_mapa='OGC:CRS84',ancho_m=float(xmax-xmin),alto_m=float(ymax-ymin)),geometry=dict(type='Polygon',coordinates=[anillo]))
    (OUT/'envolvente-lidar.geojson').write_text(json.dumps(huella,ensure_ascii=False,indent=2)+'\n')
    g=shape(entidad['geometry']);assert g.is_valid
    centro=shape(huella['geometry']).centroid
    assert g.contains(centro),'La tesela no está dentro del contorno de Yucatán'
    x0,y0,x1,y1=g.bounds
    factor=min(430/(x1-x0),270/(y1-y0))
    def xy(lon,lat):return (35+(lon-x0)*factor,55+(y1-lat)*factor)
    poligonos=entidad['geometry']['coordinates']
    if entidad['geometry']['type']=='Polygon':poligonos=[poligonos]
    segmentos=[]
    for pol in poligonos:
        for ring in pol:
            pts=[xy(lon,lat) for lon,lat,*_ in ring]
            segmentos.append('M'+' L'.join(f'{x:.2f},{y:.2f}' for x,y in pts)+'Z')
    cx,cy=xy(centro.x,centro.y)
    mapa=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 380" role="img" aria-labelledby="titulo desc">
<title id="titulo">Yucatán y ubicación del recorte LiDAR al sur de Mérida</title>
<desc id="desc">Contorno administrativo generalizado de INEGI distribuido por geoBoundaries. El círculo localiza una envolvente real, demasiado pequeña para verse a escala estatal.</desc>
<rect width="500" height="380" rx="16" fill="#f2edf6"/>
<text x="24" y="32" font-family="sans-serif" font-size="19" fill="#600d8b">Yucatán · contexto regional</text>
<path d="{' '.join(segmentos)}" fill="#e2d6ec" stroke="#600d8b" stroke-width="1.5" fill-rule="evenodd"/>
<circle cx="{cx:.2f}" cy="{cy:.2f}" r="8" fill="#ed9f22" stroke="#600d8b" stroke-width="2"/>
<path d="M {cx+10:.2f},{cy:.2f} L {cx+55:.2f},{cy-30:.2f}" stroke="#600d8b" fill="none"/>
<text x="{cx+57:.2f}" y="{cy-31:.2f}" font-family="sans-serif" font-size="15">Zona sur de Mérida</text>
<text x="{cx+57:.2f}" y="{cy-11:.2f}" font-family="sans-serif" font-size="13">Recorte LiDAR observado</text>
<path d="M455 105 V60 l-7 13 m7-13 7 13" stroke="#600d8b" stroke-width="2" fill="none"/>
<text x="449" y="50" font-family="sans-serif" font-size="17">N</text>
<text x="24" y="348" font-family="sans-serif" font-size="13">Círculo de localización ampliado, no tamaño de la tesela.</text>
<text x="24" y="368" font-family="sans-serif" font-size="12">INEGI / geoBoundaries · 2020 · CC BY 3.0 IGO</text></svg>'''
    (OUT/'mapa-yucatan.svg').write_text(mapa,encoding='utf-8')
    w=float(xmax-xmin);h=float(ymax-ymin);s=min(330/w,210/h)
    detalle=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 315" role="img" aria-labelledby="t d">
<title id="t">Envolvente real de la tesela LiDAR</title><desc id="d">Rectángulo calculado a partir de los extremos UTM del archivo original; no delimita una cueva ni un predio.</desc>
<rect width="500" height="315" rx="16" fill="#fff"/><rect x="70" y="32" width="{w*s:.2f}" height="{h*s:.2f}" fill="#ed9f2233" stroke="#600d8b" stroke-width="2"/>
<text x="80" y="61" font-family="sans-serif" font-size="16">Bounding box del archivo</text>
<text x="70" y="{50+h*s:.2f}" font-family="sans-serif" font-size="17">{w:.2f} m este–oeste × {h:.2f} m norte–sur</text>
<text x="70" y="{74+h*s:.2f}" font-family="sans-serif" font-size="12">EPSG:32616 · norte de cuadrícula hacia arriba</text>
<path d="M445 85 V40 l-6 12 m6-12 6 12" stroke="#600d8b" stroke-width="2" fill="none"/>
<text x="438" y="29" font-family="sans-serif" font-size="16">N</text></svg>'''
    (OUT/'detalle-recorte.svg').write_text(detalle,encoding='utf-8')
    preview=RAW/'repositorio_original/01_AR_cenotes/hells_bells/hells_bells_model_preview.png'
    shutil.copyfile(preview,OUT/'hells-bells-vista.png')
    shutil.copyfile(REPO/'booklet/assets/outfit.ttf',OUT/'outfit.ttf')
    shutil.copyfile(REPO/'booklet/assets/Outfit-OFL.txt',OUT/'Outfit-OFL.txt')
    fuentes=dict(contorno=dict(fuente_id='CTX_GB_MEX_ADM1_2020',productor='INEGI; distribución HDX/geoBoundaries',boundaryID='MEX-ADM1-31927357',ano_representado=2020,licencia='CC BY 3.0 IGO',metadata_url='https://www.geoboundaries.org/api/current/gbOpen/MEX/ADM1/',
        metadata_metodo='Campos consultados vía herramienta web; API por terminal devolvió 403',
        archivo_original=json.loads((RAW/'metadatos/f46/recuperacion_contorno.json').read_text()),
        transformacion='Selección shapeISO=MX-YUC de geometría ya generalizada; SVG equirectangular para localización, sin uso analítico'),
        lidar=dict(fuente_id='LIDAR_OT_L1S446',sha256=laz and sha(laz),metodo='Extremos de cabecera LAZ; cuatro vértices UTM transformados con pyproj 32616→4326, sin inventar coordenadas',
            advertencia='Envolvente rectangular, no huella exacta de puntos, no parcela ni cueva; se publica solo localización de tesela pública'),
        cenote=dict(fuente_id='HELLS_BELLS_HEIDELBERG',doi='https://doi.org/10.11588/heidicon/1264341',institucion='Universidad de Heidelberg',lugar='El Zapote, Quintana Roo',licencia='CC BY-SA 4.0',estado='Captura auténtica del modelo; NO malla interactiva',
            autores=['Simon Michael Ritter','Christian Seitz','Winniwarter Lukas (grafía del registro)','Bernhard Höfle','Jerónimo Avilés Olguín','Wolfgang Stinnesbeck'],
            sha256_preview=sha(preview),registro_sha256=sha(RAW/'metadatos/heidicon_registro_publico.json'),
            transformacion='PNG copiado sin cambios; sin reconstrucción o invento de geometría'),
        concepto=dict(referencia='https://sidof.segob.gob.mx/notas/docFuente/5312870',alcance='Explicación regional de vulnerabilidad; no medición en El Zapote ni vínculo probado con una fosa particular'))
    (OUT/'FUENTES_CONTEXTO.json').write_text(json.dumps(fuentes,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'contorno_bytes':(OUT/'yucatan.geojson').stat().st_size,'envolvente_m':[w,h],'preview_sha256':sha(preview)},ensure_ascii=False))


if __name__=='__main__':main()
