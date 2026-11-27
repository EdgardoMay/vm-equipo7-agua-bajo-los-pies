'use strict';
// Sin URL confirmada no se solicita ni se dibuja un QR. F5-B inyecta configuración.
const q=window.configuracionQRLidar;
if(q){
 const u=new URL(q.url),prohibido=/^(localhost|127\.|0\.|\[::1\]|10\.|192\.168\.|169\.254\.)/i;
 if(u.protocol!=='https:'||prohibido.test(u.hostname)||!u.pathname.endsWith('/visor_lidar/'))throw Error('URL pública de LiDAR inválida.');
 const caja=document.getElementById('qr-lidar');
 const figura=document.createElement('figure'),img=document.createElement('img'),pie=document.createElement('figcaption'),a=document.createElement('a');
 img.src=q.imagen_relativa;img.alt='QR hacia el visor LiDAR público';img.className='qr-lidar-imagen';
 a.href=q.url;a.textContent=q.url;pie.append(a);figura.append(img,pie);caja.append(figura);caja.hidden=false;
}
