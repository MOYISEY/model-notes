// Small reader for the bundled Blender export. It deliberately accepts only
// indexed, uncompressed triangles with normals and translation-only nodes.
function decode(buffer) {
  const header = new DataView(buffer);
  const u32 = offset => header.getUint32(offset, true);
  if (u32(0) !== 0x46546c67 || u32(4) !== 2 || u32(8) !== buffer.byteLength ||
      u32(16) !== 0x4e4f534a) throw Error('Invalid GLB');
  const end = 20 + u32(12);
  const doc = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 20, u32(12))));
  if (u32(end + 4) !== 0x004e4942 || end + 8 + u32(end) !== buffer.byteLength)
    throw Error('Missing GLB binary chunk');

  function accessor(id, type = 'VEC3') {
    const a = doc.accessors[id], view = doc.bufferViews[a.bufferView];
    const Type = type === 'VEC3' ? Float32Array : Uint16Array;
    const length = a.count * ({SCALAR:1,VEC3:3,VEC4:4})[type];
    const offset = a.byteOffset ?? 0;
    if (view.buffer !== 0 || view.byteStride || a.sparse ||
        a.type !== type || a.componentType !== (type === 'VEC3' ? 5126 : 5123) ||
        !!a.normalized !== (type === 'VEC4') ||
        offset + length * Type.BYTES_PER_ELEMENT > view.byteLength)
      throw Error('Unsupported GLB attribute');
    return new Type(buffer, end + 8 + (view.byteOffset ?? 0) + offset, length);
  }

  const parts = {part_A_major_connector:'A', part_B_minor_connector:'B', part_C_occlusal_rest:'C',
    clasp_assemblies:'clasp', retention_grids:'grid', removable_bases:'base', replacement_teeth:'replacement'};
  const meshes = [], anchors = {};
  function visit(id, parent, part) {
    const node = doc.nodes[id];
    if (node.matrix || node.rotation || node.scale) throw Error('Unexpected GLB transform');
    const origin = parent.map((v, i) => v + (node.translation?.[i] ?? 0));
    const key = parts[node.name] ?? part;
    if (node.name.startsWith('anchor_')) anchors[node.name.slice(7)] = origin;
    if (node.mesh !== undefined) {
      for (const p of doc.meshes[node.mesh].primitives) {
        const position = accessor(p.attributes.POSITION);
        const normal = accessor(p.attributes.NORMAL);
        const index = accessor(p.indices, 'SCALAR');
        // Baked diffuse visibility of the stationary cast and crowns only.
        const colors = p.attributes.COLOR_0;
        const ao = colors === undefined ? null : accessor(colors, 'VEC4');
        if ((p.mode ?? 4) !== 4 || index.length % 3 || position.length !== normal.length ||
            (ao && ao.length * 3 !== position.length * 4) ||
            index.some(v => v * 3 >= position.length)) throw Error('Invalid surface');
        for (let i = 0; i < position.length; i++) position[i] += origin[i % 3];
        const kind = key || (node.name === 'cast_base' ? 'cast' : 'tooth');
        const metal = ['A','B','C','clasp','grid'].includes(kind);
        const fdi = /^(?:tooth|replacement)_(\d{2})$/.exec(node.name)?.[1];
        const support = /^(?:B|C|clasp)_([57])_(?:left|right)$/.exec(node.name)?.[1];
        meshes.push({position, normal, index, ao, kind, metal, fdi, support, left: node.name.endsWith('_left'),
          // Projected x, y, depth and either RGB or material lookup coordinates.
          vertices: new Float32Array(position.length * 2)});
      }
    }
    for (const child of node.children ?? []) visit(child, origin, key);
  }
  for (const id of doc.scenes[doc.scene ?? 0].nodes) visit(id, [0,0,0], null);
  const expected = {A:1,B:4,C:4,clasp:4,grid:2,cast:1,tooth:12,base:2,replacement:2};
  for (const [kind, count] of Object.entries(expected)) {
    if (meshes.filter(m => m.kind === kind).length !== count) throw Error('Incomplete arch');
  }
  if (!anchors.A) throw Error('Missing arch marker');
  for (const mesh of meshes) {
    if (mesh.kind !== 'B' && mesh.kind !== 'C') continue;
    mesh.anchor = mesh.kind+'_'+mesh.support+(mesh.left ? '_left' : '_right');
    if (!anchors[mesh.anchor]) throw Error('Missing support marker');
  }
  return {meshes, anchors};
}

