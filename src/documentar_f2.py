"""Documentación y linaje derivados de la ejecución F2 y sus comprobaciones."""
import csv
import hashlib
import json
from pathlib import Path
from comun import RAIZ, REPO, LAB, DATOS, tabla, sha


def guardar_csv(path, filas, campos):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=campos,lineterminator='\n')
        w.writeheader();w.writerows(filas)


def main():
    run=json.loads((LAB/'logs/f2/ultima_ejecucion.json').read_text())
    fuentes={r['fuente_id']:r for r in tabla(REPO/'docs/catalogo_fuentes.csv')}
    profundidad=tabla(LAB/'processed/f2/profundidad_3105_condicionada.csv')
    prueba=LAB/'logs/f2/prueba_visor.json'
    visor=json.loads(prueba.read_text()) if prueba.exists() else {'resultado':'PENDIENTE'}
    docs=REPO/'docs'
    texto="""# Fuentes y procedimientos · El agua bajo los pies

Entradas numéricas y geométricas: exclusivamente archivos recuperados en F1.
No se descargaron datasets nuevos en F2. La consulta del acuerdo DOF se usó para
definiciones, unidad y corte del balance, sin copiar cifras nuevas.

## Escena 1 · destino del drenaje · lista

Censo de Población y Vivienda INEGI 2020, Excel nacional, hoja 14.
Seleccionar las dos filas Total/Total para México y Yucatán. Unidad: viviendas
particulares habitadas; porcentaje sobre total de viviendas de cada territorio.
Seis categorías excluyentes: red pública, fosa/tanque séptico, barranca/grieta,
río/lago/mar, sin drenaje y no especificado. Red+fosa+otros con drenaje = subtotal;
subtotal+sin drenaje+no especificado = denominador. México incluye Yucatán.
Fosa séptica no equivale a alcantarillado ni demuestra tratamiento.
Porcentaje = 100 × viviendas / viviendas_total; conservar precisión y redondear
solo al presentar. No usar los porcentajes redondeados del derivado como entrada.
Referencia 2020; elaboración del tabulado 25/01/2021. Libre uso INEGI con atribución.
Script: src/drenaje.py.

## Escena 2 · alternativa transversal · condicionada editorialmente

La serie histórica I–V queda bloqueada: I/III/IV no traen CRS específico de
distribución, hay metadata genérica de otro sistema y no se justificó equivalencia
temporal de ZU/AH ni el límite de la ciudad. No se inventó un CRS ni un municipio.

El CSV contiene las clases originales de la SERIE V en toda la carta F16-10
Mérida, NO el municipio ni la ciudad. Periodo de actualización 2010–2011 extraído
del texto interno; trabajo de campo 2012; publicación referida en metadata 2013.
Es una alternativa final para describir cobertura cartografiada, NO una tasa de
crecimiento. Debe cambiarse la pregunta y el título de esta escena al usarla.

Máscara: unión de los polígonos de la carta V. No se dibuja una máscara ficticia.
Usar WKT .prj específico (ITRF1992 / UTM16N), en lugar de la descripción nacional
Lambert. Para áreas se transforma a Lambert Azimutal Equivalente, centrada en
la envolvente del propio archivo y con el MISMO datum; operación sin ballpark.
Se valida y disuelve por clase, se comprueba ausencia de doble conteo y se calcula
área/1e6 en km² y 100 × área_clase/área_máscara. Se reparó una geometría inválida
en la copia con GEOS make_valid; el detalle y diferencia de área están en el
informe local. El original no cambió.

Escala 1:250,000: las cifras son superficie cartografiada, no detalle catastral
ni medición por colonia. Los decimales del CSV no indican exactitud de campo.
ZU y AH se conservan separados; no se homologan retroactivamente.
Script: src/urbano.py. Libre uso INEGI, atribuir producto y periodo.

## Escena 3 · acuífero 3105 y contexto RHA · condicionada

La red se reconstruye desde SHP, filtro EXACTO CVE_ACUI=3105; se verifica identidad
única por NUM_POZO. No se utiliza el derivado incorrecto de 505 pozos.
Cada año: pozos_con_lectura = conteo PNE no nulo; cobertura = 100 × conteo / pozos
de la red del 3105. La red no es un censo exhaustivo de todas las extracciones;
cobertura de lecturas no es disponibilidad ni grado de presión.

El CSV del booklet incluye conteos/cobertura, balance administrativo y presión
regional en filas DIFERENCIADAS. No contiene medianas de profundidad absoluta:
el diccionario de PNE y su referencia vertical no quedó confirmado en los
originales F1. Las medianas reales sin imputación están en el laboratorio, con
unidad pendiente, y NO están congeladas para el booklet. No se infiere tendencia
comparando muestras anuales cambiantes. A falta de diccionario, F3 no debe
añadir la profundidad absoluta a la ficha.

Balance 3105: recarga, descarga natural comprometida, VEAS, volumen concesionado
VCAS y disponibilidad. Unidad hm³/año, equivalente a millones de m³ anuales.
Corte administrativo 30/12/2022, publicación 09/11/2023; no es medición 2023.
Recarga − descarga natural comprometida − VEAS = disponibilidad. VEAS suma
VCAS+VEALA+VAPTYR+VAPRH; VCAS solo no representa todo VEAS. VEAS es el término
del balance administrativo; no se presenta como aforo directo de extracción.
No se usan sus geometrías: persiste discrepancia .prj/.qmd.

Definiciones/corte consultados (sin incorporar nuevos datos):
[Acuerdo DOF 09/11/2023](https://dof.gob.mx/nota_detalle_popup.php?codigo=5708074).

Presión SINA 2023: 100 × voltotal / aguarenov, verificada frente a grado a dos
decimales. Siempre nivel region_hidrologico_administrativa y código RHA, nunca
código 3105. La RHA XII abarca un contexto hídrico mayor y este porcentaje no se
atribuye al acuífero. No se publican los volúmenes del JSON sin diccionario de
unidades. Las filas de balance/RHA dejan n_observaciones y universo_pozos vacíos
por NO APLICAR, no por cero. PNE nulo no se imputa y cero no se elimina.
Fecha de edición de red 2025 no implica lecturas de todos los pozos en 2025.

Script: src/acuifero.py. Origen CONAGUA; copias del commit GitHub fijado, con
hash coincidente. El servidor oficial devolvió 403 en F1. Licencia específica
CONAGUA sigue pendiente de revisión antes de publicar en un servicio externo;
no se declara el producto íntegramente PUBLICABLE.

## Diccionario y consumo

CSV UTF-8, coma, punto decimal; códigos territoriales son cadenas.
escena-1: viviendas entero; viviendas_total entero; porcentaje numérico 0–100.
escena-2: area_km2 y porcentaje_ambito numéricos; periodo es intervalo, no año.
escena-3: valor numérico; agrupar por indicador, unidad y nivel_geografico;
NO combinar metros, porcentajes y hm³ en un eje. Vacío significa no aplica,
excepto archivos condicionados de laboratorio que documentan faltantes.
Los ID de fuente enlazan al catálogo; no se incluyen coordenadas de pozos.

## Entradas efectivamente usadas y hashes

"""
    texto+='| ID | Archivo original | URL original | SHA-256 |\n|---|---|---|---|\n'
    for r in run['entradas']:
        f=fuentes[r['fuente_id']]
        texto+='| '+r['fuente_id']+' | '+Path(r['ruta']).name+' | '+f['url_oficial']+' | '+r['sha256']+' |\n'
    texto+="""

NASA y OpenTopography son una sola captura. El recurso pequeño del visor es
una adaptación CC BY 4.0 con crédito Britton/NASA/OpenTopography y financiación
UC_BearcatAI_2025. Su selección, tamaño y transformación están en la documentación
del visor, no se usa como evidencia estadística de profundidad del acuífero.

## Reproducción y congelación

Desde la raíz del workspace:

    laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/ejecutar_f2.py
    laboratorio_local/.venv_f2/bin/python -B -m unittest discover -s repo_publicable/tests -v
    laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/documentar_f2.py

Los hashes de resultados están en docs/productos_f2.csv y el manifiesto local
logs/f2/ultima_ejecucion.json. Son las salidas deterministas de esta selección
documentada, no una declaración de publicación ni un permiso de cambio posterior
al corte. Las escenas condicionadas deben resolverse editorialmente antes de
cerrar la ficha; la comparación temporal original sigue bloqueada.
"""
    (DATOS/'FUENTES.md').write_text(texto,encoding='utf-8')
    estado=[]
    for k,r in run['resultados'].items():
        estado.append(dict(producto=k,estado='verificada_local' if k=='lidar' and visor['resultado']=='APROBADO' else r['estado'],registros=r.get('filas',r.get('puntos','')),
            metodo=r['metodo'],pendiente=r.get('bloqueo','')))
    guardar_csv(docs/'estado_f2.csv',estado,list(estado[0]))
    productos=[dict(r) for r in run['salidas'] if r['ruta'].startswith('repo_publicable/')]
    for r in productos:r.setdefault('filas','')
    guardar_csv(docs/'productos_f2.csv',productos,['ruta','sha256','bytes','filas'])
    # Estado de fuentes: se agrega evidencia, no se borra la auditoría F1.
    for sid in run['entradas']:
        f=fuentes[sid['fuente_id']]
        if f['fuente_id'] in ('R076','R081','R082','R083','R161','LIDAR_OT_L1S446'):
            f['estado_validacion']='TRANSFORMADA'
        if f['fuente_id']=='R081':
            f['fecha_corte']='2022-12-30 (corte del balance; DOF 5708074)'
            f['fecha_publicacion']='2023-11-09'
        if f['fuente_id']=='R161':
            f['fecha_corte']='2010-2011 (actualización de datos; metadata interna)'
        nota='F2: '+run['ejecucion_id']+'; alcance en docs/informe_f2.md; sin declaración PUBLICABLE'
        if nota not in f['observaciones']:f['observaciones']+=' | '+nota
    lista=list(fuentes.values())
    guardar_csv(docs/'catalogo_fuentes.csv',lista,list(lista[0]))
    matriz=tabla(docs/'matriz_cobertura_fuentes.csv')
    for r in matriz:
        if r['categoria_cobertura']=='lidar_ar':
            r['observaciones']='F2: NASA/OT misma captura; reducción real y visor probados. INEGI fotogramétrico independiente. Heidelberg sin malla descargada. Siguen 2/3 familias con geometría abierta.'
    guardar_csv(docs/'matriz_cobertura_fuentes.csv',matriz,list(matriz[0]))
    linaje=tabla(docs/'linaje_datos.csv')
    version=hashlib.sha256(json.dumps(run['codigo_sha256'],sort_keys=True).encode()).hexdigest()
    deps={'escena-1.csv':['R076'],'escena-2.csv':['R161'],'escena-3.csv':['R081','R082','R083'],
          'auditoria_cinco_series.json':['R161','R162','R163','R164','R165'],
          'mascara_f16_10_laea.geojson':['R161'],'pozos_3105_corregidos.csv':['R082'],
          'profundidad_3105_condicionada.csv':['R082'],'auditoria_acuifero.json':['R081','R082','R083']}
    entradas={r['fuente_id']:r for r in run['entradas']}
    nuevas=[]
    for out in run['salidas']:
        for sid in deps.get(Path(out['ruta']).name,['LIDAR_OT_L1S446']):
            inp=entradas[sid]
            nuevas.append(dict(ejecucion_id=run['ejecucion_id'],fecha_utc=run['fecha_utc'],
                dataset_entrada=inp['ruta'],sha256_entrada=inp['sha256'],script_transformacion='repo_publicable/src/ejecutar_f2.py',
                version_codigo='sha256_conjunto:'+version,parametros=json.dumps(run['resultados'],ensure_ascii=False),
                ambiente='Python '+run['python']+'; src/requirements-f2.txt; versiones y hashes por módulo en manifiesto',
                dataset_salida=Path(out['ruta']).name,sha256_salida=out['sha256'],ubicacion_salida=out['ruta'],
                prueba_validacion='tests/test_f2.py; SHA, esquema, fórmulas, geometrías o pertenencia exacta de puntos',
                resultado='TRANSFORMADA_CON_LIMITES',observaciones='Ver FUENTES.md y estado_f2.csv; no implica publicación'))
    existentes={(r['ejecucion_id'],r['dataset_entrada'],r['ubicacion_salida']) for r in linaje}
    linaje.extend(r for r in nuevas if (r['ejecucion_id'],r['dataset_entrada'],r['ubicacion_salida']) not in existentes)
    guardar_csv(docs/'linaje_datos.csv',linaje,list(linaje[0]))
    informe="""# Resultado F2 · 26 de noviembre de 2026

Se aplicó el alcance F2 autorizado por el usuario (ETL y prueba LiDAR); las
gráficas completas D3 son F3 en esta secuencia. Se releyeron instrucciones y
evidencia F1; sigue vigente V4 por confirmación anterior. Plan_Booklet_V3.pdf
no está disponible. No se modificaron raw, .git ni el repositorio remoto.

"""
    informe+='| Producto | Estado | Filas/puntos | Límite |\n|---|---|---:|---|\n'
    for r in estado:informe+='| '+r['producto']+' | '+r['estado']+' | '+str(r['registros'])+' | '+r['pendiente']+' |\n'
    informe+="""

La escena 1 está lista. La serie de crecimiento I–V está bloqueada; se entrega
una alternativa transversal real V para carta F16-10, no crecimiento de Mérida.
La escena 3 reconstruye 3105 y permite cobertura, balance y contexto RHA;
profundidad absoluta sigue solo en laboratorio por falta de diccionario.

El filtro exacto produce """+str(run['resultados']['escena_3']['pozos_3105'])+""" pozos.
En el último año de edición, """+profundidad[-1]['anio']+""", hay """+profundidad[-1]['pozos_con_lectura']+""" lecturas y """+profundidad[-1]['pozos_sin_lectura']+""" ausencias. La cobertura anual no implica tendencia
del nivel. Las medianas están calculadas sin imputación, pero no se promueven
a cifra de ficha mientras falte unidad/referencia vertical de la variable.

## Pruebas y reproducibilidad

La evidencia de tests se conserva en laboratorio_local/logs/f2/pruebas_datos.txt.
Incluye hashes de los 50 raw de F1, fuente original y fórmulas independientes,
sumas de territorios, duplicados, restricciones de ámbito, concordancia de
presión, identidad del balance y correspondencia de TODOS los puntos reducidos.
La segunda ejecución compara hashes de productos para verificar determinismo.
El resultado de navegador se conserva en prueba_visor.json, junto a capturas.
Resultado del navegador: """+visor['resultado']+""".

La primera ejecución de unittest falló por una variable de clase llamada run
que ocultaba el método del framework; se corrigió a manifiesto y se repitieron
los tests. Chromium necesitó bibliotecas NSS/NSPR: se extrajeron localmente,
sin instalar paquetes del sistema. Un índice Ubuntu obsoleto devolvió 404;
se recuperó la versión base disponible. Ningún intento fallido se contó
como una prueba aprobada.

## Archivos y ejecución

CSV finales de selección documentada en booklet/datos/; explicación y URLs en
booklet/datos/FUENTES.md. Scripts en src/, tests en tests/, dependencias fijadas
en src/requirements-f2.txt. Logs, copias F1 del catálogo/linaje, geometrías
intermedias, 413 pozos corregidos y profundidad condicionada permanecen en
laboratorio_local/. No se descargaron datasets nuevos.

    laboratorio_local/.venv_f2/bin/python -B repo_publicable/src/ejecutar_f2.py
    laboratorio_local/.venv_f2/bin/python -B -m unittest discover -s repo_publicable/tests -v

Para abrir el visor, desde la raíz:

    python3 -m http.server 8000 --bind 127.0.0.1 --directory repo_publicable/visor_lidar

Visitar http://127.0.0.1:8000/ y detener el servidor con Ctrl+C al terminar.
El visor no depende de CDN ni necesita nuevos datos. No abrir mediante file://.
La prueba automatizada arranca y cierra su propio servidor local.

## Preparación de F3

Usar escena 1 para ficha/D3. Decidir entre la alternativa transversal de escena 2
y resolver CRS, homologación y máscara oficial para restaurar la pregunta de
crecimiento. Para profundidad del acuífero, obtener diccionario primario; no
convertir una mediana condicionada en cifra definitiva. Revisar licencia CONAGUA
antes de publicación externa. El balance y la presión llevan años/ámbitos
separados y no deben mezclarse en un eje.

Mantener pendiente la tercera familia LiDAR/3D con geometría abierta:
NASA/OpenTopography son un levantamiento; INEGI es fotogrametría independiente;
Heidelberg tiene licencia y acceso confirmados, pero la malla grande sigue
sin descargar. No se implementó AR.

Falta autorización de publicación en main oficial o aceptación escrita de URL
sustituta por TI/Visualización, respaldo externo del laboratorio y, en F3,
ficha final, escenas D3 y comprobación HTTP de entrega. No se hizo push, git init,
registro de sitio ni remoto nuevo. F2 termina aquí.
"""
    (docs/'informe_f2.md').write_text(informe,encoding='utf-8')
    diario=docs/'diario_validaciones.md'
    seccion='\n\n## F2 · '+run['ejecucion_id']+'\n\n'
    seccion+='Entorno virtual local creado, lectores F1 fijados y pyproj/shapely/playwright instalados solo ahí. ETL ejecutada con src/ejecutar_f2.py; resultados y comandos en informe_f2.md. '
    seccion+='Pruebas en tests/test_f2.py y src/probar_visor.py; hashes/ambiente/entradas/salidas en laboratorio_local/logs/f2/ultima_ejecucion.json. '
    seccion+='No se modificaron originales ni sistema; sin publicación. Informe de reparación de geometría y restricciones de PNE conservados.\n'
    if run['ejecucion_id'] not in diario.read_text():diario.write_text(diario.read_text()+seccion,encoding='utf-8')
    print('Documentación, catálogo y linaje F2 actualizados; visor:',visor['resultado'])


if __name__=='__main__':
    main()
