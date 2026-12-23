let worker=null,seq=0,active=null,waiting=null;
const unavailable=()=>({status:'unavailable',noteId:null});
function reset(){worker?.terminate();worker=null;}
function next(){
 if(active||!waiting)return;
 active=waiting;waiting=null;
 const job=active;
 try{
  if(!worker)worker=new Worker(new URL('./checker-worker.js',import.meta.url),{type:'module'});
 }catch{active=null;job.resolve(unavailable());next();return;}
 const finish=(result,fatal=false)=>{
  if(active!==job)return;
  clearTimeout(job.timer);active=null;if(fatal)reset();job.resolve(result);next();
 };
 job.timer=setTimeout(()=>finish(unavailable(),true),240000);
 worker.onerror=()=>finish(unavailable(),true);
 worker.onmessage=({data})=>{
  if(data.progress!==undefined){(waiting??job).progress(data.progress,data.initializing);return;}
  if(data.id===job.id)finish(data.result,data.fatal);
 };
 worker.postMessage({id:job.id,spot:job.spot,answer:job.answer});
}
export function localReview(spot,answer,progress=()=>{}){
 return new Promise(resolve=>{
  waiting?.resolve(unavailable());
  waiting={id:++seq,spot,answer,progress,resolve};
  next();
 });
}
