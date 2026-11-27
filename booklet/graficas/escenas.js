const D = window.d3;
if (!D || D.version !== '7.9.0') throw new Error('Se requiere D3 7.9.0.');
const C = {morado:'#600d8b',oro:'#ed9f22',gris:'#9ca3af',tinta:'#17121d'};
const fmt = (x,n=1)=>new Intl.NumberFormat('es-MX',{minimumFractionDigits:n,maximumFractionDigits:n}).format(x);
const valor = x=>{const v=Number(x);if(x===''||!Number.isFinite(v))throw Error('Valor numérico inválido');return v;};
const texto = (g,x,y,t,clase='etiqueta')=>g.append('text').attr('x',x).attr('y',y).attr('class',clase).text(t);
window.evidenciaBooklet = window.evidenciaBooklet || {};

function preparar(el,titulo,subtitulo,alto){
 el.querySelector('h2').textContent=titulo;
 el.querySelector('.subtitulo').textContent=subtitulo;
 const svg=D.select(el.querySelector('svg')).attr('viewBox',`0 0 1000 ${alto}`).attr('role','img');
 svg.selectAll('*').remove();svg.append('title').text(titulo);
 svg.append('desc').text(subtitulo+'. Todas las cifras principales tienen etiquetas visibles.');
 return svg;
}
function eje(g,escala,y,formato){
 const a=g.append('g').attr('class','eje').attr('transform',`translate(0,${y})`).call(D.axisBottom(escala).ticks(5).tickFormat(formato));
 a.select('.domain').remove();a.selectAll('.tick line').attr('stroke','#ded7e4');
}
function marca(g,x,y,w,h,color,numero,clave){
 return g.append('rect').attr('class','marca').attr('x',x).attr('y',y).attr('width',w).attr('height',h)
  .attr('rx',3).attr('fill',color).attr('data-valor',numero).attr('data-clave',clave);
}
function datos1(rows){
 const obtener=(territorio,destino)=>rows.find(r=>r.codigo_territorial===territorio&&r.destino_drenaje===destino);
 const yuc=obtener('31','fosa_tanque_septico');
 if(!yuc)throw Error('Falta la fila censal de Yucatán.');
 const grupos=[
  ['Red pública',['red_publica']],
  ['Fosa o tanque séptico',['fosa_tanque_septico']],
  ['Sin drenaje',['sin_drenaje']],
  ['Otros y no especificado',['barranca_grieta','rio_lago_mar','no_especificado']]
 ];
 const marcas=grupos.flatMap(([nombre,codigos])=>['31','00'].map(codigo=>{
  const filas=codigos.map(d=>obtener(codigo,d));if(filas.some(r=>!r))throw Error('Faltan categorías de drenaje');
  const viviendas=D.sum(filas,r=>valor(r.viviendas)),total=valor(filas[0].viviendas_total);
  return {nombre,codigo,territorio:filas[0].territorio,porcentaje:100*viviendas/total,viviendas,total};
 }));
 return {fosa:100*valor(yuc.viviendas)/valor(yuc.viviendas_total),anio:yuc.anio,marcas};
}
function escena1(el,rows){
 const a=datos1(rows);
 const svg=preparar(el,`Yucatán: ${fmt(a.fosa)} % de viviendas con fosa o tanque séptico`,
  `Destino del drenaje · viviendas particulares habitadas · Yucatán y México · Censo ${a.anio} · porcentaje del total`,485);
 texto(svg,275,27,'Yucatán','leyenda foco');texto(svg,420,27,'México','leyenda comparacion');
 const x=D.scaleLinear().domain([0,100]).range([275,865]);
 eje(svg,x,445,d=>fmt(d,0)+' %');
 for(let i=0;i<a.marcas.length;i++){
  const r=a.marcas[i],grupo=Math.floor(i/2),y=62+grupo*92+(i%2)*30;
  if(i%2===0)texto(svg,18,y+22,r.nombre,'nombre');
  marca(svg,x(0),y,x(r.porcentaje)-x(0),24,r.codigo==='31'?C.morado:C.oro,r.porcentaje,r.codigo+'-'+grupo);
  texto(svg,x(r.porcentaje)+10,y+18,fmt(r.porcentaje)+' %','numero');
 }
 el.querySelector('p.lectura').textContent='El drenaje censal incluye fosas: disponer de drenaje no equivale a estar conectado a la red pública ni acredita tratamiento.';
 el.querySelector('.limite').textContent='Otros: barranca o grieta, río/lago/mar y no especificado. Sin drenaje se muestra por separado. México incluye Yucatán.';
 el.querySelector('.fuente').textContent=`Fuente: INEGI, Censo ${a.anio}, tabulados de vivienda · R076 · Corte: ${a.anio}. Cálculo: viviendas de cada destino / viviendas totales.`;
 return {cifra:a.fosa,cifra_formateada:fmt(a.fosa)+' %',unidad:'porcentaje',fuente_id:'R076',marcas:a.marcas};
}
function escena2PlanB(el,rows){
 const zu=rows.find(r=>r.clase_original==='ZU'),ah=rows.find(r=>r.clase_original==='AH');
 if(!zu||!ah||rows.some(r=>r.serie!=='V'))throw Error('La alternativa requiere clases originales de serie V.');
 const total=valor(zu.area_ambito_km2),porc=100*valor(zu.area_km2)/total;
 const periodo=zu.periodo_referencia.replaceAll('-','–');
 const svg=preparar(el,`Zonas urbanas: ${fmt(porc)} % de la carta F16-10`,
  `Cobertura territorial, no crecimiento · carta F16-10 «Mérida», no municipio · serie V, ${periodo} · km² y porcentaje`,465);
 const seleccion=[{fila:zu,nombre:'Zona urbana · ZU',color:C.morado},{fila:ah,nombre:'Asentamientos humanos · AH',color:C.oro}];
 const x=D.scaleLinear().domain([0,D.max(seleccion,d=>valor(d.fila.area_km2))*1.15]).nice().range([330,855]);
 texto(svg,20,30,'Dos clases de una misma cartografía','nombre');
 seleccion.forEach((r,i)=>{
  const y=75+i*80,v=valor(r.fila.area_km2);
  texto(svg,20,y+25,r.nombre,'nombre');
  marca(svg,330,y,x(v)-x(0),34,r.color,v,r.fila.clase_original);
  texto(svg,x(v)+12,y+25,fmt(v)+' km²','numero');
 });
 eje(svg,x,244,d=>fmt(d,0));
 texto(svg,330,303,'Superficie cartografiada (km²)','etiqueta');
 texto(svg,20,330,`Ámbito completo de la carta: ${fmt(total,0)} km²`,'nombre');
 let inicio=0;
 const partes=[{k:'ZU',v:valor(zu.area_km2),color:C.morado},{k:'AH',v:valor(ah.area_km2),color:C.oro},
  {k:'Resto',v:total-valor(zu.area_km2)-valor(ah.area_km2),color:C.gris}];
 partes.forEach(r=>{const ancho=930*r.v/total;marca(svg,20+inicio,350,ancho,25,r.color,100*r.v/total,'porcentaje-'+r.k);inicio+=ancho;});
 texto(svg,20,411,`ZU ${fmt(porc)} % · AH ${fmt(100*valor(ah.area_km2)/total)} % · Resto ${fmt(100*partes[2].v/total)} %`,'numero');
 el.querySelector('p.lectura').textContent='La región cartografiada es mucho mayor que la ciudad. Las clases ZU y AH se conservan separadas; esta vista no estima expansión urbana.';
 el.querySelector('.limite').textContent='Alternativa a la comparación histórica I–V: faltan CRS específicos y una homologación temporal defendible. Escala 1:250,000; sin detalle por colonia.';
 el.querySelector('.fuente').textContent=`Fuente: INEGI, uso de suelo y vegetación, serie V, carta F16-10 · R161 · Actualización ${periodo}. Área en proyección equivalente, mismo datum ITRF1992.`;
 return {cifra:porc,cifra_formateada:fmt(porc)+' %',unidad:'porcentaje_de_carta',fuente_id:'R161',total_km2:total,
  marcas:seleccion.map(d=>({clase:d.fila.clase_original,area_km2:valor(d.fila.area_km2)}))};
}
async function escena2(el,rows){
 if(rows[0]?.clase_original)return escena2PlanB(el,rows);
 if(rows.some(r=>r.codigo_acuifero!=='3105'))throw Error('El mapa requiere exclusivamente el acuífero 3105.');
 const contexto=await D.json(el.dataset.csv.replace('escena-2.csv','contexto-pozos.geojson'));
 const estados=contexto.features.filter(r=>r.properties.tipo==='entidad');
 const zonas=contexto.features.filter(r=>r.properties.tipo==='cobertura');
 const encuadre=contexto.features.find(r=>r.properties.tipo==='encuadre');
 const puntos=rows.map(r=>({...r,xy:[valor(r.longitud_aproximada),valor(r.latitud_aproximada)],con:r.lectura_disponible==='si'}));
 const total=puntos.length,con=puntos.filter(r=>r.con).length,sin=total-con,porcentaje=100*con/total,anio=rows[0].anio;
 const limites=D.geoBounds(encuadre);
 const dentro=r=>r.xy[0]>=limites[0][0]&&r.xy[0]<=limites[1][0]&&r.xy[1]>=limites[0][1]&&r.xy[1]<=limites[1][1];
 const detalle=puntos.filter(dentro),conDetalle=detalle.filter(r=>r.con).length;
 const svg=preparar(el,`${fmt(conDetalle,0)} de ${fmt(detalle.length,0)} pozos del detalle tienen lectura en ${anio}`,
  `Mapa de registros identificados del acuífero 3105 · ámbito peninsular, no municipio de Mérida · posiciones generalizadas`,580);
 texto(svg,20,29,`● Con lectura: ${fmt(con,0)}`,'leyenda foco');
 texto(svg,310,29,`● Sin lectura: ${fmt(sin,0)}`,'leyenda').attr('fill','#606775');
 texto(svg,20,65,'Red regional · no son todos los pozos del acuífero','nombre');
 texto(svg,625,65,'Detalle · carta F16-10 «Mérida»','nombre');
 const regional=D.geoMercator().fitExtent([[25,90],[565,485]],{type:'FeatureCollection',features:estados});
 const local=D.geoMercator().fitExtent([[630,100],[970,405]],encuadre);
 const trazo=D.geoPath(regional),trazoLocal=D.geoPath(local);
 svg.append('g').selectAll('path').data(estados).join('path').attr('d',trazo).attr('fill','#f2edf6').attr('stroke','#b8a7c4').attr('stroke-width',1);
 for(const f of estados){const [x,y]=regional(D.geoCentroid(f));texto(svg,x,y,f.properties.nombre,'etiqueta').attr('text-anchor','middle');}
 svg.append('path').datum(encuadre).attr('d',trazo).attr('fill','none').attr('stroke',C.oro).attr('stroke-width',2).attr('stroke-dasharray','4 3');
 const clip='detalle-'+el.id;svg.append('defs').append('clipPath').attr('id',clip).append('rect').attr('x',625).attr('y',90).attr('width',355).attr('height',330);
 svg.append('rect').attr('x',625).attr('y',90).attr('width',355).attr('height',330).attr('fill','#faf9fc').attr('stroke','#d1c2db');
 const ampliacion=svg.append('g').attr('clip-path',`url(#${clip})`);
 ampliacion.selectAll('path').data(zonas).join('path').attr('d',trazoLocal).attr('fill',C.oro).attr('fill-opacity',.4).attr('stroke','#ad7920').attr('stroke-width',.4);
 function dibujar(g,filas,proyeccion,clase,radio){
  g.selectAll('circle.'+clase).data([...filas].sort((a,b)=>Number(a.con)-Number(b.con))).join('circle').attr('class',clase)
   .attr('cx',r=>proyeccion(r.xy)[0]).attr('cy',r=>proyeccion(r.xy)[1]).attr('r',r=>r.con?radio+.6:radio)
   .attr('fill',r=>r.con?C.morado:C.gris).attr('stroke','white').attr('stroke-width',.4)
   .attr('data-registro',r=>r.registro).attr('data-lectura',r=>r.lectura_disponible);
 }
 dibujar(svg,puntos,regional,'pozo-regional',2.5);dibujar(ampliacion,detalle,local,'pozo-detalle',4);
 texto(svg,625,452,`${fmt(detalle.length,0)} registros en este encuadre`,'nombre');
 texto(svg,625,480,`${fmt(conDetalle,0)} con lectura · subconjunto de la red`,'etiqueta');
 texto(svg,625,514,'Oro: ZU/AH · serie V, 2010–2011','etiqueta');
 texto(svg,20,535,'N ↑ · ubicación aproximada a 0.01°; símbolos pueden superponerse','etiqueta');
 texto(svg,20,565,'Contornos: estados, no límite del acuífero','etiqueta');
 el.querySelector('p.lectura').textContent=`La región contiene ${fmt(total,0)} registros identificados; el detalle muestra ${fmt(detalle.length,0)}, sin contarlos otra vez. El color indica presencia de lectura, no calidad del agua.`;
 el.querySelector('.limite').textContent='No es inventario exhaustivo ni mapa de pozos del municipio. Coordenadas redondeadas (~1 km), sin nombres ni identificadores oficiales. La cobertura urbana histórica es contexto; no delimita la ciudad actual ni implica causalidad.';
 el.querySelector('.fuente').textContent=`Fuentes: CONAGUA, red 2025 R082, CC BY 4.0; INEGI serie V R161, 2010–2011, libre uso; contornos INEGI/geoBoundaries 2020, CC BY 3.0 IGO. WGS84; generalización documentada en FUENTES.md.`;
 return {cifra:porcentaje,cifra_formateada:fmt(porcentaje)+' %',fuente_id:'R082',unidad:'porcentaje_de_red',pozos_total:total,pozos_con_lectura:con,pozos_sin_lectura:sin,detalle_registros:detalle.length,detalle_con_lectura:conDetalle,anio,marcas:puntos.map(r=>({registro:r.registro,lectura:r.lectura_disponible}))};
}

