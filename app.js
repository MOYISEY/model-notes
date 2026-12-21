const $=id=>document.getElementById(id);
const initial={A:'RPD-MAJOR-01',B:'RPD-MINOR-01',C:'RPD-REST-01'};
const answers={};
const reviews={};
let active='A', request=0, notes;
let examined=false;
const modelText={
  matched:'По смыслу похоже: ты назвал основную роль детали.',
  partial:'Ты уловил часть смысла. Попробуй ответить точнее.',
  not_enough:'Пока не могу проверить ответ. Уточни, что делает деталь, или сравни с заметкой.',
  unsupported:'Проверка касается только функции выделенного элемента.',
  unavailable:'Проверка ИИ сейчас недоступна. Можно открыть проверенную учебную заметку.',
};
function closeNote(){
  $('note').hidden=true;
  $('manual').setAttribute('aria-expanded','false');
  $('manual').textContent='Открыть учебную заметку без проверки';
}
function setSpot(key){
  if(key===active)return;
  answers[active]=$('answer').value;
  active=key;++request;
  $('drawing').dataset.active=key;
  $('step').textContent='ТОЧКА '+key+' / 3';
  document.querySelectorAll('[data-spot]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.spot===key)));
  $('answer').value=answers[key]??'';
  $('feedback').replaceChildren(); $('submit').disabled=false;
  const review=reviews[key];
  examined=false; $('manual').dataset.preview='false'; closeNote();
  if(review && review.answer===$('answer').value.trim() && notes?.[key]){
    examined=true; showResult(review.status,notes[key]);
  }
}
document.querySelectorAll('[data-spot]').forEach(b=>b.addEventListener('click',()=>setSpot(b.dataset.spot)));
$('drawing').dataset.active=active;
function sourceLink(note,text){
  const a=document.createElement('a');a.href=note.source;a.target='_blank';a.rel='noopener noreferrer';a.textContent=text;
  return a;
}
function showResult(status,note){
  $('feedback').replaceChildren();
  const p=document.createElement('p');p.textContent=modelText[status];$('feedback').append(p);
  if(status==='matched'||status==='partial'||status==='not_enough'){
    const h=document.createElement('p');h.textContent=note.hint;$('feedback').append(h,sourceLink(note,'Источник подсказки ↗'));
  }
}
$('answer').addEventListener('input',()=>{
  const previous=reviews[active], pending=$('submit').disabled;
  if(!pending && (!previous || previous.answer===$('answer').value.trim()))return;
  // A previous response must never be displayed for a changed answer.
  delete reviews[active]; ++request;
  $('submit').disabled=false;
  $('feedback').textContent='Ответ изменился. Проверь его ещё раз.';
});
async function readNotes(){
  return notes??=(await fetch('./notes.json').then(r=>{if(!r.ok)throw Error();return r.json();}));
}
$('review').addEventListener('submit',async e=>{
  e.preventDefault(); const answer=$('answer').value.trim();
  if(!answer){$('answer').focus();return;}
  const id=++request, spot=active; examined=true;
  $('submit').disabled=true; $('feedback').textContent='Проверяю смысл ответа…';
  try{
    const note=(await readNotes())[spot];
    if(id!==request)return;
    const result=await fetch('/review',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({spot,answer}),signal:AbortSignal.timeout(5000)})
      .then(r=>{if(!r.ok)throw Error();return r.json();});
    if(id!==request)return;
    const valid=Object.hasOwn(modelText,result.status) && (['unavailable','unsupported'].includes(result.status)?result.noteId===null:result.noteId===initial[spot]);
    const status=valid?result.status:'unavailable';
    if(status==='unavailable') delete reviews[spot];
    else reviews[spot]={answer,status};
    showResult(status,note);
  }catch{if(id===request) showResult('unavailable');}
  finally{if(id===request)$('submit').disabled=false;}
});
$('manual').addEventListener('click',async ()=>{
  if(!$('note').hidden){closeNote();return;}
  if(!examined && $('manual').dataset.preview!=='true'){
    $('manual').dataset.preview='true';$('manual').textContent='Показать ответ в режиме чтения';
    $('feedback').textContent='Режим чтения откроет название и ответ без проверки.';return;
  }
  const spot=active; const n=await readNotes().catch(()=>null); if(spot!==active)return;
  if(!n){$('feedback').textContent='Не удалось загрузить заметки.';return;}
  const note=n[spot]; $('note-title').textContent=note.name;$('note-fact').textContent=note.fact;
  $('note-src').textContent=note.sourceName+' ↗';$('note-src').href=note.source;
  $('note').hidden=false;$('manual').setAttribute('aria-expanded','true');$('manual').textContent='Скрыть учебную заметку';
});
