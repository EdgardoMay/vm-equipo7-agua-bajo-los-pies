"""Ajustes F5-A sobre la revisión vigente; nunca modifica los tres CSV."""
import json
import re
from pathlib import Path
from auditoria_f4 import REPO,sha,tabla


def main():
    originales={f'booklet/datos/escena-{n}.csv':sha(REPO/f'booklet/datos/escena-{n}.csv') for n in (1,2,3)}
    p=REPO/'booklet/graficas/escenas.js';s=p.read_text()
    bloque=""" const limites=D.geoBounds(encuadre);
 const dentro=r=>r.xy[0]>=limites[0][0]&&r.xy[0]<=limites[1][0]&&r.xy[1]>=limites[0][1]&&r.xy[1]<=limites[1][1];
 const detalle=puntos.filter(dentro),conDetalle=detalle.filter(r=>r.con).length;
"""
    if 'pozos del detalle tienen lectura' not in s:
        assert bloque in s
        s=s.replace(bloque,'')
        punto=" const svg=preparar(el,`${fmt(con,0)} de ${fmt(total,0)} pozos de la red tienen lectura en ${anio}`,"
        s=s.replace(punto,bloque+" const svg=preparar(el,`${fmt(conDetalle,0)} de ${fmt(detalle.length,0)} pozos del detalle tienen lectura en ${anio}`,")
    viejo=" const svg=preparar(el,`${fmt(n,0)} de ${fmt(total,0)} pozos tienen lectura en ${ultimo.anio}`,\n  `Acuífero 3105 Península de Yucatán · pozos de la red y registros PNE no nulos · edición ${ultimo.anio}`,540);"
    nuevo=""" const dma=rows.find(r=>r.indicador==='disponibilidad_media_anual'&&r.codigo_territorial==='3105');
 if(!dma||dma.unidad!=='hm3_por_anio'||dma.fuente_id!=='R081')throw Error('Disponibilidad sin unidad, ámbito o fuente válidos.');
 const corte=dma.fecha_corte.slice(0,10).split('-').reverse().join('/');
 const publicacion=dma.fecha_corte.match(/publicación ([0-9-]+)/)[1].split('-').reverse().join('/');
 const svg=preparar(el,`${fmt(valor(dma.valor))} hm³/año de disponibilidad administrativa`,
  `Acuífero 3105 · corte ${corte}, publicado ${publicacion}. Volumen de extracción de aguas subterráneas (VEAS): término administrativo, no aforo directo. Lecturas de la red: ${ultimo.anio}.`,540);"""
    s=s.replace(viejo,nuevo)
    s=s.replace('`Con lectura: ${fmt(n,0)} (${fmt(porc)} %)`','`Con lectura: ${fmt(n,0)} de ${fmt(total,0)} (${fmt(porc)} %)`')
    s=s.replace("return {cifra:porc,cifra_formateada:fmt(porc)+' %',unidad:'porcentaje_de_red',fuente_id:'R082',", "return {disponibilidad_administrativa:valor(dma.valor),fecha_corte_balance:dma.fecha_corte,cifra:porc,cifra_formateada:fmt(porc)+' %',unidad:'porcentaje_de_red',fuente_id:'R082',")
    p.write_text(s)
    intro='¿Para quién está creciendo Mérida? Su relieve relativamente plano y su subsuelo kárstico hacen relevante mirar el drenaje y la información del acuífero. Una fosa cuenta como drenaje censal, pero no equivale a red pública; un pozo identificado no siempre tiene lectura. Aquí no se cuantifica la infiltración de lluvia ni se deduce contaminación a partir del LiDAR.'
    p=REPO/'booklet/index.html';s=p.read_text();s=re.sub(r'<p class="entrada">.*?</p>',lambda _:f'<p class="entrada">{intro}</p>',s,flags=re.S)
    if 'id="qr-lidar"' not in s:
        s=s.replace('<div class="anexo">','<div id="qr-lidar" class="qr-lidar" hidden></div><div class="anexo">')
        s=s.replace('</body>', '<script src="assets/qr-lidar.js"></script></body>')
    p.write_text(s)
    filas=tabla(REPO/'booklet/datos/escena-3.csv')
    dma=next(r for r in filas if r['indicador']=='disponibilidad_media_anual' and r['codigo_territorial']=='3105')
    assert dma['unidad']=='hm3_por_anio' and dma['fecha_corte']=='2022-12-30 (publicación 2023-11-09)'
    p=REPO/'booklet/ficha.md';s=p.read_text();a=s.index('## Entrada narrativa');b=s.index('## Tres cifras',a)
    s=s[:a]+'## Entrada narrativa\n\n'+intro+'\n\n'+s[b:]
    s=s.replace('2. **Dónde hay lectura.**','2. **Tres de 61 en el detalle cartográfico.**')
    s=s.replace('3. **La red observada es parcial.**',f"3. **{float(dma['valor']):,.1f} hm³/año de disponibilidad administrativa.**")
    s=s.replace('El balance es administrativo; VEAS no es aforo directo.','El volumen de extracción de aguas subterráneas (VEAS) es un término del balance administrativo, no un aforo directo.')
    a=s.index('## Revisión editorial y fuentes')
    s=s[:a]+'''## Revisión editorial y fuentes

Se recibió nueva retroalimentación del Data Visualization Team sobre la revisión
reciente. Se aplican títulos diferentes para detalle (3 de 61) y conjunto regional
(31 de 413), sin cambiar los CSV ni sus ámbitos. Integración pendiente de revisión editorial final; no se declara aprobación
final o publicación concluida. Ver docs/retroalimentacion_f5a.md.

LiDAR es el apoyo principal enlazable por QR futuro; Hells Bells permanece como
enlace secundario en el visor. Pendiente coordinar con Data Visualization la
secuencia del booklet integrado para evitar dos visualizaciones 3D consecutivas.
No se ha enviado mensaje ni se conoce el orden final de los demás capítulos.

El dato de disponibilidad administrativa se verifica en escena-3.csv, R081,
corte 30/12/2022 y publicación 09/11/2023. No es extracción efectiva, recarga,
profundidad o suministro disponible en cada localidad.
Fuentes y cálculos: datos/FUENTES.md. La preparación de F5-A se reproduce con
src/preparar_f5a.py después de la generación editorial. QR pendiente de URL
pública estable en F5-B; no se codifica una dirección hipotética.
'''
    p.write_text(s)
    p=REPO/'booklet/datos/FUENTES.md';s=p.read_text().replace('Balance: recarga, descarga natural comprometida, VEAS, VCAS y disponibilidad.','Balance: recarga, descarga natural comprometida, volumen de extracción de aguas subterráneas (VEAS), VCAS y disponibilidad.')
    marca='\n## F5-A · presentación y contexto\n';s=s.split(marca)[0]+marca+f'''
Los tres CSV conservan sus hashes. Disponibilidad administrativa: {dma['valor']}
hm³/año; presentación a un decimal: {float(dma['valor']):,.1f}. Fuente R081,
fecha_corte literal: {dma['fecha_corte']}. No es agua físicamente almacenada
ni extracción medida. Escena 2 destaca 3 de 61 del detalle y mantiene el total
regional 31 de 413; los encuadres y posiciones generalizadas no cambian.

Contexto del relieve: [CONAGUA, estudio técnico del 3105, sección 3.2]
(https://sidof.segob.gob.mx/notas/docFuente/5312870), planicie norte peninsular.
Es contexto cualitativo, no un nuevo indicador de pendiente de Mérida ni prueba
LiDAR de contaminación. No se adopta una afirmación de infiltración total de lluvia.
''';s=s.replace('[CONAGUA, estudio técnico del 3105, sección 3.2]\n(', '[CONAGUA, estudio técnico del 3105, sección 3.2](');p.write_text(s)
    for nombre in ('booklet/README.md','visor_lidar/README.md'):
        p=REPO/nombre;s=p.read_text()
        s=re.sub(r'https?://(?:127\.0\.0\.1|localhost)(?::\d+)?[^\s`<]*','la entrada HTML del módulo',s)
        s=s.replace('--bind 127.0.0.1','')
        p.write_text(s)
    p=REPO/'visor_lidar/index.html';s=p.read_text().replace('02 · Cenote y vulnerabilidad','Referencia secundaria · Hells Bells')
    if 'class="secundario" href="cenote.html"' not in s:s=s.replace('href="cenote.html"','class="secundario" href="cenote.html"')
    p.write_text(s)
    css=REPO/'visor_lidar/visor.css';s=css.read_text()
    if '.modulos .secundario' not in s:s+='\n.modulos .secundario{font-size:.85rem;background:transparent;border-style:dashed;font-weight:400}\n'
    css.write_text(s)
    for ruta,digest in originales.items():assert sha(REPO/ruta)==digest
    (REPO/'.nojekyll').touch()
    (REPO/'docs/evidencias_f5a/datos_preservados.json').write_text(json.dumps(originales,indent=2)+'\n')
    print(json.dumps(dict(disponibilidad=float(dma['valor']),unidad=dma['unidad'],corte=dma['fecha_corte'],csv_sin_cambios=True),ensure_ascii=False))


if __name__=='__main__':main()