function escena3(el,rows){
 const lecturas=rows.filter(r=>r.indicador==='pozos_con_lectura'&&r.codigo_territorial==='3105'&&r.nivel_geografico==='acuifero')
  .map(r=>({...r,anio:valor(r.anio),valor:valor(r.valor),universo:valor(r.universo_pozos)})).sort((a,b)=>a.anio-b.anio);
 if(!lecturas.length)throw Error('Faltan lecturas del acuífero 3105.');
 const ultimo=lecturas.at(-1),n=ultimo.valor,total=ultimo.universo,porc=100*n/total,sin=total-n;
 const dma=rows.find(r=>r.indicador==='disponibilidad_media_anual'&&r.codigo_territorial==='3105');
 if(!dma||dma.unidad!=='hm3_por_anio'||dma.fuente_id!=='R081')throw Error('Disponibilidad sin unidad, ámbito o fuente válidos.');
 const corte=dma.fecha_corte.slice(0,10).split('-').reverse().join('/');
 const publicacion=dma.fecha_corte.match(/publicación ([0-9-]+)/)[1].split('-').reverse().join('/');
 const svg=preparar(el,`${fmt(valor(dma.valor))} hm³/año de disponibilidad administrativa`,
  `Acuífero 3105 · corte ${corte}, publicado ${publicacion}. Volumen de extracción de aguas subterráneas (VEAS): término administrativo, no aforo directo. Lecturas de la red: ${ultimo.anio}.`,540);
 texto(svg,20,34,`Con lectura: ${fmt(n,0)} de ${fmt(total,0)} (${fmt(porc)} %)`,'nombre foco');
 texto(svg,460,34,`Sin lectura ese año: ${fmt(sin,0)} (${fmt(100-porc)} %)`,'nombre');
 marca(svg,20,55,940,28,C.gris,sin,'sin-lectura');
 marca(svg,20,55,940*n/total,28,C.morado,n,'con-lectura');
 texto(svg,20,120,'Pozos con lectura por año','nombre');
 const x=D.scaleLinear().domain(D.extent(lecturas,r=>r.anio)).range([75,470]);
 const y=D.scaleLinear().domain([0,D.max(lecturas,r=>r.valor)]).nice().range([435,175]);
 eje(svg,x,435,d=>fmt(d,0).replaceAll(',',''));
 const ye=svg.append('g').attr('class','eje').attr('transform','translate(75,0)').call(D.axisLeft(y).ticks(4));ye.select('.domain').remove();
 texto(svg,20,156,'Pozos con lectura','etiqueta');
 svg.append('path').datum(lecturas).attr('fill','none').attr('stroke',C.morado).attr('stroke-width',3)
  .attr('d',D.line().x(r=>x(r.anio)).y(r=>y(r.valor)));
 svg.selectAll('circle.lectura').data(lecturas).join('circle').attr('class','lectura')
  .attr('cx',r=>x(r.anio)).attr('cy',r=>y(r.valor)).attr('r',3).attr('fill',C.morado).attr('data-valor',r=>r.valor);
 svg.append('line').attr('x1',x(ultimo.anio)+4).attr('y1',y(n)-4).attr('x2',x(ultimo.anio)+21).attr('y2',y(n)-27).attr('stroke',C.morado);
 texto(svg,x(ultimo.anio)+22,y(n)-30,fmt(n,0),'numero etiqueta-final').attr('data-valor',n);
 const balance=rows.filter(r=>r.codigo_territorial==='3105'&&r.unidad==='hm3_por_anio');
 const terminos=[['recarga_media_anual','Recarga media'],['descarga_natural_comprometida','Descarga comprometida'],
  ['volumen_extraccion_balance_veas','VEAS · balance'],['disponibilidad_media_anual','Disponibilidad']];
 const vals=terminos.map(([k,label])=>{const r=balance.find(r=>r.indicador===k);if(!r)throw Error('Balance incompleto');return {k,label,v:valor(r.valor),anio:r.anio};});
 texto(svg,545,120,`Balance administrativo · corte ${vals[0].anio}`,'nombre');
 texto(svg,545,151,'hm³/año · publicado en 2023','etiqueta');
 const xb=D.scaleLinear().domain([0,D.max(vals,r=>r.v)]).range([545,805]);
 vals.forEach((r,i)=>{const yy=193+i*69;texto(svg,545,yy-9,r.label,'etiqueta');marca(svg,545,yy,xb(r.v)-545,21,r.k==='disponibilidad_media_anual'?C.morado:C.gris,r.v,r.k);texto(svg,xb(r.v)+8,yy+17,fmt(r.v,1),'numero pequeno');});
 texto(svg,20,505,'Ausencia de registro ≠ descenso del nivel ni agotamiento','nombre');
 el.querySelector('p.lectura').textContent='Las lecturas disponibles describen una muestra parcial de la red. El balance es administrativo: VEAS no es un aforo directo.';
 el.querySelector('.limite').textContent='Sin profundidad absoluta: definición y referencia vertical pendientes. No se extrapola la muestra al conjunto del acuífero ni se infiere causalidad.';
 const rha=rows.find(r=>r.nivel_geografico==='region_hidrologico_administrativa'&&r.codigo_territorial==='XII');
 const contexto=el.querySelector('.contexto');
 if(rha)contexto.textContent=`Contexto territorial distinto: RHA XII, ${rha.anio}, presión hídrica ${fmt(valor(rha.valor))} %. No es una medición exclusiva del acuífero 3105.`;
 el.querySelector('.fuente').textContent=`Fuente: CONAGUA, red piezométrica ${ultimo.anio} (R082); balance con corte 30/12/2022, DOF 09/11/2023 (R081). ${rha?'Contexto RHA: SINA 2023 (R083). ':''}Copias verificadas y cálculos en FUENTES.md.`;
 return {disponibilidad_administrativa:valor(dma.valor),fecha_corte_balance:dma.fecha_corte,cifra:porc,cifra_formateada:fmt(porc)+' %',unidad:'porcentaje_de_red',fuente_id:'R082',
  pozos_total:total,pozos_con_lectura:n,pozos_sin_lectura:sin,anio:ultimo.anio,serie:lecturas.map(r=>({anio:r.anio,valor:r.valor})),balance:vals,
  contexto_rha:rha?valor(rha.valor):null};
}

export async function renderizar(el){
 try{
  const n=Number(el.dataset.escena),rows=await D.csv(el.dataset.csv);
  const funcs={1:escena1,2:escena2,3:escena3};
  const e=await funcs[n](el,rows);window.evidenciaBooklet[n]={...e,filas:rows.length,ruta:el.dataset.csv,d3:D.version};
  el.dataset.estado='lista';
  if(n===1){const r=rows.find(r=>r.codigo_territorial==='00'&&r.destino_drenaje==='fosa_tanque_septico');const porcentaje=100*valor(r.viviendas)/valor(r.viviendas_total);document.querySelectorAll('[data-fosa-nacional]').forEach(x=>x.textContent=fmt(porcentaje)+' %');}
  document.querySelectorAll(`[data-cifra-escena="${n}"]`).forEach(x=>x.textContent=e.cifra_formateada);
  if(n===3)document.querySelectorAll('[data-lecturas]').forEach(x=>x.textContent=`${fmt(e.pozos_con_lectura,0)} de ${fmt(e.pozos_total,0)} pozos · ${e.anio}`);
  return e;
 }catch(error){el.dataset.estado='error';el.querySelector('.subtitulo').textContent='No fue posible cargar y validar los datos: '+error.message;throw error;}
}
