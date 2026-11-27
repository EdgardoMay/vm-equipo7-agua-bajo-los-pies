"""Audita cinco series y produce alternativa transversal, sin inferir crecimiento."""
import html
import re
import quopri
from collections import Counter, defaultdict
from shapely.geometry import shape, mapping
from shapely import make_valid, union_all
from shapely.ops import transform
from pyproj import CRS, Transformer
from pyproj.crs import ProjectedCRS
from pyproj.crs.coordinate_operation import LambertAzimuthalEqualAreaConversion
from comun import entrada, capas, miembros, csv_salida, json_salida, DATOS, PROCESADOS

SERIES = [('I', 'f1610u1v.shp'), ('II', 'agricultura_y_vegetacion.shp'),
          ('III', 'us250s3v.shp'), ('IV', 'us250s4v.shp'), ('V', 'f1610_usv250s5v.shp')]


def ejecutar():
    auditoria = []
    finales = []
    for serie, sufijo in SERIES:
        p, fuente = entrada('F16-10_usv_serie' + serie + '_s.zip')
        metadatos = {}
        for nombre, b in miembros(p.read_bytes()):
            if nombre.lower().endswith(('.txt', '.text', '.htm', '.html', '.mht')):
                if nombre.endswith('.mht'):
                    b = quopri.decodestring(b)
                try:
                    texto = b.decode('utf-8')
                except UnicodeDecodeError:
                    texto = b.decode('cp1252')
                texto = re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', texto)))
                fechas = [m.group(0) for m in re.finditer(r'(?:Beginning_Date|Ending_Date|Publication_Date|Fecha de Actualización de Datos).{0,70}', texto)]
                if fechas:
                    metadatos[nombre] = fechas
        for nombre, lector, wkt in capas(p):
            if not nombre.endswith(sufijo):
                continue
            campos = [x[0] for x in lector.fields[1:]]
            clave = next(k for k in ('CVE_V', 'CLAVEFOT', 'clavefot') if k in campos)
            registros = list(lector.iterShapeRecords())
            clases = Counter(r.record.as_dict()[clave] for r in registros)
            invalidos = sum(not shape(r.shape.__geo_interface__).is_valid for r in registros)
            item = dict(serie=serie, fuente_id=fuente['fuente_id'], capa=nombre, escala='1:250000',
                        filas=len(registros), campo_clase=clave, clases=dict(clases), crs_wkt=wkt or None,
                        geometrias_invalidas=invalidos, fechas_metadata=metadatos,
                        comparacion_temporal='BLOQUEADA: CRS incompletos; clase ZU/AH y cobertura histórica no homologadas')
            auditoria.append(item)
            if serie != 'V':
                continue
            crs = CRS.from_wkt(wkt)
            assert crs.is_projected and crs.axis_info[0].unit_name.lower() in ('metre', 'meter')
            # El centro procede de la envolvente del propio SHP, no de coordenadas inventadas.
            xmin, ymin, xmax, ymax = lector.bbox
            lon, lat = Transformer.from_crs(crs, crs.geodetic_crs, always_xy=True).transform((xmin+xmax)/2, (ymin+ymax)/2)
            equivalente = ProjectedCRS(name='LAEA del ámbito F16-10',
                conversion=LambertAzimuthalEqualAreaConversion(lat, lon), geodetic_crs=crs.geodetic_crs)
            proyectar = Transformer.from_crs(crs, equivalente, always_xy=True)
            assert proyectar.accuracy == 0
            grupos = defaultdict(list)
            etiquetas = {}
            reparaciones = []
            for r in registros:
                a = r.record.as_dict()
                original = shape(r.shape.__geo_interface__)
                g = make_valid(original)
                if not original.is_valid:
                    reparaciones.append(dict(clase=a[clave],objeto=a.get('OBJECTID'),
                        metodo='GEOS make_valid, solo copia derivada',
                        diferencia_area_plana_origen_m2=g.area-original.area))
                g = transform(proyectar.transform, g)
                assert g.is_valid
                grupos[a[clave]].append(g)
                etiquetas[a[clave]] = next((a[k] for k in ('OTROS', 'TIP_VEG', 'TIP_INFO') if a.get(k) and a[k] != 'NO APLICABLE'), a[clave])
            uniones = {k: union_all(v) for k,v in grupos.items()}
            mascara = union_all(list(uniones.values()))
            suma = sum(g.area for g in uniones.values())
            assert abs(suma - mascara.area) / mascara.area < 1e-8, 'Clases superpuestas'
            # El periodo y publicación se extraen de los metadatos originales.
            meta_v = next(b for n,b in miembros(p.read_bytes()) if n.endswith('metadatos/serieV.txt'))
            texto = meta_v.decode('cp1252')
            periodo = re.search(r'Fecha de Actualización de Datos\s*([0-9]{4}-[0-9]{4})', texto)
            assert periodo, 'Falta periodo documentado'
            item.update(proyeccion_area=equivalente.to_wkt(), reparaciones=reparaciones, mascara='Unión de geometrías de la carta F16-10 serie V',
                        area_mascara_km2=mascara.area/1e6, solape_clases_m2=suma-mascara.area)
            json_salida(PROCESADOS / 'mascara_f16_10_laea.geojson',
                         dict(type='Feature', properties={'crs_wkt': equivalente.to_wkt(), 'ambito':'Carta F16-10, no municipio'},
                              geometry=mapping(mascara)))
            for k,g in sorted(uniones.items()):
                finales.append(dict(serie=serie, periodo_referencia=periodo.group(1),
                    ambito='Carta F16-10 Mérida; no ciudad ni municipio',
                    tipo_resultado='alternativa_transversal_sin_crecimiento',
                    clase_original=k, descripcion=etiquetas[k], poligonos_originales=clases[k],
                    area_km2=f'{g.area/1e6:.9f}', area_ambito_km2=f'{mascara.area/1e6:.9f}',
                    porcentaje_ambito=f'{100*g.area/mascara.area:.9f}', unidad='km2_y_porcentaje',
                    fuente_id=fuente['fuente_id'], fecha_corte=periodo.group(1)))
    assert len(auditoria) == len(SERIES) and finales
    json_salida(PROCESADOS / 'auditoria_cinco_series.json', auditoria)
    csv_salida(DATOS / 'escena-2.csv', finales)
    return dict(estado='condicionada', filas=len(finales),
                metodo='Alternativa transversal serie V; clasificación original; proyección equivalente LAEA con mismo datum',
                bloqueo='No permite titular crecimiento urbano de Mérida; serie histórica bloqueada')
