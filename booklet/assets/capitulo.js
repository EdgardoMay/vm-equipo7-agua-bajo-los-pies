import {renderizar} from '../graficas/escenas.js';
Promise.all([...document.querySelectorAll('[data-escena]')].map(renderizar))
 .then(()=>{document.documentElement.dataset.listo='si';}).catch(console.error);
