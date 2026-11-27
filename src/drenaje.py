"""Censo: seis destinos terminales, sin subtotales duplicados."""
from decimal import Decimal
import openpyxl
from comun import entrada, csv_salida, DATOS


def ejecutar():
    p, fuente = entrada('cpv2020_b_eum_16_vivienda.xlsx')
    libro = openpyxl.load_workbook(p, read_only=True, data_only=True)
    hoja = libro['14']
    assert 'lugar de desalojo' in str(hoja['A4'].value).lower()
    assert hoja['F10'].value == 'Red pública'
    assert hoja['G10'].value == 'Fosa o tanque séptico'
    destinos = [('red_publica', 5), ('fosa_tanque_septico', 6), ('barranca_grieta', 7),
                ('rio_lago_mar', 8), ('sin_drenaje', 9), ('no_especificado', 10)]
    territorios = {'Estados Unidos Mexicanos': ('México', '00'), '31 Yucatán': ('Yucatán', '31')}
    filas = []
    for r in hoja.iter_rows(values_only=True):
        if r[0] not in territorios or r[1:3] != ('Total', 'Total'):
            continue
        assert all(isinstance(v, int) and v >= 0 for v in r[3:11])
        assert sum(r[5:9]) == r[4] and r[4] + r[9] + r[10] == r[3]
        territorio, clave = territorios[r[0]]
        for destino, columna in destinos:
            porcentaje = Decimal(r[columna]) * 100 / Decimal(r[3])
            filas.append(dict(territorio=territorio, codigo_territorial=clave, anio=2020,
                              destino_drenaje=destino, viviendas=r[columna], viviendas_total=r[3],
                              porcentaje=f'{porcentaje:.9f}', unidad='viviendas_y_porcentaje',
                              fuente_id=fuente['fuente_id'], fecha_corte='2020'))
    libro.close()
    assert len(filas) == len(territorios) * len(destinos)
    csv_salida(DATOS / 'escena-1.csv', filas)
    return dict(estado='lista', filas=len(filas), metodo='Excel nacional hoja 14; Total/Total; seis destinos terminales')
