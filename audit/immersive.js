<script id="round15-immersive-interaction">(()=>{'use strict';
const stage=document.getElementById('stage'),toolbar=document.getElementById('world-toolbar'),canvas=document.getElementById('city-canvas');if(!stage||!toolbar||!canvas)return;
const button=document.createElement('button');button.id='immersive-toggle';button.type='button';button.textContent='Clean view';button.setAttribute('aria-pressed','false');button.title='Hide nonessential scene overlays; the World menu and movement controls stay accessible';toolbar.appendChild(button);
const help=document.createElement('div');help.id='immersion-help';help.textContent='Drag to explore · pinch / scroll to zoom · double-tap an exhibit';stage.appendChild(help);
let enabled=false;function apply(v){enabled=!!v;stage.classList.toggle('immersive-clean',enabled);button.setAttribute('aria-pressed',String(enabled));button.textContent=enabled?'Show tools':'Clean view';if(enabled&&!document.getElementById('scene-reading').hidden)document.getElementById('scene-reading-hide').click();canvas.focus({preventScroll:true});}
button.addEventListener('click',()=>apply(!enabled));
canvas.addEventListener('pointerdown',()=>{window.__hold=0;},{capture:true,passive:true});
window.addEventListener('keydown',e=>{if(e.key.toLowerCase()==='h'&&!e.repeat&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&e.target===canvas&&!window.SpatialCityApp?.worldMenu?.open){e.preventDefault();apply(!enabled);}});
})();</script>