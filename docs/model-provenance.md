# The lower-arch illustration

The GLB is an educational representation made during ForgeHacks, not a patient scan. It shows a mandibular arch with bounded gaps at 36 and 46 and a conceptual removable partial denture framework. The natural teeth remain stationary when the removable assembly is lifted.

The first Atlas version was added in [545d127](https://github.com/MOYISEY/model-notes/commit/545d127221400e2dc8dbcbc55e6f1ba7c32fe223). In [eb4e19b](https://github.com/MOYISEY/model-notes/commit/eb4e19baf6da99197c44bd409fa8c1f2e4a84531), the four occlusal rests and seats were reshaped, the major connector moved onto the lingual slope, and the smaller connectors and bases were refined. The December 22 pass adjusted six anterior crowns. A separate December 23 review reproduced moving-metal intersections with natural teeth. The four minor connectors were reshaped to travel outside the sampled crown envelope; the rest shoulders were beveled without moving their underside vertices, the posterior connector transitions were softened, and the two retention lattices were rebuilt with distinct rounded attachment tabs. Teeth and cast are unchanged from December 22.

The viewer expects a translation-only node hierarchy and indexed triangles with vertex attributes. Its three highlight groups correspond to the exercise's A/B/C labels, not a single welded CAD solid. There are 48 named nodes and 32 meshes; the current asset has 68,368 indexed triangles and is fetched only on demand. All coordinates are arbitrary illustrative scene units.

In Blender 4.3.2 we sampled the exact same vertical translation shown by the viewer at 201 slider positions (0%, 0.5%, …, 100%). Triangle-surface overlap between moving elements and stationary natural teeth occurred at 67/201 positions in the earlier model and 0/201 in the revised GLB. At 18%, the earlier four B-tooth pairs had 132, 132, 130 and 128 intersecting triangle pairs; the revised sample has none. All eleven revised metal meshes passed the closed-edge/degenerate-triangle checks; all 798 underside vertices of the four rests are unchanged. This is a discrete mesh-intersection test, not a guarantee of collision-free motion between samples or real-world insertion. Repeat with `blender -b -t 2 -P qa/geometry_sweep.py -- model-notes-framework.glb /tmp/sweep.json`; the two outputs are [before](geometry/sweep-before.json) and [after](geometry/sweep-after.json).

During iteration we sampled the relationships between the rests and the underlying synthetic crown surfaces, and compared rendered views and picking at desktop and mobile browser sizes. These checks detect gross representation errors. They do not establish real tissue clearance, clasp retention, bite, strength, clinical fit or insertion path.

Background reading:
[Ankara University, mandibular Kennedy class III](https://ekitap.ankara.edu.tr/dentures/chapter/kennedy-cl-iii-2/) ·
[occlusal rests and their seats](https://ekitap.ankara.edu.tr/dentures/chapter/destek-dis-hazirliklari/) ·
[major connector](https://ekitap.ankara.edu.tr/dentures/chapter/major-baglayicilar/) ·
[minor connectors](https://ekitap.ankara.edu.tr/dentures/chapter/minor-baglayicilar/).
