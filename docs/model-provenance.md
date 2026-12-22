# The lower-arch illustration

The GLB is an educational representation made during ForgeHacks, not a patient scan. It shows a mandibular arch with bounded gaps at 36 and 46 and a conceptual removable partial denture framework. The natural teeth remain stationary when the removable assembly is lifted.

The first Atlas version was added in [545d127](https://github.com/MOYISEY/model-notes/commit/545d127221400e2dc8dbcbc55e6f1ba7c32fe223). In [eb4e19b](https://github.com/MOYISEY/model-notes/commit/eb4e19baf6da99197c44bd409fa8c1f2e4a84531), the four occlusal rests and seats were reshaped, the major connector moved onto the lingual slope, and the smaller connectors and bases were refined. The latest refinement adjusts only the six anterior natural crowns to distinguish central incisors, laterals and canines more clearly. It does not change the abutment tooth meshes, metal, cast, seats or attachment geometry.

The viewer expects a translation-only node hierarchy and indexed triangles with vertex attributes. Its three highlight groups correspond to the exercise's A/B/C labels, not a single welded CAD solid. There are 48 named nodes and 32 meshes; the current asset has 66,196 indexed triangles and is fetched only on demand. All coordinates are arbitrary illustrative scene units.

During iteration we sampled the relationships between the rests and the underlying synthetic crown surfaces, and compared rendered views and picking at desktop and mobile browser sizes. These checks detect gross representation errors. They do not establish real tissue clearance, clasp retention, bite, strength, clinical fit or insertion path.

Background reading:
[Ankara University, mandibular Kennedy class III](https://ekitap.ankara.edu.tr/dentures/chapter/kennedy-cl-iii-2/) ·
[occlusal rests and their seats](https://ekitap.ankara.edu.tr/dentures/chapter/destek-dis-hazirliklari/) ·
[major connector](https://ekitap.ankara.edu.tr/dentures/chapter/major-baglayicilar/) ·
[minor connectors](https://ekitap.ankara.edu.tr/dentures/chapter/minor-baglayicilar/).
