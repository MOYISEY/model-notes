// Original small mesh rendered with Canvas 2D; no WebGL or network assets.
export function rotateDiagram(canvas, drawing) {
  const ctx=canvas.getContext('2d');
  if(!ctx)throw new Error('canvas unavailable');
  const W=360,H=250;
  const mesh=[];
  const rgb={tooth:[179,203,190],inactive:[108,148,128],active:[188,79,38]};
  const subtract=(a,b)=>a.map((v,i)=>v-b[i]);
  const norm=a=>{const l=Math.hypot(...a)||1;return a.map(v=>v/l);};
  const cross=([x,y,z],[u,v,w])=>[y*w-z*v,z*u-x*w,x*v-y*u];
  function polygon(vertices,kind){mesh.push({vertices,kind});}
  // Beveled eight-sided outline with short side faces.
  function tooth(x,y,w,h,angle){
    const corners=[[-.3,-.5],[.3,-.5],[.5,-.3],[.5,.3],[.3,.5],[-.3,.5],[-.5,.3],[-.5,-.3]];
    const a=angle*Math.PI/180;
    const pos=(corner,z,s)=>{const [u,v]=corner;return [x+(u*w*Math.cos(a)-v*h*Math.sin(a))*s,y+(u*w*Math.sin(a)+v*h*Math.cos(a))*s,z];};
    const bottom=corners.map(c=>pos(c,-16,.87)), edge=corners.map(c=>pos(c,-1,1)), top=corners.map(c=>pos(c,5,.83));
    for(let i=0;i<8;i++){
      const j=(i+1)%8;
      polygon([bottom[i],bottom[j],edge[j],edge[i]],'tooth');
      polygon([edge[i],edge[j],top[j],top[i]],'tooth');
    }
    polygon(top,'tooth');polygon([...bottom].reverse(),'tooth');
  }
  for(const toothArgs of [[69,166,38,49,14],[85,118,34,45,32],[118,85,34,40,53],[151,70,29,36,72],[209,70,29,36,-72],[242,85,34,40,-53],[275,118,34,45,-32],[291,166,38,49,-14]])tooth(...toothArgs);
  // Rings with shared joints, not disconnected bars.
  function roundedBeam(points,kind,radius,depth){
    const rings=points.map(([x,y,z],i)=>{
      const [u,v]=points[Math.max(0,i-1)], [s,t]=points[Math.min(points.length-1,i+1)];
      const [dx,dy]=norm([t-v,u-s]);
      return Array.from({length:8},(_,j)=>{
        const phase=j*Math.PI/4;
        return [x+dx*radius*Math.cos(phase),y+dy*radius*Math.cos(phase),z+depth*Math.sin(phase)];
      });
    });
    for(let i=1;i<rings.length;i++)for(let j=0;j<8;j++){
      const k=(j+1)%8;
      polygon([rings[i-1][j],rings[i][j],rings[i][k],rings[i-1][k]],kind);
    }
    polygon(rings[0],kind); polygon([...rings.at(-1)].reverse(),kind);
  }
  // Main beam follows the linked SVG’s arch.
  function curve(a,b,c,n){
    return Array.from({length:n+1},(_,i)=>{const t=i/n,s=1-t;return a.map((v,j)=>v*s*s+2*b[j]*s*t+c[j]*t*t);});
  }
  roundedBeam([...curve([101,178,10],[111,107,14],[180,111,14],9),...curve([180,111,14],[249,107,14],[259,178,10],9).slice(1)],'A',8.5,4.1);
  roundedBeam([[109,148,12],[82,157,11]],'B',4.5,3.2);
  roundedBeam([[251,148,12],[278,157,11]],'B',4.5,3.2);
  roundedBeam([[80,157,11],[66,163,10]],'C',6.5,3.4);
  roundedBeam([[280,157,11],[294,163,10]],'C',6.5,3.4);
  let yaw=-.26,pitch=.52,active='A';
  function project([x,y,z]){
    x-=180;y-=135;
    const a=x*Math.cos(yaw)+z*Math.sin(yaw), b=z*Math.cos(yaw)-x*Math.sin(yaw);
    const c=y*Math.cos(pitch)-b*Math.sin(pitch), d=y*Math.sin(pitch)+b*Math.cos(pitch);
    return [180+a,124+c,d];
  }
  const anchors={A:[180,111,18], B:[269,152,14], C:[293,163,13]};
  const labels={A:[180,164],B:[242,206],C:[319,91]};
  const light=norm([-.35,-.6,.8]);
  function paint(){
    ctx.clearRect(0,0,W,H);
    const faces=mesh.map(f=>{
      const v=f.vertices.map(project);
      return {v,kind:f.kind.trim(),d:v.reduce((sum,p)=>sum+p[2],0)/v.length};
    });
    faces.sort((a,b)=>a.d-b.d);
    for(const {v,kind} of faces){
      const n=norm(cross(subtract(v[1],v[0]),subtract(v[2],v[0])));
      const facing=Math.abs(n.reduce((sum,d,i)=>sum+d*light[i],0));
      const f=.73+facing*.33;
      const color=rgb[kind==='tooth'?'tooth':kind===active?'active':'inactive'].map(x=>Math.min(255,Math.round(x*f)));
      ctx.beginPath();ctx.moveTo(v[0][0],v[0][1]);v.slice(1).forEach(p=>ctx.lineTo(p[0],p[1]));ctx.closePath();
      ctx.fillStyle='rgb('+color.join(',')+')';ctx.fill();
      ctx.strokeStyle='rgba(28,57,47,.14)';ctx.lineWidth=.55;ctx.stroke();
    }
    for(const [k,p] of Object.entries(anchors)){
      const [x,y]=project(p), [u,v]=labels[k];
      drawing.style.setProperty('--spot-'+k.toLowerCase()+'-x',(u/W*100)+'%');
      drawing.style.setProperty('--spot-'+k.toLowerCase()+'-y',(v/H*100)+'%');
      ctx.setLineDash([2,3]);ctx.strokeStyle=k===active?'#7a4528':'#314f46';ctx.lineWidth=1.4;
      ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(u,v);ctx.stroke();ctx.setLineDash([]);
      ctx.beginPath();ctx.arc(x,y,3,0,Math.PI*2);ctx.fillStyle=k===active?'#913c22':'#314f46';ctx.fill();
    }
  }
  function rotate(dx,dy){
    yaw+=dx;pitch=Math.max(-1.12,Math.min(1.12,pitch+dy));
    paint();
  }
  let drag=null;
  canvas.addEventListener('pointerdown',e=>{
    if(!e.isPrimary||e.button!==0)return;
    drag=[e.pointerId,e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener('pointermove',e=>{
    if(!drag||e.pointerId!==drag[0])return;
    const [,x,y]=drag;drag=[e.pointerId,e.clientX,e.clientY];
    rotate((e.clientX-x)*.015,(e.clientY-y)*.012);
  });
  const stop=e=>{if(e.pointerId===drag?.[0])drag=null;};
  for(const type of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(type,stop);
  canvas.addEventListener('keydown',e=>{
    const move={ArrowLeft:[-.22,0],ArrowRight:[.22,0],ArrowUp:[0,-.15],ArrowDown:[0,.15]}[e.key];
    if(!move)return;
    e.preventDefault();rotate(...move);
  });
  return {paint, rotate, active(key){active=key;paint();}};
}
