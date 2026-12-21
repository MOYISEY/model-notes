// Keeps the lesson form independent of the interactive diagram.
const drawing=document.getElementById('drawing');
const canvas=document.getElementById('mesh');
const toggle=document.getElementById('view-toggle');
const controls=document.getElementById('view-controls');
const message=document.getElementById('view-status');
let view=null, open=false, loading=false, notice;
const labels={
  ru:{enter:'Открыть 3D-вид',exit:'Вернуть вид сверху',help:'Потяни за схему или воспользуйся стрелками.',
    canvas:'Объёмная схема. Используй клавиши со стрелками для вращения.',arrows:'Поворот схемы',
    left:'Повернуть влево',right:'Повернуть вправо',up:'Наклонить вверх',down:'Наклонить вниз',
    top:'Снова вид сверху.',opened:'Схему можно вращать. Твой ответ сохранён.',failed:'Объёмный вид не запустился. Вид сверху и упражнение доступны.'},
  en:{enter:'Open 3D view',exit:'Back to top view',help:'Drag the diagram or use the arrow controls.',
    canvas:'3D diagram. Use the arrow keys to rotate.',arrows:'Rotate diagram',
    left:'Rotate left',right:'Rotate right',up:'Tilt up',down:'Tilt down',
    top:'Top view restored.',opened:'You can rotate the diagram. Your answer is still here.',failed:'The 3D view could not start. The top view and exercise still work.'},
};
function renderLabels(){
  const copy=labels[document.documentElement.lang]??labels.ru;
  toggle.textContent=copy[open?'exit':'enter'];
  document.getElementById('view-help').textContent=copy.help;
  canvas.setAttribute('aria-label',copy.canvas);
  controls.querySelector('.view-arrows').setAttribute('aria-label',copy.arrows);
  controls.querySelectorAll('[data-rotate]').forEach(b=>b.setAttribute('aria-label',copy[b.dataset.rotate]));
  message.textContent=notice?copy[notice]:'';
}
document.addEventListener('study-language-change',renderLabels);
renderLabels();
function setMode(enabled){
  open=enabled;
  if(enabled)drawing.classList.add('with-depth');else drawing.classList.remove('with-depth');
  canvas.hidden=!enabled;controls.hidden=!enabled;
  toggle.setAttribute('aria-expanded',String(enabled));
  renderLabels();
}
toggle.addEventListener('click',async()=>{
  message.classList.add('visually-hidden');
  if(open){
    setMode(false);
    notice='top'; renderLabels();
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
    notice='opened'; renderLabels();
  }catch{
    setMode(false);
    message.classList.remove('visually-hidden');
    notice='failed'; renderLabels();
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
