import {loadPyodide} from './runtime/pyodide.mjs';
import * as ort from './runtime/ort.wasm.min.mjs';
import {Tokenizer} from './runtime/tokenizers.min.mjs';
const base='https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7/resolve/b5113eb38ab63efdd7f280f8c144ea8b13f978ce/';
const e5base='https://huggingface.co/Xenova/multilingual-e5-small/resolve/761b726dd34fb83930e26aab4e9ac3899aa1fa78/';
const assets={
 'config.json':[1093,'bc7b85f164a17c1b007d87fb99d3676f4a4d2e6511d2288dd3f5334dc0f34e6b'],
 'tokenizer.json':[16316151,'e23095eb61ba944c7be3a5d3e8ec19e37ce7ced0daa03550bde03e83c21b3f8a'],
 'model.onnx':[338679133,'18307c3bcb5d896a624c077af061b259d341829f3d13c8b3d49a044e28d4fe6a']
};
const e5assets={"config.json": [658, "cb99455288675345e1a4f411438d5d0adbba5fbd3a67ea4fb03c015433b996c1"], "tokenizer.json": [17082730, "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39"], "model.onnx": [118308185, "f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193"]};
let py,tokenizer,session,labels,initialized,busy=false;
let e5Tokenizer,e5Session,e5init;
const url=p=>new URL(p,import.meta.url).href;
async function bytes(name,which=assets,root=base) {
 const [size,digest]=which[name];
 const res=await fetch(root+(name==='model.onnx'?'onnx/model_quantized.onnx':name),{credentials:'omit',referrerPolicy:'no-referrer'});
 if(!res.ok||!res.body)throw Error('download');
 const reader=res.body.getReader(), out=new Uint8Array(size);let at=0,next=0;
 try {
  for (;;) {
   const {value,done}=await reader.read();if(done)break;
   if(at+value.length>size)throw Error('size');
   out.set(value,at);at+=value.length;
   if(name==='model.onnx'&&at>=next){postMessage({progress:Math.floor(100*at/size)});next=at+size/100;}
  }
 }finally{reader.releaseLock();}
 if(at!==size)throw Error('size');
 const hex=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',out)),b=>b.toString(16).padStart(2,'0')).join('');
 if(hex!==digest)throw Error('integrity');
 return out;
}
async function init(){
 const local=p=>fetch(url(p),{credentials:'omit'}).then(r=>{if(!r.ok)throw Error('asset');return r.text();});
 py=await loadPyodide({indexURL:url('./runtime/'),fullStdLib:false});
 py.globals.set('NOTES_JSON',await local('notes.json'));
 py.globals.set('PARAMS_JSON',await local('rubric-v4.json'));
 py.runPython(await local('rules.py'));
 const dec=new TextDecoder();
 const cfg=JSON.parse(dec.decode(await bytes('config.json')));
 labels=[0,1,2].map(i=>cfg.id2label[i].toLowerCase());
 if(new Set(labels).size!==3||!['entailment','neutral','contradiction'].every(x=>labels.includes(x)))throw Error('labels');
 tokenizer=new Tokenizer(JSON.parse(dec.decode(await bytes('tokenizer.json'))),{});
 ort.env.wasm.numThreads=1;
 ort.env.wasm.wasmPaths=url('./runtime/');
 let weights=await bytes('model.onnx');
 postMessage({progress:100,initializing:true});
 session=await ort.InferenceSession.create(weights,{executionProviders:['wasm'],graphOptimizationLevel:'all'});
 weights=null;
 postMessage({ready:true});
}
async function batchScore(pairs) {
 const enc=pairs.map(([a,h])=>tokenizer.encode(a,{text_pair:h,return_token_type_ids:true,truncation:true,max_length:120}));
 const len=Math.max(...enc.map(e=>e.ids.length)), n=enc.length;
 const fields={input_ids:'ids',attention_mask:'attention_mask',token_type_ids:'token_type_ids'};
 const feeds=Object.fromEntries(session.inputNames.map(name=>{
  const values=enc.flatMap(e=>{const a=e[fields[name]];return [...a,...Array(len-a.length).fill(0)];});
  return [name,new ort.Tensor('int64',BigInt64Array.from(values,v=>BigInt(v)),[n,len])];
 }));
 const out=await session.run(feeds), logits=Array.from(out[session.outputNames[0]].data);
 Object.values(out).forEach(x=>x.dispose());Object.values(feeds).forEach(x=>x.dispose());
 return Array.from({length:n},(_,i)=>{const row=logits.slice(i*3,i*3+3);const exp=row.map(x=>Math.exp(x-Math.max(...row))),sum=exp.reduce((a,b)=>a+b,0);return Object.fromEntries(labels.map((k,j)=>[k,exp[j]/sum]));});
}
async function score(a,h){return (await batchScore([[a,h]]))[0];}
async function initEmbedding(){
 const dec=new TextDecoder();
 e5Tokenizer=new Tokenizer(JSON.parse(dec.decode(await bytes('tokenizer.json',e5assets,e5base))),{});
 await bytes('config.json',e5assets,e5base);
 const weights=await bytes('model.onnx',e5assets,e5base);
 e5Session=await ort.InferenceSession.create(weights,{executionProviders:['wasm'],graphOptimizationLevel:'all'});
}
async function embedding(answer){
 e5init??=initEmbedding();await e5init;
 const e=e5Tokenizer.encode('query: '+answer,{return_token_type_ids:true,truncation:true,max_length:120});
 const fields={input_ids:e.ids,attention_mask:e.attention_mask??Array(e.ids.length).fill(1),token_type_ids:e.token_type_ids??e.type_ids??Array(e.ids.length).fill(0)};
 const feeds=Object.fromEntries(e5Session.inputNames.map(n=>[n,new ort.Tensor('int64',BigInt64Array.from(fields[n],v=>BigInt(v)),[1,e.ids.length])]));
 const out=await e5Session.run(feeds), t=out[e5Session.outputNames[0]], w=t.dims[t.dims.length-1];
 if(t.dims.length!==3||t.dims[1]!==e.ids.length)throw Error('embedding dimensions');
 const vec=Array(w).fill(0);let count=0;
 for(let i=0;i<e.ids.length;i++){if(!fields.attention_mask[i])continue;count++;for(let j=0;j<w;j++)vec[j]+=t.data[i*w+j];}
 Object.values(out).forEach(x=>x.dispose());Object.values(feeds).forEach(x=>x.dispose());
 if(!count)throw Error('embedding mask');
 const length=Math.sqrt(vec.reduce((a,b)=>a+b*b,0));if(!length)throw Error('embedding norm');
 return vec.map(x=>x/length);
}
self.onmessage=async ({data})=>{
 if(busy)return;
 const {id,spot,answer}=data;
 if(!Number.isSafeInteger(id)||!['A','B','C'].includes(spot)||typeof answer!=='string'||!answer.trim()||answer.length>220){
  postMessage({id,result:{status:'unavailable',noteId:null}});return;
 }
 busy=true;
 try {
  initialized??=init();
  await initialized;
  py.runPython('start_review()');
  const step=py.globals.get('browser_step'), add=py.globals.get('add_score'), addBatch=py.globals.get('add_batch'), addEmbedding=py.globals.get('add_embedding');
  let result;
  try{
   for(let i=0;i<96;i++){
    result=JSON.parse(step(spot,answer));
    if(result.needScore){const [a,h]=result.needScore;add(a,h,JSON.stringify(await score(a,h)));}
    else if(result.needBatch){addBatch(JSON.stringify(result.needBatch),JSON.stringify(await batchScore(result.needBatch)));}
    else if(result.needEmbedding){
      // The primary checker is still usable when the optional second model
      // fails to download or initialize. Return evidence uncertainty, not a
      // fatal worker reset that would force another primary download.
      let vector=null;
      try {vector=await embedding(result.needEmbedding);}
      catch {e5init=null;e5Tokenizer=null;if(e5Session){try{await e5Session.release();}catch{}e5Session=null;}}
      addEmbedding(result.needEmbedding,JSON.stringify(vector));
    }
    else break;
   }
  }finally{step.destroy();add.destroy();addBatch.destroy();addEmbedding.destroy();py.runPython('start_review()');}
  if(!result||result.needScore||result.needBatch||result.needEmbedding)throw Error('review');
  postMessage({id,result});
 }catch{
  postMessage({id,result:{status:'unavailable',noteId:null},fatal:true});
 }finally{busy=false;}
};