export async function loadFramework() {
  const response = await fetch(new URL('./model-notes-framework.glb', import.meta.url));
  if (!response.ok) throw Error('Cannot load arch');
  return decode(await response.arrayBuffer());
}

// A studio reflection map for satin silver. Index by the interpolated
// view-space normal so highlights travel continuously across the joins.
function studio() {
  const silver = new Uint8ClampedArray(256*256*3), blue = new Uint8ClampedArray(silver.length);
  const strip = (x, width) => 1/(1+(x/width)**2);
  for (let i = 0; i < 256*256; i++) {
    const x = (i%256-127.5)/127.5, y = ((i>>8)-127.5)/127.5;
    const z = Math.sqrt(Math.max(0,1-x*x-y*y));
    const u = 2*x*z, v = 2*y*z, w = 2*z*z-1;
    const horizon = .26*u+.94*v-.18*w;
    const key = strip(horizon+.68,.32);
    const rim = strip(.92*u-.33*v-.53*w-.39,.15);
    const bounce = strip(horizon-.75,.24);
    const dark = strip(horizon-.24,.19);
    const exposure = 124 + 112*key + 77*rim + 60*bounce - 77*dark + 43*(1-z)**3;
    const value = exposure < 219 ? exposure : 219+31*Math.tanh((exposure-219)/31);
    const glint = Math.max(0,value-175);
    silver[i*3] = value-6 + 6*bounce;
    silver[i*3+1] = value;
    silver[i*3+2] = value+9-11*bounce;
    blue[i*3] = 9 + value*.135 + .57*glint;
    blue[i*3+1] = 22 + value*.278 + .49*glint;
    blue[i*3+2] = 108 + value*.61;
  }
  return {silver,blue};
}
const finishes = studio();

// Orthographic projection, with +Y up in glTF. The depth buffer also gives
// an exact hit test on the visible surfaces without a separate picking pass.
function project(mesh, camera, width, height, scale, active) {
  const {position, normal, vertices, kind, ao, metal} = mesh;
  const {yaw, tilt, target, dx, dy, lift} = camera;
  const c = Math.cos(yaw), s = Math.sin(yaw), t = Math.cos(tilt), h = Math.sin(tilt);
  const offset = (metal || kind === 'base' || kind === 'replacement' ? lift : 0) - target[1];
  mesh.finish = metal ? (kind === active ? finishes.blue : finishes.silver) : null;
  for (let i = 0, j = 0; i < position.length; i += 3, j += 6) {
    const x = position[i] - target[0], y = position[i+1] + offset, z = position[i+2] - target[2];
    const back = x*s + z*c;
    vertices[j] = width/2 + (x*c - z*s + dx)*scale;
    vertices[j+1] = height/2 + (back*t - y*h + dy)*scale;
    vertices[j+2] = back*h + y*t;

    const u = normal[i]*c - normal[i+2]*s;
    const w = normal[i]*s + normal[i+2]*c;
    const v = w*t - normal[i+1]*h, n = w*h + normal[i+1]*t;
    if (metal) {
      vertices[j+3] = 128 + 127*u;
      vertices[j+4] = 128 + 127*v;
      continue;
    }
    const light = Math.max(0, -.47*u - .57*v + .674*n);
    const fill = Math.max(0, .8*u + .24*v + .55*n);
    const visibility = ao ? Math.sqrt(ao[i/3*4]/65535) : 1;
    if (kind === 'tooth' || kind === 'replacement') {
      // More warmth at the neck, cooler translucent edges and two soft
      // enamel reflections. Preserve the sulci even in full overhead light.
      const edge = Math.min(1, Math.max(0,(position[i+1]-2.01)*.94));
      const glaze = 46*Math.max(0, -.29*u - .35*v + .89*n)**44 +
        26*Math.max(0, .62*u - .09*v + .778*n)**36 + 19*(1-Math.abs(n))**3;
      const shade = (.64 + .295*light + .113*fill + .036*edge)*(.13+.87*visibility);
      vertices[j+3] = 249*shade + glaze;
      vertices[j+4] = (224+22*edge)*shade + glaze;
      vertices[j+5] = (191+52*edge)*shade + 1.08*glaze;
    } else if (kind === 'base') {
      const shade = .63+.34*light+.1*fill;
      const gleam = 28*Math.max(0,-.31*u-.36*v+.878*n)**25;
      vertices[j+3] = 218*shade+gleam;
      vertices[j+4] = 142*shade+gleam;
      vertices[j+5] = 129*shade+gleam;
    } else {
      const shade = (.60 + .355*light + .113*fill)*(.25+.75*visibility);
      vertices[j+3] = 165*shade;
      vertices[j+4] = 177*shade;
      vertices[j+5] = 188*shade;
    }
  }
}

