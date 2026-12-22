// The lesson owns the selected point and the saved answers in both views.
const drawing = document.getElementById('drawing');
const canvas = document.getElementById('mesh');
const toggle = document.getElementById('view-toggle');
const controls = document.getElementById('view-controls');
const focus = document.getElementById('focus-part');
const assembly = document.getElementById('assembly');
const layers = document.getElementById('case-layers');
const numbering = document.getElementById('numbering');
let mode = 'full', numbered = false;
const lift = document.getElementById('lift-toggle');
const action = lift.querySelector('span');
const slider = document.getElementById('lift-height');
const value = document.getElementById('lift-value');
let detail = false, lifted = false;
const message = document.getElementById('view-status');
let view = null, open = false, loading = false, notice;
const labels = {
  ru: {
    teeth:'Без протеза', frame:'Каркас', full:'Протез', layer:'Вид модели', numbers:'Номера зубов от середины (FDI)',
    info:{
      teeth:'Свои зубы 1–5 и 7 с каждой стороны. На месте 36 и 46 видны промежутки.',
      frame:'Кламмеры и накладки на 5-х и 7-х. Решётки удерживают базисы; точка B показывает другое соединительное звено.',
      full:'На розовых базисах — искусственные 6-е (36 и 46). Свои 5-е и 7-е остаются на месте.'
    },
    enter:'Открыть 3D-вид', exit:'Вернуть вид сверху', loading:'Загрузка 3D…',
    help:'Тяни для поворота. Меняй масштаб колёсиком или двумя пальцами. Нажми на накладку на 5-м или 7-м зубе, чтобы выбрать опору.',
    overview:'Вся дуга', raise:'Поднять каркас', lower:'Опустить каркас', height:'Высота подъёма каркаса',
    canvas:'Нижняя дуга. Стрелки для вращения, плюс и минус для масштаба, ноль для сброса.',
    arrows:'Поворот схемы', left:'Повернуть влево', right:'Повернуть вправо',
    up:'Наклонить вверх', down:'Наклонить вниз', in:'Приблизить', out:'Отдалить',
    reset:'Сбросить вид', focus:'К детали', top:'Снова вид сверху.',
    opened:'Модель можно вращать. Твой ответ сохранён.',
    failed:'Объёмный вид не запустился. Вид сверху и упражнение доступны.'
  },
  en: {
    teeth:'Teeth only', frame:'Framework', full:'Denture', layer:'Model view', numbers:'Tooth numbers from the midline (FDI)',
    info:{
      teeth:'Natural teeth 1–5 and 7 remain on each side. The first molars (36 and 46) are missing.',
      frame:'Clasps and rests on teeth 5 and 7 flank the grids that retain the bases. Point B marks a different connecting piece.',
      full:'The pink bases carry the artificial first molars (36 and 46). Teeth 5 and 7 stay in place.'
    },
    enter:'Open 3D view', exit:'Back to top view', loading:'Loading 3D…',
    help:'Drag to rotate. Scroll or pinch to zoom. Tap a rest on tooth 5 or 7 to choose the support.',
    overview:'Full arch', raise:'Lift framework', lower:'Lower framework', height:'Framework lift height',
    canvas:'Lower arch. Use arrow keys to rotate, plus and minus to zoom, and zero to reset.',
    arrows:'Rotate diagram', left:'Rotate left', right:'Rotate right', up:'Tilt up', down:'Tilt down',
    in:'Zoom in', out:'Zoom out', reset:'Reset view', focus:'Focus on', top:'Top view restored.',
    opened:'You can rotate the model. Your answer is still here.',
    failed:'The 3D view could not start. The top view and exercise still work.'
  },
};
function renderLayers() {
  const copy = labels[document.documentElement.lang] ?? labels.ru;
  layers.setAttribute('aria-label',copy.layer);
  for (const b of layers.querySelectorAll('[data-layer]')) {
    b.textContent = copy[b.dataset.layer];
    b.setAttribute('aria-pressed',String(mode===b.dataset.layer));
  }
  numbering.title = copy.numbers;
  numbering.setAttribute('aria-label',copy.numbers);
  numbering.setAttribute('aria-pressed',String(numbered));
  document.getElementById('case-info').textContent = copy.info[open ? mode : 'full'];
  lift.disabled = slider.disabled = mode === 'teeth';
}
function showLayer(key) {
  mode = key;
  renderLayers();
  view.setLayers(mode,numbered);
}
layers.addEventListener('click',e => {
  if (e.target===numbering) numbered=!numbered;
  if (e.target===numbering || e.target.dataset.layer) showLayer(e.target.dataset.layer || mode);
});
function showFramework() {
  if (open && mode==='teeth') showLayer('frame');
}
drawing.addEventListener('click',e=>{
  if (e.target.hasAttribute('data-spot') || e.target===focus) showFramework();
},true);
function renderAssembly() {
  const copy = labels[document.documentElement.lang] ?? labels.ru;
  focus.textContent = detail ? copy.overview : copy.focus + ' ' + drawing.dataset.active;
  action.textContent = lifted ? copy.lower : copy.raise;
  lift.classList.toggle('raised',lifted);
  slider.setAttribute('aria-label',copy.height);
}
function updatePose(close, height, canLower) {
  if (close !== detail || canLower !== lifted) {
    detail = close;
    lifted = canLower;
    renderAssembly();
  }
  const percent = Math.round(height*100);
  if (slider.valueAsNumber !== percent) slider.valueAsNumber = percent;
  if (value.textContent !== percent+'%') {
    value.textContent = percent+'%';
    slider.setAttribute('aria-valuetext',percent+'%');
  }
}
function renderLabels() {
  const copy = labels[document.documentElement.lang] ?? labels.ru;
  renderLayers();
  renderAssembly();
  toggle.setAttribute('aria-label', copy[loading ? 'loading' : open ? 'exit' : 'enter']);
  toggle.textContent = loading ? copy.loading : open ? (document.documentElement.lang === 'en' ? 'Diagram' : 'Схема') : '3D';
  const current = document.getElementById('view-current');
  current.textContent = open ? '3D' : (document.documentElement.lang === 'en' ? 'Diagram' : 'Схема');
  document.getElementById('view-switch').classList.toggle('model-active', open);
  document.getElementById('view-help').textContent = copy.help;
  canvas.setAttribute('aria-label', copy.canvas);
  controls.querySelector('.view-arrows').setAttribute('aria-label', copy.arrows);
  controls.querySelectorAll('button').forEach(b => {
    const label = copy[b.dataset.rotate || b.dataset.zoom];
    b.setAttribute('aria-label', label);
    b.title = label;
  });
  message.textContent = notice ? copy[notice] : '';
  message.classList.toggle('visually-hidden', notice !== 'failed');
}
document.addEventListener('study-language-change', renderLabels);
renderLabels();

