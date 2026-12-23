// Small exercise vocabulary, not a general-purpose grammar checker.
// Suggestions are advisory; they never alter the answer or the model verdict.
const words = {
  ru: ['противоположные','противоположных','противоположными','стороны','сторонам','сторонами','сторонах','сторон',
    'соединяет','соединяются','соединить','присоединяет','соединение','соединитель','соединителя','соединителю','соединителем','соединители','соединителей',
    'окклюзионный','окклюзионная','окклюзионное','окклюзионные','окклюзионную','окклюзионной','окклюзионных','окклюзионным',
    'жевательная','жевательной','жевательную','жевательные','жевательных','жевательным',
    'поверхность','поверхности','поверхностям','поверхностью','вертикально','вертикальная','вертикальную','вертикальной','вертикальный','вертикального','вертикальным','вертикальные','вертикали',
    'накладка','накладки','накладку','накладке','накладкой','накладок','накладкам','накладками','накладках',
    'опора','опоры','опоре','опору','опорой','опорою','опор','опорам','опорами','опорах','опорный','опорного','опорному','опорной','опорным','опорные','опорных','опорными',
    'каркас','каркаса','каркасу','каркасе','каркасом','каркасы','располагается','расположена','расположен','проседание','проседания','проседанию'],
  en: ['occlusal','connector','connectors','connects','connect','connected','connecting','connection','connections',
    'abutment','abutments','framework','frameworks','opposite','opposites','opposing','chewing','biting','surface','surfaces','vertical','vertically',
    'support','supports','supporting','supported','attaches','attach','attached','attaching','attachment','denture','dentures','tooth','teeth','sides','side','major','minor','continuous']
};
const aliases={
  ru:{соеденяет:'соединяет',присоеденяет:'присоединяет',соеденитель:'соединитель',соеденителем:'соединителем',
    оклюзионую:'окклюзионную',окклюзионую:'окклюзионную',оклюзионной:'окклюзионной',оклюзионная:'окклюзионная',
    жевательнай:'жевательной',вертекальной:'вертикальной',вертекальную:'вертикальную',протевоположные:'противоположные',
    распологается:'располагается',повехности:'поверхности',поверности:'поверхности',опрного:'опорного',
    верикальную:'вертикальную',вертикалную:'вертикальную',соединитль:'соединитель',строны:'стороны',жевателной:'жевательной',вертикалной:'вертикальной'},
  en:{majour:'major',occlusel:'occlusal',connektor:'connector',connectr:'connector',surfas:'surface',vertikal:'vertical',abutmnt:'abutment',abutmant:'abutment',toth:'tooth',oposit:'opposite',connecs:'connects',suport:'support'}
};
const known=new Set([...words.ru,...words.en]);
// Only a missing letter, a repeated letter, or adjacent transposition for
// long technical terms. Don't replace valid inflections or guess synonyms.
function mechanicalTypo(from,to){
  if(to.length<7)return false;
  if(from.length===to.length-1)
    return [...to].some((_,i)=>to.slice(0,i)+to.slice(i+1)===from);
  if(from.length===to.length+1)
    return [...from].some((v,i)=>v===from[i+1] && from.slice(0,i)+from.slice(i+1)===to);
  if(from.length===to.length)
    return [...from].some((v,i)=>i+1<from.length && v!==from[i+1] && from.slice(0,i)+from[i+1]+v+from.slice(i+2)===to);
  return false;
}
export function spellingSuggestions(answer) {
  const fixes=[], seen=new Set();
  for(const raw of answer.match(/[\p{L}]+/gu)??[]){
    const w=raw.toLowerCase();
    if(known.has(w)||seen.has(w))continue;
    let lang=/^[а-яё]+$/u.test(w)?'ru':/^[a-z]+$/.test(w)?'en':null;
    if(!lang)continue;
    let correction=aliases[lang][w];
    if(typeof correction!=='string'){
      const candidates=words[lang].filter(term=>mechanicalTypo(w,term));
      if(candidates.length===1)correction=candidates[0];else continue;
    }
    seen.add(w);
    if(raw===raw.toUpperCase())correction=correction.toUpperCase();
    else if(raw[0]===raw[0].toUpperCase())correction=correction[0].toUpperCase()+correction.slice(1);
    fixes.push({from:raw,to:correction});
    if(fixes.length>=5)break;
  }
  return fixes;
}