// Barycentric rasterization. Test the front face and screen bounds before
// scanning pixels. Never allocate temporary arrays in the triangle loop.
function drawTriangles({index, vertices:v, finish}, id, frame) {
  const {width, height, depth, ids, image} = frame;
  const rgba = image.data;
  for (let i = 0; i < index.length; i += 3) {
    const a = index[i]*6, b = index[i+1]*6, c = index[i+2]*6;
    const ax = v[a], ay = v[a+1], bx = v[b], by = v[b+1], cx = v[c], cy = v[c+1];
    const ux = bx-ax, uy = by-ay, vx = cx-ax, vy = cy-ay;
    const det = ux*vy - uy*vx;
    if (det >= -1e-7) continue;
    const x0 = Math.max(0, Math.ceil(Math.min(ax,bx,cx)));
    const x1 = Math.min(width-1, Math.floor(Math.max(ax,bx,cx)));
    const y0 = Math.max(0, Math.ceil(Math.min(ay,by,cy)));
    const y1 = Math.min(height-1, Math.floor(Math.max(ay,by,cy)));
    if (x1 < x0 || y1 < y0) continue;
    const stepB = vy/det, stepC = -uy/det;
    for (let y = y0; y <= y1; y++) {
      let wb = ((x0-ax)*vy - (y-ay)*vx)/det;
      let wc = (ux*(y-ay) - uy*(x0-ax))/det;
      let p = y*width+x0;
      for (let x = x0; x <= x1; x++, wb += stepB, wc += stepC, p++) {
        const wa = 1-wb-wc;
        if (wa < -1e-6 || wb < -1e-6 || wc < -1e-6) continue;
        const z = wa*v[a+2] + wb*v[b+2] + wc*v[c+2];
        if (z <= depth[p]) continue;
        depth[p] = z;
        ids[p] = id;
        const r = wa*v[a+3]+wb*v[b+3]+wc*v[c+3];
        const g = wa*v[a+4]+wb*v[b+4]+wc*v[c+4];
        if (finish) {
          const off = ((r|0) + ((g|0)<<8))*3;
          rgba[p*4] = finish[off];
          rgba[p*4+1] = finish[off+1];
          rgba[p*4+2] = finish[off+2];
        } else {
          rgba[p*4] = r;
          rgba[p*4+1] = g;
          rgba[p*4+2] = wa*v[a+5]+wb*v[b+5]+wc*v[c+5];
        }
        rgba[p*4+3] = 255;
      }
    }
  }
}

// Darken narrow contact edges, most noticeably where the rests meet enamel.
function contacts({width, height, depth, image}, scale) {
  const rgba = image.data;
  const r = Math.max(2, Math.round(width/135));
  const offsets = [-r, r, -r*width, r*width, -r*(width+1), r*(width+1), r*(width-1), -r*(width-1)];
  const cutoff = r/scale*1.6;
  for (let y = r; y < height-r; y++) {
    for (let p = y*width+r; p < (y+1)*width-r; p++) {
      const z = depth[p];
      if (z === -Infinity) continue;
      let factor = 1;
      for (let k = 0; k < offsets.length; k++) {
        const dz = depth[p+offsets[k]]-z;
        if (dz > cutoff && dz < 1.2) {
          factor -= .056 * Math.min(1, (dz-cutoff)*9, (1.2-dz)*3);
        }
      }
      if (factor < 1) {
        rgba[4*p] *= factor;
        rgba[4*p+1] *= factor;
        rgba[4*p+2] *= factor;
      }
    }
  }
}

