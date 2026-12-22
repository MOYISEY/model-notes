import {loadFramework, renderer} from './framework.js';

const limit = (x, min, max) => Math.min(max, Math.max(min, x));
const ease = t => t*t*(3-2*t);
const mix = (a,b,t) => a+(b-a)*t;
const maxLift = 4; // Along glTF +Y, in the same illustrative units as the model.
const initialCamera = () => ({
  yaw:.05, tilt:.49, zoom:.938, dx:0, dy:0, target:[0, 1.47, .25],
  turn:-.02, pitch:.91, widen:-.078
});
const arrows = {left:[-.22,0], right:[.22,0], up:[0,-.15], down:[0,.15]};

function interpolate(from, to, t) {
  // Turn through the short arc even if the user has orbited several times.
  const angle = to.yaw-from.yaw;
  const pose = {
    yaw:from.yaw + Math.atan2(Math.sin(angle),Math.cos(angle))*t,
    zoom:from.zoom * (to.zoom/from.zoom)**t,
    target:from.target.map((v,i) => mix(v,to.target[i],t))
  };
  for (const key of ['tilt','dx','dy','turn','pitch','widen']) pose[key]=mix(from[key],to[key],t);
  return pose;
}

export async function rotateDiagram(canvas, drawing, onChange) {
  const ctx = canvas.getContext('2d');
  if (!ctx) throw Error('Canvas unavailable');
  const {meshes, anchors} = await loadFramework();
  const surface = renderer(canvas, ctx, meshes);
  let active = drawing.dataset.active, camera = initialCamera();
  let support = '5', mode = 'full', numbered = false;
  let close = false, left = false, pending = 0;
  let height = 0, travel = null, raising = null;
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const fingers = new Map();
  let tap = null;

  // Keep the tooth and its rest in frame during separation. The same
  // transform drives shading and picking. The original GLB never moves.
  function framing() {
    const lift = maxLift*height;
    const [x,y,z] = camera.target;
    return {...camera, lift, mode, numbered, target:[x,y+lift*.5,z],
      yaw:camera.yaw+camera.turn*height,
      tilt:limit(camera.tilt+camera.pitch*height,-Math.PI/2,Math.PI/2),
      zoom:camera.zoom/(1+height*camera.widen)};
  }
  function paint() {
    if (pending) cancelAnimationFrame(pending);
    pending = 0;
    if (canvas.hidden) return;
    const now = performance.now();
    if (travel) {
      const t = reduceMotion.matches ? 1 : Math.min(1,(now-travel.start)/540);
      camera = t===1 ? travel.to : interpolate(travel.from,travel.to,ease(t));
      if (t===1) travel = null;
    }
    if (raising) {
      const t = reduceMotion.matches ? 1 : Math.min(1,(now-raising.start)/raising.duration);
      height = t===1 ? raising.to : mix(raising.from,raising.to,ease(t));
      if (t===1) raising = null;
    }
    surface.paint(framing(), active);
    onChange(close, height, raising ? raising.to === 1 : height > 0);
    if (travel || raising) {
      canvas.setAttribute('aria-busy','true');
      schedule();
    } else canvas.removeAttribute('aria-busy');
  }
  function schedule() {
    if (!pending) pending = requestAnimationFrame(paint);
  }
  function reset() {
    travel = raising = null;
    height = 0;
    close = false;
    left = false;
    support = '5';
    camera = initialCamera();
    paint();
  }
  function fly(detail) {
    close = detail;
    const to = initialCamera();
    if (detail) {
      const side = left ? -1 : 1;
      to.target = active === 'A' ? anchors.A : anchors[active+'_'+support+(left ? '_left' : '_right')];
      to.zoom = {A:1.57, B:2.44, C:3.86}[active];
      to.yaw = {A:0, B:-.54, C:-.63}[active]*side;
      to.tilt = {A:.65, B:.76, C:.47}[active];
      if (active === 'A') to.target = [to.target[0],to.target[1],to.target[2]+.98];
      to.turn = active === 'A' ? .04 : side*.32-to.yaw;
      to.pitch = 1.38-to.tilt;
      to.widen = to.zoom/(active === 'A' ? 1.48 : 1.7)-1;
    }
    travel = {from:camera, to, start:performance.now()};
    paint();
  }
  function toggleLift() {
    const to = raising ? 1-raising.to : Number(height === 0);
    raising = {from:height, to, start:performance.now(), duration:Math.max(220,1100*Math.abs(to-height))};
    // A manual macro zoom could leave both pieces outside the viewport.
    // Reframe during the lift. The slider still allows free inspection.
    if (to && !travel && camera.zoom/(1+camera.widen) > (close ? 1.9 : 1.24)) {
      fly(close);
      return;
    }
    paint();
  }
  function setLift(value) {
    raising = null;
    height = limit(value,0,1);
    schedule();
  }
  function rotate(x, y, continuous = false) {
    travel = null;
    camera.yaw += x;
    const pitch = camera.pitch*height;
    camera.tilt = limit(framing().tilt + y, -Math.PI/2, Math.PI/2)-pitch;
    if (continuous) schedule();
    else paint();
  }
  function move(direction) {
    rotate(...arrows[direction]);
  }
  function units() {
    return 1 / (framing().zoom * Math.min(canvas.clientWidth/14.75, canvas.clientHeight/12.9));
  }
  function pan(x, y) {
    const max = 6 * Math.max(0, 1 - 1/framing().zoom);
    camera.dx = limit(camera.dx + x, -max, max);
    camera.dy = limit(camera.dy + y, -max, max);
    schedule();
  }
  function zoomBy(factor, x, y) {
    const old = units();
    travel = null;
    camera.zoom = limit(camera.zoom * factor, .78, 6);
    if (close && framing().zoom <= 1 && factor < 1) {
      fly(false);
      return;
    }
    const change = units()-old;
    const rect = canvas.getBoundingClientRect();
    pan(x === undefined ? 0 : (x-rect.left-rect.width/2)*change,
        y === undefined ? 0 : (y-rect.top-rect.height/2)*change);
  }
  function zoom(action) {
    if (action === 'reset') reset();
    else zoomBy(action === 'in' ? 1.27 : 1/1.27);
  }
  function choose(e) {
    const mesh = surface.hit(e.clientX, e.clientY, e.pointerType === 'touch' ? 7 : 2);
    if (!mesh) return;
    left = mesh.left;
    if (mesh.support) support = mesh.support;
    drawing.querySelector('[data-spot="'+mesh.kind+'"]').click();
    if (close && active === mesh.kind) fly(true);
  }
  canvas.addEventListener('pointerdown', e => {
    if (e.button !== 0 || fingers.size >= 2) return;
    canvas.setPointerCapture(e.pointerId);
    fingers.set(e.pointerId, e);
    tap = fingers.size === 1 ? e : null;
  });
  canvas.addEventListener('pointermove', e => {
    const p = fingers.get(e.pointerId);
    if (!p) return;
    if (tap && Math.hypot(e.clientX-tap.clientX,e.clientY-tap.clientY) < 4) return;
    tap = null;
    fingers.set(e.pointerId, e);
    const x = e.clientX-p.clientX, y = e.clientY-p.clientY;
    if (fingers.size === 2) {
      const other = [...fingers.values()].find(v => v !== e);
      const distance = v => Math.hypot(v.clientX-other.clientX,v.clientY-other.clientY);
      if (distance(p) > 2) zoomBy(distance(e)/distance(p),
        (other.clientX+p.clientX)/2, (other.clientY+p.clientY)/2);
      pan(x*units()/2, y*units()/2);
    } else if (e.shiftKey) {
      travel = null;
      pan(x*units(), y*units());
    } else {
      rotate(-x*.012, y*.011, true);
    }
  });
  function finish(e) {
    if (!fingers.delete(e.pointerId)) return;
    if (e.type === 'pointerup' && tap) choose(e);
    if (!fingers.size && pending) paint();
    tap = null;
  }
  for (const event of ['pointerup','pointercancel','lostpointercapture']) {
    canvas.addEventListener(event, finish);
  }
  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    const delta = e.deltaY*(e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? canvas.clientHeight : 1);
    zoomBy(Math.exp(-limit(delta,-240,240)*.0022), e.clientX, e.clientY);
  }, {passive:false});
  canvas.addEventListener('keydown', e => {
    const direction = e.key.startsWith('Arrow') && e.key.slice(5).toLowerCase();
    if (direction && arrows[direction]) move(direction);
    else if (e.key === '+' || e.key === '=') zoom('in');
    else if (e.key === '-') zoom('out');
    else if (e.key === '0' || e.key === 'Home') reset();
    else return;
    e.preventDefault();
  });
  new ResizeObserver(schedule).observe(canvas);
  return {
    move, zoom, toggleLift, setLift,
    setLayers(selected, showNumbers) {
      if (selected === 'teeth' && mode !== selected) {
        height = 0;
        raising = null;
      }
      mode = selected;
      numbered = showNumbers;
      paint();
    },
    focusPart() { fly(!close); },
    pause() {
      if (travel) camera = travel.to;
      travel = raising = null;
      if (pending) cancelAnimationFrame(pending);
      pending = 0;
      fingers.clear();
      tap = null;
      canvas.removeAttribute('aria-busy');
    },
    active(key) {
      const changed = active !== key;
      active = key;
      if (changed && (close || camera.zoom > 1.5)) fly(close);
      else paint();
    }
  };
}
