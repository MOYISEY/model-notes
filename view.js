// Keeps the lesson form independent of the interactive diagram.
const drawing=document.getElementById('drawing');
const canvas=document.getElementById('mesh');
const toggle=document.getElementById('view-toggle');
const controls=document.getElementById('view-controls');
const message=document.getElementById('view-status');
let view=null, open=false, loading=false;
function setMode(enabled){
  open=enabled;
  if(enabled)drawing.classList.add('with-depth');else drawing.classList.remove('with-depth');
  canvas.hidden=!enabled;controls.hidden=!enabled;
  toggle.setAttribute('aria-expanded',String(enabled));
  toggle.textContent=enabled?'Вернуть вид сверху':'Открыть 3D-вид';
}
toggle.addEventListener('click',async()=>{
  message.classList.add('visually-hidden');
  if(open){
    setMode(false);
    message.textContent='Снова вид сверху.';
    return;
  }
  if(loading)return;
  loading=true;toggle.setAttribute('aria-busy','true');
  try{
    if(!view){
      const {rotateDiagram}=await import('./mesh.js');
      view=rotateDiagram(canvas,drawing);
    }
    view.active(drawing.dataset.active);
    setMode(true);
    message.textContent='Схему можно вращать. Твой ответ сохранён.';
  }catch{
    setMode(false);
    message.classList.remove('visually-hidden');
    message.textContent='Объёмный вид не запустился. Вид сверху и упражнение доступны.';
  }finally{
    loading=false;toggle.removeAttribute('aria-busy');
  }
});
const observer=new MutationObserver(()=>{if(open&&view)view.active(drawing.dataset.active);});
observer.observe(drawing,{attributes:true,attributeFilter:['data-active']});
controls.addEventListener('click',e=>{
  const moves={left:[-.22,0],right:[.22,0],up:[0,-.15],down:[0,.15]};
  const move=moves[e.target.dataset.rotate];if(open&&move)view.rotate(...move);
});