// Use the visible pixels, including the translated artificial first molars.
// Suppress hidden teeth and labels that would overlap when seen edge-on.
function numbers(ctx, frame, meshes, ratio) {
  const {width,ids} = frame;
  const stats = meshes.map(m => m.fdi || m.kind==='C' ?
    {x:0,y:0,n:0,number:m.fdi,id:m.fdi || (m.left?'3':'4')+m.support} : null);
  for (let i=0; i<ids.length; i+=3) {
    const v = stats[ids[i]-1];
    if (!v) continue;
    v.x += i%width;
    v.y += Math.floor(i/width);
    v.n++;
  }
  const placed = [];
  const radius = Math.min(9.4*ratio,width*.026);
  const coversRest = (x,y) => {
    const r=radius+Math.max(1,ratio), r2=r*r;
    for(let yy=Math.max(0,Math.floor(y-r));yy<Math.min(frame.height,y+r);yy+=2){
      for(let xx=Math.max(0,Math.floor(x-r));xx<Math.min(width,x+r);xx+=2){
        if((xx-x)**2+(yy-y)**2<=r2 && meshes[ids[yy*width+xx]-1]?.kind==='C')return true;
      }
    }
    return false;
  };
  ctx.save();
  ctx.font = 'bold '+(1.20*radius)+'px system-ui';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  for (const v of stats) {
    if (!v?.number || v.n < radius*radius*.5) continue;
    const cx=v.x/v.n, cy=v.y/v.n;
    const rest = stats.find(q=>q && !q.number && q.n && q.id===v.id);
    const candidates=[[cx,cy]];
    if (rest) {
      const dx=cx-rest.x/rest.n, dy=cy-rest.y/rest.n, distance=Math.hypot(dx,dy);
      if(distance>.12*radius)for(const stretch of [.55,.95,1.30,1.65]){
        candidates.push([cx+dx*stretch*radius/distance,cy+dy*stretch*radius/distance]);
      }
      // The outline normally has room on the cheek side. Try it before
      // dropping a support label; use the existing projected rest so this
      // also behaves when rotated away from the default frontal view.
      const cheek=distance>.12*radius && Math.abs(dx/distance)>.25 ? Math.sign(dx) : (v.number.startsWith('3')?-1:1);
      for(const n of [.9,1.3,1.7,2.1])for(const dy of [0,-.55,.55,-1,1]){
        candidates.push([cx+cheek*n*radius,cy+dy*radius]);
      }
    }
    const point=candidates.find(([x,y])=>x>=radius&&x<=width-radius&&y>=radius&&y<=frame.height-radius&&
        !coversRest(x,y)&&!placed.some(p=>Math.hypot(p.x-x,p.y-y)<2.08*radius));
    if (!point) continue;
    const [x,y]=point;
    placed.push({x,y});
    ctx.beginPath();
    ctx.arc(x,y,radius,0,2*Math.PI);
    ctx.fillStyle = (v.number==='36'||v.number==='46') ? '#9b3c28' : '#233c47eb';
    ctx.fill();
    ctx.fillStyle = 'white';
    ctx.fillText(v.number,x,y);
  }
  ctx.restore();
}

export function renderer(canvas, context, meshes) {
  let frame;
  return {
    paint(camera, active) {
      const rect = canvas.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      const width = Math.min(1000, Math.round(rect.width*2));
      const height = Math.round(width*rect.height/rect.width);
      if (width !== frame?.width || height !== frame?.height) {
        canvas.width = width;
        canvas.height = height;
        frame = {width, height, depth:new Float32Array(width*height),
          ids:new Uint8Array(width*height), image:context.createImageData(width, height)};
      }
      frame.depth.fill(-Infinity);
      frame.ids.fill(0);
      frame.image.data.fill(0);
      const scale = camera.zoom * Math.min(width/14.75, height/12.9);
      frame.scale = scale;
      for (let i = 0; i < meshes.length; i++) {
        const mesh = meshes[i];
        if (camera.mode !== 'full' && ['base','replacement'].includes(mesh.kind)) continue;
        if (camera.mode === 'teeth' && mesh.metal) continue;
        project(mesh, camera, width, height, scale, active);
        drawTriangles(mesh, i+1, frame);
      }
      contacts(frame, scale);
      context.putImageData(frame.image, 0, 0);
      if (camera.numbered) numbers(context, frame, meshes, width/rect.width);
    },
    hit(x, y, tolerance) {
      const rect = canvas.getBoundingClientRect();
      const px = Math.floor((x-rect.left)*frame.width/rect.width);
      const py = Math.floor((y-rect.top)*frame.height/rect.height);
      if (px < 0 || px >= frame.width || py < 0 || py >= frame.height) return;
      // Near a small rest, allow a finger to miss the outline by a few
      // CSS pixels. Only consider metal that is visible at this angle.
      const r = Math.ceil(tolerance * frame.width / rect.width);
      let closest, best = r*r + 1;
      for (let j = Math.max(0,py-r); j <= Math.min(frame.height-1,py+r); j++) {
        for (let i = Math.max(0,px-r); i <= Math.min(frame.width-1,px+r); i++) {
          const distance = (j-py)**2 + (i-px)**2;
          if (distance >= best) continue;
          const mesh = meshes[frame.ids[j*frame.width+i]-1];
          if (mesh && ['A','B','C'].includes(mesh.kind)) {
            closest = mesh;
            best = distance;
          }
        }
      }
      return closest;
    },
  };
}
