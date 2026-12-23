const $=id=>document.getElementById(id);
const initial={A:'RPD-MAJOR-01',B:'RPD-MINOR-01',C:'RPD-REST-01'};
const answers={};
const reviews={};
const studied = new Set();
const named = new Set();
const order = ['A', 'B', 'C'];
let active='A', request=0, notes, notesRequest;
let examined=false, feedback=null, language='ru';
const strings={
  ru:{
    title:'Разбери каркас',
    intro:'Три детали бюгельного каркаса. Выбери точку на схеме и объясни своими словами, что делает выделенный элемент.',
    language:'Язык упражнения', diagram:'Учебная схема', modelHelp:'Управление моделью', point:'Точка', legend:'Схема упрощена, не в масштабе.', orientation:'Исходный вид: слева левая сторона пациента (3), справа правая (4). Номера FDI.', atlas:'Подписи схемы', unnamed:'не названо',
    prompt:'Что делает выделенный элемент?', promptC:'Где находится выделенный элемент и что он делает?',
    answer:'Твой ответ', placeholder:'Опиши, что делает эта деталь.', help:'Одна короткая фраза без личных данных. ИИ может ошибиться — сверяй ответ с заметкой.', submit:'Проверить ответ',
    disclaimer:'Учебное упражнение по терминологии. Не руководство по лечению или изготовлению протезов.',
    open:'Открыть учебную заметку без проверки', preview:'Показать ответ в режиме чтения', close:'Скрыть учебную заметку',
    reading:'Режим чтения откроет название и ответ без проверки.', noteError:'Не удалось загрузить заметки.',
    checking:'Проверяю смысл ответа…', changed:'Ответ изменился. Проверь его ещё раз.',
    sourceFact:'Источник заметки', sourceHint:'Источник подсказки', noteInRu:'Пока эта заметка доступна только на русском.',
    uncheckedClaim:'Основная мысль распознана, но весь ответ не подтверждён. Сверь дополнительное утверждение с заметкой.',
    missing:{place:'Добавь, где находится выделенная деталь.', function:'Добавь, что делает выделенная деталь.'},
    result:{
      matched:'По смыслу похоже: распознана основная роль детали. Остальные утверждения не проверены; сверяй весь ответ с заметкой.',
      partial:'Распознана часть смысла, но весь ответ не подтверждён. Сверь каждое утверждение с заметкой.',
      not_enough:'Пока не могу проверить ответ. Попробуй сформулировать иначе или сравни с заметкой.',
      unsupported:'Проверка касается только функции выделенного элемента.',
      unavailable:'Проверка ИИ сейчас недоступна. Можно открыть проверенную учебную заметку.',
    },
  },
  en:{
    title:'Read the framework',
    intro:'Three parts of a removable partial denture framework. Pick a point and explain what the highlighted part does in your own words.',
    language:'Exercise language', diagram:'Study diagram', modelHelp:'Model controls', point:'Point', legend:'Simplified diagram, not to scale.', orientation:'Initial view: patient’s left (3) is on the left, and patient’s right (4) is on the right. FDI numbering.', atlas:'Diagram labels', unnamed:'not named',
    prompt:'What does the highlighted part do?', promptC:'Where does the highlighted part sit, and what does it do?',
    answer:'Your answer', placeholder:'Describe what this part does.', help:'One short sentence, no personal details. The checker can be wrong; compare with the note.', submit:'Check answer',
    disclaimer:'A terminology exercise, not a guide to treatment or denture fabrication.',
    open:'Open the study note without checking', preview:'Show the answer in reading mode', close:'Hide study note',
    reading:'Reading mode shows the part’s name and answer without checking yours.', noteError:'The study notes could not be loaded.',
    checking:'Checking the meaning of your answer…', changed:'Your answer changed. Check it again.',
    sourceFact:'Source for this note', sourceHint:'Source for this hint', noteInRu:'This note is currently available in Russian only.',
    uncheckedClaim:'The key idea was recognized, but the full answer is unconfirmed. Compare the additional claim with the note.',
    missing:{place:'Add where the highlighted part sits.', function:'Add what the highlighted part does.'},
    result:{
      matched:'Key idea recognized. Other claims are not verified. Compare the whole answer with the note.',
      partial:'Some of the meaning was recognized, but the full answer is unconfirmed. Compare each claim with the note.',
      not_enough:'The checker could not confirm the meaning yet. Try another wording or compare with the study note.',
      unsupported:'The checker only covers the highlighted part.',
      unavailable:'Answer checking is unavailable. You can still open the study note.',
    },
  },
};
const copy=()=>strings[language];
function renderAtlas(){
  const key=document.querySelector('.atlas-key');
  key.setAttribute('aria-label',copy().atlas);
  for(const el of key.querySelectorAll('[data-term]')){
    const point=el.dataset.term, note=notes?.[point], revealed=named.has(point)&&note;
    const text=el.querySelector('span');
    const term=revealed ? localized(note).data.name : copy().unnamed;
    if(text.textContent!==term)text.textContent=term;
    el.toggleAttribute('data-named',Boolean(revealed));
    el.toggleAttribute('data-current',point===active);
    const dot=document.querySelector('[data-spot="'+point+'"]');
    dot.toggleAttribute('data-named',Boolean(revealed));
  }
  const caption=document.querySelector('.atlas-count');
  const count=language==='en'?'Named '+named.size+' of 3':'Названо '+named.size+' из 3';
  if(caption.textContent!==count)caption.textContent=count;
  caption.hidden=false;
}
function renderProgress(){
  renderAtlas();
  $('progress').hidden=false;
  const n=studied.size;
  $('study-count').textContent=language==='en'
    ? (n===3?'All 3 points reviewed':n+' / 3 points reviewed')
    : (n===3?'Все 3 точки разобраны':'Разобрано: '+n+' из 3');
  const next=order.slice(order.indexOf(active)+1).concat(order).find(k=>k!==active&&!studied.has(k));
  $('next-point').hidden=!studied.has(active)||!next;
  $('next-point').dataset.target=next??'';
  $('next-point').textContent=language==='en'?'Next point':'Следующая точка';
  document.querySelectorAll('[data-spot]').forEach(b=>b.classList.toggle('studied',studied.has(b.dataset.spot)));
}
$('next-point').addEventListener('click',()=>{
  const key=$('next-point').dataset.target;
  if(!key)return;
  setSpot(key);
  document.querySelector('[data-spot="'+key+'"]').focus();
});
function renderPrompt(){
  $('step').textContent=copy().point+' '+active+(language==='en'?' of 3':' из 3');
  $('prompt').textContent=copy()[active==='C'?'promptC':'prompt'];
  document.querySelectorAll('[data-spot]').forEach(b=>{
    b.setAttribute('aria-label',copy().point+' '+b.dataset.spot);
    b.setAttribute('aria-pressed',String(b.dataset.spot===active));
  });
}
function setLanguage(lang,updateUrl=false){
  if(!Object.hasOwn(strings,lang))return;
  language=lang;
  document.documentElement.lang=lang;
  document.title=copy().title+' • Model Notes';
  document.querySelectorAll('[data-copy]').forEach(el=>el.textContent=copy()[el.dataset.copy]);
  document.querySelector('.plate').setAttribute('aria-label',copy().diagram);
  document.querySelector('.model-instructions').setAttribute('aria-label',copy().modelHelp);
  $('locale').setAttribute('aria-label',copy().language);
  $('answer').placeholder=copy().placeholder;
  document.querySelectorAll('[data-language]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.language===lang)));
  renderPrompt(); renderFeedback(); renderNote(); renderManual(); renderProgress();
  if(updateUrl){
    const url=new URL(location.href);
    if(lang==='en')url.hash='en';
    else if(url.hash==='#en')url.hash='';
    history.replaceState(null,'',url);
  }
  document.dispatchEvent(new Event('study-language-change'));
}
function renderManual(){
  const isOpen=!$('note').hidden;
  $('manual').setAttribute('aria-expanded',String(isOpen));
  $('manual').textContent=copy()[isOpen?'close':$('manual').dataset.preview==='true'?'preview':'open'];
}
function closeNote(){
  $('note').hidden=true; $('manual').dataset.preview='false'; renderManual();
}
function setSpot(key){
  if(key===active)return;
  answers[active]=$('answer').value;
  active=key;++request;
  $('drawing').dataset.active=key;
  renderPrompt();
  $('answer').value=answers[key]??'';
  $('submit').disabled=false;
  const review=reviews[key];
  examined=false; closeNote(); feedback=null;
  if(review && review.answer===$('answer').value.trim()){
    examined=true; feedback=review;
  }
  renderFeedback(); renderProgress();
}
document.querySelectorAll('[data-spot]').forEach(b=>b.addEventListener('click',()=>setSpot(b.dataset.spot)));
$('drawing').dataset.active=active;
function sourceLink(note,text){
  const a=document.createElement('a');a.href=note.source;a.target='_blank';a.rel='noopener noreferrer';a.textContent=text;
  return a;
}
function localized(note){
  if(language==='en' && note?.en)return {data:note.en,lang:'en'};
  return {data:note,lang:'ru'};
}
function renderFeedback(){
  const box=$('feedback'); box.replaceChildren();
  if(!feedback)return;
  if(feedback.message){box.textContent=copy()[feedback.message];return;}
  const {status,missing,uncheckedClaim}=feedback;
  const p=document.createElement('p');
  p.textContent=uncheckedClaim?copy().uncheckedClaim:copy().result[status];
  if(status==='matched') p.className='match-status';
  box.append(p);
  if(!['matched','partial','not_enough'].includes(status))return;
  const note=notes?.[active]; if(!note)return;
  const {data,lang}=localized(note);
  const explanation=document.createElement('p');
  explanation.lang=lang; explanation.className='source-copy';
  explanation.textContent=missing ? copy().missing[missing] : data[status==='matched'||uncheckedClaim?'fact':'hint'];
  if(missing)explanation.lang=language;
  box.append(explanation,sourceLink(note,copy()[status==='matched'||uncheckedClaim?'sourceFact':'sourceHint']));
}
function renderNote(){
  const note=notes?.[active];
  if($('note').hidden || !note)return;
  const {data,lang}=localized(note);
  $('note-title').textContent=data.name; $('note-title').lang=lang;
  $('note-fact').textContent=data.fact; $('note-fact').lang=lang;
  $('note-src').href=note.source; $('note-src').textContent=data.sourceName; $('note-src').lang=lang;
  $('note-language').textContent=language==='en'&&lang==='ru'?copy().noteInRu:'';
  $('note-language').hidden=!$('note-language').textContent;
}
$('answer').addEventListener('input',()=>{
  const previous=reviews[active], pending=$('submit').disabled;
  const reviewed=previous??(feedback?.status ? feedback : null);
  if(!pending && (!reviewed || reviewed.answer===$('answer').value.trim()))return;
  // A previous response must never be displayed for a changed answer.
  delete reviews[active]; ++request;
  $('submit').disabled=false;
  feedback={message:'changed'}; renderFeedback();
});
async function readNotes(){
  if(notes)return notes;
  notesRequest??=fetch('./notes.json').then(r=>{if(!r.ok)throw Error();return r.json();})
    .then(data=>notes=data).finally(()=>{notesRequest=null;});
  return notesRequest;
}
$('review').addEventListener('submit',async e=>{
  e.preventDefault(); const answer=$('answer').value.trim();
  if(!answer){$('answer').focus();return;}
  const id=++request, spot=active; examined=true;
  $('submit').disabled=true; feedback={message:'checking'}; renderFeedback();
  try{
    await readNotes();
    if(id!==request)return;
    const result=await fetch('/review',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({spot,answer}),signal:AbortSignal.timeout(5000)})
      .then(r=>{if(!r.ok)throw Error();return r.json();});
    if(id!==request)return;
    const valid=Object.hasOwn(copy().result,result?.status) && (['unavailable','unsupported'].includes(result.status)?result.noteId===null:result.noteId===initial[spot]);
    const status=valid?result.status:'unavailable';
    const missing=spot==='C' && ['partial','not_enough'].includes(status) &&
      Array.isArray(result.missing) && result.missing.length===1 && Object.hasOwn(copy().missing,result.missing[0]) ? result.missing[0] : null;
    const uncheckedClaim=status==='partial' && result.uncheckedClaim===true;
    feedback={answer,status,missing,uncheckedClaim};
    if(status==='unavailable')delete reviews[spot];
    else reviews[spot]=feedback;
    if(status==='matched'){studied.add(spot);named.add(spot);}
    renderFeedback(); renderProgress();
  }catch{if(id===request){delete reviews[spot];feedback={answer,status:'unavailable'};renderFeedback();}}
  finally{if(id===request)$('submit').disabled=false;}
});
$('manual').addEventListener('click',async ()=>{
  if(!$('note').hidden){closeNote();return;}
  const spot=active, id=request;
  const n=await readNotes().catch(()=>null); if(spot!==active||id!==request)return;
  if(!n?.[spot]){feedback={message:'noteError'};renderFeedback();return;}
  $('note').hidden=false; studied.add(spot); renderNote(); renderManual(); renderProgress();
});
document.querySelectorAll('[data-language]').forEach(b=>b.addEventListener('click',()=>setLanguage(b.dataset.language,true)));
$('locale').hidden=false;
setLanguage(location.hash==='#en'?'en':'ru');
window.addEventListener('hashchange',()=>setLanguage(location.hash==='#en'?'en':'ru'));
// Keep the static diagram usable without offering controls that cannot respond.
document.querySelectorAll('[data-spot]').forEach(b=>{ b.disabled=false; });
$('review').hidden=$('manual').hidden=false;
