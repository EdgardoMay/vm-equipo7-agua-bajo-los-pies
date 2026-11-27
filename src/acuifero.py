"""Reconstrucción del 3105; profundidad sin diccionario se conserva solo en laboratorio."""
from collections import Counter
import json
import statistics
from comun import entrada, capas, csv_salida, json_salida, DATOS, PROCESADOS


def ejecutar():
    p, fuente = entrada('red_piezometrica.zip')
    for _, lector, _ in capas(p):
        originales = [r.as_dict() for r in lector.iterRecords()]
    filtrados = [r for r in originales if str(r['CVE_ACUI']).zfill(4) == '3105']
    ids = [r['NUM_POZO'] for r in filtrados]
    assert len(ids) == len(set(ids)), 'Pozos duplicados'
    campos = sorted(k for k in filtrados[0] if k.startswith('PNE_'))
    assert filtrados and campos
    reconstruccion = [{k:v for k,v in r.items() if k not in ('NOM_POZO','LATITUD','LONGITUD')} for r in filtrados]
    csv_salida(PROCESADOS / 'pozos_3105_corregidos.csv', reconstruccion)
    profundidad = []
    salida = []
    for campo in campos:
        anio = int(campo.split('_')[1])
        presentes = [r[campo] for r in filtrados if r[campo] is not None]
        assert all(isinstance(v,(float,int)) for v in presentes)
        profundidad.append(dict(codigo_acuifero='3105', anio=anio, pozos_red=len(filtrados),
            pozos_con_lectura=len(presentes), pozos_sin_lectura=len(filtrados)-len(presentes),
            mediana_pne=statistics.median(presentes) if presentes else '',
            unidad='UNIDAD_PNE_PENDIENTE_DICCIONARIO', referencia_vertical='PENDIENTE',
            fuente_id=fuente['fuente_id']))
        for indicador, valor, unidad in [('pozos_con_lectura',len(presentes),'pozos'),
                                       ('cobertura_lecturas',100*len(presentes)/len(filtrados),'porcentaje')]:
            salida.append(dict(indicador=indicador, territorio='Península de Yucatán',
                nivel_geografico='acuifero', codigo_territorial='3105', anio=anio,
                unidad=unidad, valor=f'{valor:.9f}', n_observaciones=len(presentes),
                universo_pozos=len(filtrados), metodo='Conteo PNE no nulo; sin imputación',
                fuente_id=fuente['fuente_id'], fecha_corte='2025 (edición de red; observación por año)'))
    csv_salida(PROCESADOS / 'profundidad_3105_condicionada.csv', profundidad)
    # El balance se toma del original F1, no de una tabla de Internet.
    p, balance_fuente = entrada('disponibilidad_agua_subterranea.zip')
    for _,lector,_ in capas(p):
        balance = [r.as_dict() for r in lector.iterRecords() if str(r.as_dict()['CLV_ACUI']).zfill(4)=='3105']
    assert len(balance)==1
    b=balance[0]
    assert abs(b['RECARGA_TO']-b['DESCARGA_N']-b['VEAS']-(b['DMA_POSITI']+b['DMA_NEGATI'])) < 1e-6
    assert abs(sum(b[k] for k in ['VCAS','VEALA','VAPTYR','VAPRH'])-b['VEAS']) < 1e-6
    for indicador,col in [('recarga_media_anual','RECARGA_TO'),('descarga_natural_comprometida','DESCARGA_N'),
                          ('volumen_extraccion_balance_veas','VEAS'),('volumen_concesionado_asignado','VCAS'),
                          ('disponibilidad_media_anual','DMA_POSITI')]:
        salida.append(dict(indicador=indicador,territorio='Península de Yucatán',nivel_geografico='acuifero',
            codigo_territorial='3105',anio=2022,unidad='hm3_por_anio',valor=f'{b[col]:.9f}',
            n_observaciones='',universo_pozos='',metodo='Balance administrativo publicado 2023; no aforo directo',
            fuente_id=balance_fuente['fuente_id'],fecha_corte='2022-12-30 (publicación 2023-11-09)'))
    p,presion_fuente=entrada('SINA_gradoPresion_RHA_2023_raw.json')
    presiones=json.loads(p.read_text())
    assert len({r['clvrha'] for r in presiones})==len(presiones)
    for r in presiones:
        valor=100*r['voltotal']/r['aguarenov']
        assert r['aguarenov']>0 and round(valor,2)==r['grado']
        salida.append(dict(indicador='grado_presion_hidrica_rha',territorio=r['rha'],
            nivel_geografico='region_hidrologico_administrativa',codigo_territorial=r['clvrha'],
            anio=r['anio'],unidad='porcentaje',valor=f'{valor:.9f}',n_observaciones='',universo_pozos='',
            metodo='100 × voltotal / aguarenov; contexto RHA, no presión exclusiva del acuífero',
            fuente_id=presion_fuente['fuente_id'],fecha_corte=str(r['anio'])))
    csv_salida(DATOS / 'escena-3.csv',salida)
    json_salida(PROCESADOS/'auditoria_acuifero.json',dict(pozos_nacionales=len(originales),
        pozos_3105=len(filtrados),por_entidad=dict(Counter(r['NOM_EDO'] for r in filtrados)),
        lecturas_anuales=profundidad, balance_3105=b,
        profundidad_booklet='EXCLUIDA hasta confirmar unidad y referencia vertical primaria',
        geometria_balance='No usada: discrepancia .prj/.qmd',
        presion='Solo RHA, nunca etiquetada acuífero 3105'))
    return dict(estado='condicionada',filas=len(salida),pozos_3105=len(filtrados),
                metodo='3105 exacto; cobertura, balance y contexto RHA separados',
                bloqueo='Profundidad absoluta fuera del CSV booklet hasta diccionario; licencia CONAGUA pendiente de revisión final')