function setMode(enabled, status) {
  open = enabled;
  notice = status;
  drawing.classList.toggle('with-depth', enabled);
  canvas.hidden = controls.hidden = focus.hidden = layers.hidden = assembly.hidden = !enabled;
  if (enabled && canvas.getBoundingClientRect().top < 16) canvas.scrollIntoView({block:'start', behavior:'instant'});
  if (!enabled) view?.pause();
  toggle.setAttribute('aria-expanded', String(enabled));
  renderLabels();
}
toggle.addEventListener('click', async () => {
  if (open) return setMode(false, 'top');
  if (loading) return;
  loading = true;
  notice = 'loading';
  toggle.setAttribute('aria-busy', 'true');
  renderLabels();
  try {
    if (!view) {
      const {rotateDiagram} = await import('./mesh.js');
      view = await rotateDiagram(canvas, drawing, updatePose);
    }
    setMode(true, 'opened');
    view.active(drawing.dataset.active);
  } catch {
    setMode(false, 'failed');
  } finally {
    loading = false;
    toggle.removeAttribute('aria-busy');
    renderLabels();
  }
});
new MutationObserver(() => {
  showFramework();
  if (open) view.active(drawing.dataset.active);
  renderLabels();
}).observe(drawing, {attributes:true, attributeFilter:['data-active']});
focus.addEventListener('click', () => {
  view.focusPart();
  canvas.focus({preventScroll:true});
});
lift.addEventListener('click', () => view.toggleLift());
slider.addEventListener('input', () => view.setLift(slider.valueAsNumber/100));
controls.addEventListener('click', e => {
  const {rotate, zoom} = e.target.dataset;
  if (open && rotate) view.move(rotate);
  if (open && zoom) view.zoom(zoom);
});

// The switch is actionable only after the viewer has installed its handlers.
toggle.closest('.view-mode').hidden = false;
