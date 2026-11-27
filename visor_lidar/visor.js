'use strict';
// WebGL nativo; ningún punto ni altura se sintetiza en el navegador.
const canvas=document.getElementById('nube'), status=document.getElementById('estado');
const ids=['giro','inclinacion','zoom','vertical','clase'];
const controls=Object.fromEntries(ids.map(id=>[id,document.getElementById(id)]));
async function iniciar(){
 const gl=canvas.getContext('webgl',{preserveDrawingBuffer:true,antialias:true});
 if(!gl)throw Error('WebGL no está disponible en este navegador.');
 const mr=await fetch('metadatos.json');if(!mr.ok)throw Error('No se pudo leer metadatos.');
 const meta=await mr.json();
 const response=await fetch('puntos.bin');if(!response.ok)throw Error('No se pudo leer la nube.');
 const buffer=await response.arrayBuffer();
 if(buffer.byteLength!==meta.bytes||buffer.byteLength!==meta.puntos_publicables*16)throw Error('Tamaño de nube incompatible.');
 const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',buffer))].map(b=>b.toString(16).padStart(2,'0')).join('');
 if(digest!==meta.sha256)throw Error('La integridad de la nube no coincide.');
 const datos=new Float32Array(buffer);
 const vs='attribute vec4 punto;uniform vec3 centro;uniform vec3 vista;uniform vec2 ventana;uniform float exageracion;uniform float filtro;varying vec3 color;void main(){vec3 p=punto.xyz-centro;p.z*=exageracion;float c=cos(vista.x),s=sin(vista.x);vec3 a=vec3(c*p.x-s*p.y,s*p.x+c*p.y,p.z);float b=cos(vista.y),d=sin(vista.y);vec3 q=vec3(a.x,b*a.y-d*a.z,d*a.y+b*a.z);float profundidad=1.0+q.z/vista.z;gl_Position=vec4(q.x/ventana.x,q.y/ventana.y,q.z/(vista.z*4.0),profundidad);gl_PointSize=2.2;float visible=(filtro<1.0||abs(punto.w-filtro)<0.1)?1.0:0.0;if(visible<0.5)gl_Position=vec4(4.0,4.0,4.0,1.0);color=punto.w<4.0?vec3(0.3765,0.051,0.5451):vec3(0.9294,0.6235,0.1333);}';
 const fs='precision mediump float;varying vec3 color;void main(){gl_FragColor=vec4(color,1.0);}';
 function shader(tipo,texto){const s=gl.createShader(tipo);gl.shaderSource(s,texto);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s;}
 const program=gl.createProgram();gl.attachShader(program,shader(gl.VERTEX_SHADER,vs));gl.attachShader(program,shader(gl.FRAGMENT_SHADER,fs));gl.linkProgram(program);
 if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
 gl.useProgram(program);const gpu=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,gpu);gl.bufferData(gl.ARRAY_BUFFER,datos,gl.STATIC_DRAW);
 const loc=gl.getAttribLocation(program,'punto');gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,4,gl.FLOAT,false,16,0);
 const u=Object.fromEntries(['centro','vista','ventana','exageracion','filtro'].map(k=>[k,gl.getUniformLocation(program,k)]));
 const centro=meta.extension_metros.map(v=>v/2), span=Math.max(...meta.extension_metros);
 let frames=0;
 function dibujar(){
  const ratio=Math.min(devicePixelRatio||1,2);canvas.width=Math.round(canvas.clientWidth*ratio);canvas.height=Math.round(canvas.clientHeight*ratio);
  gl.viewport(0,0,canvas.width,canvas.height);gl.clearColor(.929,.906,.953,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);
  const zoom=+controls.zoom.value, ancho=span*.72/zoom,alto=ancho*canvas.height/canvas.width;
  gl.uniform3fv(u.centro,centro);gl.uniform3f(u.vista,+controls.giro.value*Math.PI/180,+controls.inclinacion.value*Math.PI/180,span*4);
  gl.uniform2f(u.ventana,ancho,alto);gl.uniform1f(u.exageracion,+controls.vertical.value);gl.uniform1f(u.filtro,+controls.clase.value);
  gl.drawArrays(gl.POINTS,0,meta.puntos_publicables);
  // Proyección del vector norte UTM por la misma rotación usada en el shader.
  const a=+controls.giro.value*Math.PI/180,b=+controls.inclinacion.value*Math.PI/180;
  const norte=Math.atan2(-Math.sin(a),Math.cos(b)*Math.cos(a))*180/Math.PI;
  document.getElementById('flecha-norte').setAttribute('transform',`rotate(${norte} 40 40)`);
  document.getElementById('factor').textContent=controls.vertical.value+'×';
  window.estadoVisor={cargado:true,puntos:meta.puntos_publicables,sha256:digest,frames:++frames,errorWebGL:gl.getError(),exageracion:+controls.vertical.value,clase:+controls.clase.value};
 }
 for(const x of Object.values(controls))x.addEventListener('input',dibujar);
 document.getElementById('restablecer').onclick=()=>{for(const [k,v] of Object.entries({giro:25,inclinacion:55,zoom:1,vertical:1,clase:0}))controls[k].value=v;dibujar();};
 let drag=null;canvas.onpointerdown=e=>{drag={x:e.clientX,y:e.clientY,a:+controls.giro.value,b:+controls.inclinacion.value};canvas.setPointerCapture(e.pointerId);};
 canvas.onpointermove=e=>{if(!drag)return;controls.giro.value=Math.max(-180,Math.min(180,drag.a+(e.clientX-drag.x)*.4));controls.inclinacion.value=Math.max(5,Math.min(85,drag.b+(e.clientY-drag.y)*.3));dibujar();};
 canvas.onpointerup=()=>drag=null;canvas.onpointercancel=()=>drag=null;
 canvas.addEventListener('wheel',e=>{e.preventDefault();controls.zoom.value=Math.max(.5,Math.min(4,+controls.zoom.value*(e.deltaY<0?1.1:.9)));dibujar();},{passive:false});
 window.addEventListener('resize',dibujar);
 document.getElementById('resumen').innerHTML='<dt>Puntos mostrados</dt><dd>'+meta.puntos_publicables.toLocaleString('es-MX')+'</dd><dt>Captura</dt><dd>'+meta.captura+'</dd><dt>Unidad</dt><dd>'+meta.unidades+'</dd>';
 document.getElementById('credito').textContent=meta.credito+' · '+meta.licencia;
 status.textContent=meta.puntos_publicables.toLocaleString('es-MX')+' observaciones reales · integridad verificada';
 dibujar();
}
iniciar().catch(e=>{status.textContent=e.message;window.estadoVisor={cargado:false,error:e.message};console.error(e);});
