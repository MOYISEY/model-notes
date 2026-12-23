import {spellingSuggestions} from './feedback.mjs';
import {localReview} from "./checker.js";
const $=id=>document.getElementById(id);
const initial={A:'RPD-MAJOR-01',B:'RPD-MINOR-01',C:'RPD-REST-01'};
const answers={};
const reviews={};
const studied = new Set();
const named = new Set();
const order = ['A', 'B', 'C'];
const session = {};
let earlierPass = null;
const sampleCases = {
  ru:[
    ['A','Объединяет элементы протеза на правой и левой сторонах зубной дуги.','matched'],
    ['B','Связывает окклюзионную накладку с большим соединителем.','matched'],
    ['C','Располагается на жевательной поверхности зуба.','not_enough'],
    ['C','Располагается на жевательной поверхности зуба и обеспечивает вертикальную опору протеза.','matched'],
  ],
  en:[
    ['A','It joins the parts of the denture framework on opposite sides of the dental arch.','matched'],
    ['B','It links the occlusal rest back to the main bar.','matched'],
    ['C','It rests on the chewing surface.','not_enough'],
    ['C','It rests on the occlusal surface of the tooth and provides vertical support.','matched'],
  ],
};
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
    demoTitle:'Пример проверки без загрузки модели',
    demoDescription:'Записанные результаты реальных проверок этой версии. Это пример, а не запуск ИИ и не оценка твоего ответа.',
    evidenceTitle:'С чем сравнивался ответ',
    evidenceDescription:'Критерий задан учебной заметкой. Модель проверяет сходство смысла, но не подтверждает все отдельные утверждения.',
    sessionTitle:'Итог тренировки',
    sessionDescription:'Первый и последний полученные ответы проверки; не оценка знаний. Наброски и ответы не сохраняются после перезагрузки.',
    recallOffer:'Все точки разобраны. Попробуй вспомнить их ещё раз без раскрытых названий и прошлых ответов.',
    recallStart:'Повторить по памяти',
    recallNotice:'Второй проход: сначала вспомни, затем проверь себя.',
    firstLabel:'Первая проверка',lastLabel:'Последняя',earlierLabel:'Предыдущий проход',readLabel:'Заметка прочитана',noAttempt:'Нет проверки',
    retry:'Повторить точку', attempts:'Проверок',
    sessionStatus:{matched:'Основная мысль распознана',partial:'Частично распознано',not_enough:'Смысл не подтверждён',unsupported:'Вне упражнения',unavailable:'Проверка недоступна'},
    reading:'Режим чтения откроет название и ответ без проверки.', noteError:'Не удалось загрузить заметки.',
    downloadNotice:'Проверка работает на этом устройстве. Первая проверка загрузит около 383 МБ модели и среды запуска. При сложном пересказе может понадобиться ещё 135 МБ; ответы остаются на устройстве.',
    checking:'Проверяю смысл ответа…', changed:'Ответ изменился. Проверь его ещё раз.',
    spelling:'Возможные опечатки (отдельно от проверки смысла)', applySpelling:'Внести исправления в ответ', sourceFact:'Источник заметки', sourceHint:'Источник подсказки', noteInRu:'Пока эта заметка доступна только на русском.',
    uncheckedClaim:'Основная мысль распознана, но весь ответ не подтверждён. Сверь дополнительное утверждение с заметкой.',
    diagnostic:{
      a_conflict:'Проверь связь между двумя сторонами: проследи длинную дугу от одного конца к другому.',
      b_conflict:'Ты исключил основной соединитель. Проследи короткую перемычку от накладки: где находится её другой конец?',
      c_conflict:'Ты указал только горизонтальную опору. Подумай, что происходит с протезом при вертикальной нагрузке.',
      a_sides:'Связь между деталями описана не полностью. Проследи длинную дугу: какие две стороны каркаса она объединяет?',
      a_link:'Уточни действие выделенной дуги: она объединяет или разделяет эти стороны?',
      b_main:'Проследи перемычку от накладки. К какому элементу каркаса ведёт другой конец?',
      b_rest:'Проследи перемычку от основной дуги к зубу. Какую деталь она соединяет с дугой?',
      c_support:'Уточни функцию накладки: какое движение протеза она ограничивает при нагрузке?',
      c_place:'Уточни расположение: на какой поверхности зуба находится накладка?',
      both_terms_unconfirmed:'Ты упомянул ключевые понятия. ИИ не смог подтвердить, что они правильно связаны. Это не означает, что ответ неверен. При желании раскрой критерий под ответом.',
      secondary_unavailable:'Дополнительная проверка формулировки недоступна. Это не означает, что ответ неверен. Раскрой критерий под ответом или повтори попытку.',
      compare_criterion:'Не удалось подтвердить смысл автоматически. Это не означает, что ответ неверен. Раскрой критерий под ответом.'
    },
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
    demoTitle:'See an example without loading the model',
    demoDescription:'Recorded results from real checks with this version. These examples are not live inference or an assessment of your answer.',
    evidenceTitle:'What the answer was compared with',
    evidenceDescription:'The study note provides the comparison criterion. The model checks similarity of meaning; it cannot verify every individual claim.',
    sessionTitle:'Practice review',
    sessionDescription:'First and latest checker responses, not a grade. Drafts and practice history disappear when you reload.',
    recallOffer:'All points reviewed. Try recalling them again, without the revealed names or previous answers.',
    recallStart:'Recall from memory',
    recallNotice:'Second pass: recall each part before checking.',
    firstLabel:'First check',lastLabel:'Last check',earlierLabel:'Previous pass',readLabel:'Note opened',noAttempt:'No check',
    retry:'Retry point',attempts:'Checks',
    sessionStatus:{matched:'Key idea recognized',partial:'Partly recognized',not_enough:'Meaning unconfirmed',unsupported:'Outside exercise',unavailable:'Checker unavailable'},
    reading:'Reading mode shows the part’s name and answer without checking yours.', noteError:'The study notes could not be loaded.',
    downloadNotice:'Checking runs on this device. The first check downloads about 383 MB of model and runtime files. Difficult paraphrases may require a further 135 MB; answers stay on the device.',
    checking:'Checking the meaning of your answer…', changed:'Your answer changed. Check it again.',
    spelling:'Possible spelling slips (separate from meaning)', applySpelling:'Apply spelling suggestions', sourceFact:'Source for this note', sourceHint:'Source for this hint', noteInRu:'This note is currently available in Russian only.',
    uncheckedClaim:'The key idea was recognized, but the full answer is unconfirmed. Compare the additional claim with the note.',
    diagnostic:{
      a_conflict:'Check the connection between the two sides. Trace the long bar from one end to the other.',
      b_conflict:'You excluded the main connector. Follow the short link from the rest to its other end.',
      c_conflict:'You described only horizontal support. What happens under vertical load?',
      a_sides:'Follow the long bar. Which two sides of the framework does it join?',
      a_link:'What does the highlighted bar do to those sides: join them or separate them?',
      b_main:'Follow the link from the rest. Which framework component sits at its other end?',
      b_rest:'Follow the link from the main bar toward the tooth. Which component does it connect to?',
      c_support:'Which movement of the denture does the rest resist under load?',
      c_place:'Which surface of the tooth does the highlighted rest sit on?',
      both_terms_unconfirmed:'You mentioned the key concepts. The checker could not confirm how they are related. That does not mean your answer is wrong. Open the criterion below if you want to compare.',
      secondary_unavailable:'The additional wording check is unavailable. This does not mean your answer is wrong. Open the criterion below or try again.',
      compare_criterion:'The meaning could not be confirmed automatically. This does not mean your answer is wrong. Open the criterion below to compare.'
    },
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
function appendText(parent,tag,text,className){
  const el=document.createElement(tag);el.textContent=text;if(className)el.className=className;parent.append(el);return el;
}
function renderDemo(){
  const box=$('demo-cases');box.replaceChildren();
  for(const [spot,answer,status] of sampleCases[language]){
    const row=appendText(box,'li','');appendText(row,'strong',spot);
    const body=appendText(row,'div','');appendText(body,'p',answer);
    appendText(body,'p',copy().sessionStatus[status],'lesson-caption');
  }
}
function updateHistory(spot,status){
  const item=session[spot]??=( {count:0,first:null,last:null,read:false} );
  item.count++;if(!item.first)item.first=status;item.last=status;
}
function historyText(status){return status ? copy().sessionStatus[status] : copy().noAttempt;}
function renderSession(){
  const box=$('session-list');box.replaceChildren();
  $('session-review').hidden=!Object.keys(session).length&&!earlierPass;
  $('recall-notice').hidden=!earlierPass;
  $('recall-action').hidden=!!earlierPass||studied.size!==order.length;
  for(const key of order){
    const row=appendText(box,'li','');appendText(row,'strong',key);
    const body=appendText(row,'div','');const item=session[key];const old=earlierPass?.[key];
    if(old)appendText(body,'p',copy().earlierLabel+': '+(old.last?historyText(old.last):old.read?copy().readLabel:copy().noAttempt),'lesson-caption');
    if(item?.count){
      appendText(body,'p',copy().firstLabel+': '+historyText(item.first),'lesson-caption');
      appendText(body,'p',copy().lastLabel+': '+historyText(item.last));
      appendText(body,'p',copy().attempts+': '+item.count+(item.read?' · '+copy().readLabel:''),'lesson-caption');
    }else appendText(body,'p',item?.read?copy().readLabel:copy().noAttempt,'lesson-caption');
    if(item?.last&&item.last!=='matched'){
      const b=appendText(body,'button',copy().retry+' '+key,'plain');b.type='button';b.dataset.retry=key;
      b.addEventListener('click',()=>retryPoint(key));
    }
  }
}
function retryPoint(key){
  setSpot(key);++request;delete reviews[key];delete answers[key];
  $('answer').value='';$('submit').disabled=false;
  feedback=null;examined=false;closeNote();$('evidence').open=false;
  renderFeedback();renderProgress();$('answer').focus();
}
$('recall-start').addEventListener('click',()=>{
  if(earlierPass||studied.size!==order.length)return;
  earlierPass=Object.fromEntries(Object.entries(session).map(([k,v])=>[k,{...v}]));
  setSpot('A');
  for(const key of order){delete session[key];delete answers[key];delete reviews[key];}
  studied.clear();named.clear();
  $('walkthrough').open=false;$('walkthrough').hidden=true;retryPoint('A');
});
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
  renderAtlas(); renderSession();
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
  renderPrompt(); renderFeedback(); renderNote(); renderManual(); renderProgress(); renderDemo();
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
  examined=false; closeNote(); feedback=null; $('evidence').open=false;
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
  const evidence=$('evidence');evidence.hidden=true;
  const relevant=feedback?.status&&['matched','partial','not_enough'].includes(feedback.status)&&notes?.[active];
  if(relevant){
    const {data,lang}=localized(notes[active]);
    $('evidence-fact').textContent=data.criterion;$('evidence-fact').lang=lang;
    $('evidence-source').href=notes[active].source;$('evidence-source').textContent=data.sourceName;$('evidence-source').lang=lang;
    evidence.hidden=false;
  }else evidence.open=false;
  if(!feedback)return;
  if(feedback.message){box.textContent=copy()[feedback.message];return;}
  const {status,missing,uncheckedClaim,feedbackCode}=feedback;
  const p=document.createElement('p');
  p.textContent=uncheckedClaim?copy().uncheckedClaim:feedbackCode?copy().diagnostic[feedbackCode]:copy().result[status];
  if(status==='matched') p.className='match-status';
  box.append(p);
  if(!['matched','partial','not_enough'].includes(status))return;
  const slips=spellingSuggestions(feedback.answer??'');
  if(slips.length){
    const section=document.createElement('div');section.className='spelling-feedback';
    appendText(section,'p',copy().spelling,'lesson-caption');
    const list=document.createElement('ul');
    for(const {from,to} of slips)appendText(list,'li',from+' → '+to);
    section.append(list);
    const apply=appendText(section,'button',copy().applySpelling,'plain');apply.type='button';
    const reviewedAnswer=feedback.answer;
    apply.addEventListener('click',()=>{
      const field=$('answer');
      if(field.value.trim()!==reviewedAnswer)return;
      const replacements=new Map(slips.map(({from,to})=>[from,to]));
      field.value=field.value.replace(/[\p{L}]+/gu,word=>replacements.get(word)??word);
      field.dispatchEvent(new Event('input',{bubbles:true}));field.focus();
    });
    box.append(section);
  }
  const note=notes?.[active]; if(!note)return;
  const {data,lang}=localized(note);
  const explanation=document.createElement('p');
  explanation.lang=lang; explanation.className='source-copy';
  // Guided diagnostic already supplies the next step. The complete source
  // criterion remains in an explicit disclosure rather than being forced on
  // the learner after their first incomplete attempt.
  if(!feedbackCode || status==='matched' || uncheckedClaim){
    explanation.textContent=missing ? copy().missing[missing] : data[status==='matched'||uncheckedClaim?'fact':'hint'];
    if(missing)explanation.lang=language;
    box.append(explanation);
  }
  box.append(sourceLink(note,copy()[status==='matched'||uncheckedClaim?'sourceFact':'sourceHint']));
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
    const result=await localReview(spot,answer,(progress,initializing)=>{if(id!==request)return; $('feedback').textContent=language==='en'?(initializing?'Starting the local model…':`Downloading model: ${progress}%`):(initializing?'Запускаю локальную модель…':`Загрузка модели: ${progress}%`);});
    if(id!==request)return;
    const valid=Object.hasOwn(copy().result,result?.status) && (['unavailable','unsupported'].includes(result.status)?result.noteId===null:result.noteId===initial[spot]);
    const status=valid?result.status:'unavailable';
    const missing=spot==='C' && ['partial','not_enough'].includes(status) &&
      Array.isArray(result.missing) && result.missing.length===1 && Object.hasOwn(copy().missing,result.missing[0]) ? result.missing[0] : null;
    const uncheckedClaim=status==='partial' && result.uncheckedClaim===true;
    const allowed={A:['a_link','a_sides','a_conflict'],B:['b_rest','b_main','b_conflict'],C:['c_place','c_support','c_conflict']}[spot];
    const feedbackCode=!uncheckedClaim&&['partial','not_enough'].includes(status)&&[...allowed,'compare_criterion','secondary_unavailable','both_terms_unconfirmed'].includes(result.feedbackCode)?result.feedbackCode:null;
    feedback={answer,status,missing,uncheckedClaim,feedbackCode};
    updateHistory(spot,status);
    if(status==='unavailable')delete reviews[spot];
    else reviews[spot]=feedback;
    if(status==='matched'){studied.add(spot);named.add(spot);}
    renderFeedback(); renderProgress();
  }catch{if(id===request){delete reviews[spot];feedback={answer,status:'unavailable'};updateHistory(spot,'unavailable');renderFeedback();renderProgress();}}
  finally{if(id===request)$('submit').disabled=false;}
});
$('manual').addEventListener('click',async ()=>{
  if(!$('note').hidden){closeNote();return;}
  const spot=active, id=request;
  const n=await readNotes().catch(()=>null); if(spot!==active||id!==request)return;
  if(!n?.[spot]){feedback={message:'noteError'};renderFeedback();return;}
  $('note').hidden=false; studied.add(spot); (session[spot]??={count:0,first:null,last:null,read:false}).read=true; renderNote(); renderManual(); renderProgress();
});
document.querySelectorAll('[data-language]').forEach(b=>b.addEventListener('click',()=>setLanguage(b.dataset.language,true)));
$('locale').hidden=false;
setLanguage(location.hash==='#en'?'en':'ru');
window.addEventListener('hashchange',()=>setLanguage(location.hash==='#en'?'en':'ru'));
// Keep the static diagram usable without offering controls that cannot respond.
document.querySelectorAll('[data-spot]').forEach(b=>{ b.disabled=false; });
$('review').hidden=$('manual').hidden=$('walkthrough').hidden=false;
