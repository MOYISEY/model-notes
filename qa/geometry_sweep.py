"""Assess mesh surface intersections during the illustrative vertical slide.
Blender BVH overlap: triangle surface pairs, not clinical fit measurement.
Usage: blender -b -t 2 -P qa/geometry_sweep.py -- model-notes-framework.glb /tmp/sweep.json
"""
import sys,struct,json,array,math
from mathutils.bvhtree import BVHTree
from pathlib import Path
def parse(path):
 d=Path(path).read_bytes(); size=struct.unpack_from('<I',d,12)[0];g=json.loads(d[20:20+size]);blob=d[size+28:]
 def acc(i):
  a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; width={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]; count=width*a['count'];offset=v.get('byteOffset',0)+a.get('byteOffset',0)
  typ={5126:'f',5123:'H'}[a['componentType']];s={'f':4,'H':2}[typ]; arr=array.array(typ,blob[offset:offset+s*count]);return arr
 ret={}
 for n in g['nodes']:
  if 'mesh' not in n:continue
  p=g['meshes'][n['mesh']]['primitives'][0];raw=acc(p['attributes']['POSITION']);t=n.get('translation',[0,0,0]);v=[tuple(raw[i+j]+t[j] for j in range(3)) for i in range(0,len(raw),3)];rawf=acc(p['indices']);f=[tuple(rawf[i:i+3]) for i in range(0,len(rawf),3)]
  ret[n['name']]=(v,f)
 return ret
def bounds(v):
 return [min(p[i] for p in v) for i in range(3)],[max(p[i] for p in v) for i in range(3)]
def overlap(a,b):
 return all(a[0][i]<=b[1][i]+1e-6 and b[0][i]<=a[1][i]+1e-6 for i in range(3))
def main(path,out):
 g=parse(path); teeth={n:(BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=1e-7),bounds(v)) for n,(v,f) in g.items() if n.startswith('tooth_')}
 mov={n:(v,f,bounds(v)) for n,(v,f) in g.items() if n not in teeth and n!='cast_base'}
 result={}
 for half in range(201):
  percent=half/2
  h=percent*.04; total=[]
  for name,(v,f,b) in mov.items():
   bv=([b[0][0],b[0][1]+h,b[0][2]],[b[1][0],b[1][1]+h,b[1][2]])
   possible=[(t,tree) for t,(tree,box) in teeth.items() if overlap(bv,box)]
   if not possible:continue
   vv=[(p[0],p[1]+h,p[2]) for p in v];tree=BVHTree.FromPolygons(vv,f,all_triangles=True,epsilon=1e-7)
   for t,other in possible:
    count=len(tree.overlap(other))
    if count:total.append([name,t,count])
  result[str(percent)]=total
  if total: print(percent,'%',total,flush=True)
 print('intersection samples',sum(bool(v) for v in result.values()),'of',len(result),flush=True)
 Path(out).write_text(json.dumps(result,indent=2))
if __name__=='__main__':main(*sys.argv[sys.argv.index('--')+1:])
