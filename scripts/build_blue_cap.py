import sys, zipfile
import xml.etree.ElementTree as ET

ORIG_3MF = sys.argv[1]
TARGET    = sys.argv[2]
CAP_T     = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4

NS  = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
NSP = 'http://schemas.microsoft.com/3dmanufacturing/production/2015/06'
BNS = 'http://schemas.bambulab.com/package/2021'

ZB = -1.5                 # model bottom face = face that points UP after the build flip
ZC = ZB - CAP_T           # outer (exposed) face of the cap
TOL = 1e-3

with zipfile.ZipFile(ORIG_3MF) as z:
    model_bytes = z.read('3D/Objects/object_6.model')
    model_xml   = z.read('3D/3dmodel.model')

# per-part xy offsets from the component transforms (col-major 3x4: last 3 = translation)
mroot = ET.fromstring(model_xml)
offsets = {}
for c in mroot.findall(f'{{{NS}}}resources/{{{NS}}}object/{{{NS}}}components/{{{NS}}}component'):
    nums = list(map(float, c.get('transform').split()))
    offsets[c.get('objectid')] = (nums[9], nums[10])
print('offsets:', {k: v for k, v in offsets.items()})

tree = ET.ElementTree(ET.fromstring(model_bytes))
res = tree.getroot().find(f'{{{NS}}}resources')
parts = {}
for o in res.findall(f'{{{NS}}}object'):
    oid = o.get('id')
    if oid not in ('1', '2', '3', '4'):
        continue
    m = o.find(f'{{{NS}}}mesh')
    vs = [(float(v.get('x')), float(v.get('y')), float(v.get('z')))
          for v in m.find(f'{{{NS}}}vertices')]
    ts = [(int(t.get('v1')), int(t.get('v2')), int(t.get('v3')))
          for t in m.find(f'{{{NS}}}triangles')]
    parts[oid] = (vs, ts)

nv = []    # (x, y, z)
nt = []    # (i, j, k)
for oid in ('1', '2', '3', '4'):
    vs, ts = parts[oid]
    dx, dy = offsets[oid]
    btr = [t for t in ts if all(abs(vs[i][2] - ZB) < TOL for i in t)]
    vids = sorted(set(i for t in btr for i in t))

    base = len(nv)
    idx = {}       # source face-vertex idx -> position in vids
    for k, i in enumerate(vids):
        idx[i] = k
    def top(i):   # @ ZB
        return base + 2 * idx[i]
    def bot(i):   # @ ZC
        return base + 2 * idx[i] + 1
    for i in vids:
        x, y = vs[i][0] + dx, vs[i][1] + dy
        nv.append((x, y, ZB))
        nv.append((x, y, ZC))

    # caps: keep source winding for the @ZC face, reverse for the @ZB face
    for t in btr:
        nt.append((bot(t[0]), bot(t[1]), bot(t[2])))
    for t in btr:
        nt.append((top(t[0]), top(t[2]), top(t[1])))

    # boundary edges of this piece's bottom face
    cnt = {}
    for t in btr:
        for u, v in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            key = (u, v) if u < v else (v, u)
            cnt[key] = cnt.get(key, 0) + 1
    bnd = [k for k, n in cnt.items() if n == 1]

    # walls on boundary edges: two quads per edge, fixed triangulation
    for u, v in bnd:
        i1, i2, i3, i4 = top(u), top(v), bot(u), bot(v)
        nt.append((i1, i2, i3))
        nt.append((i2, i4, i3))
    print(f'obj {oid}: bottom tris {len(btr)} | boundary edges {len(bnd)}')

print('slab verts', len(nv), '| slab tris', len(nt))

# enforce a consistent orientation: if the closed slab has negative signed volume,
# reverse every triangle so the solid is well-formed
def _signed_vol(verts, tris):
    vol = 0.0
    for (a, b, c) in tris:
        A, B, C = verts[a], verts[b], verts[c]
        vol += (A[0] * (B[1] * C[2] - B[2] * C[1])
                - A[1] * (B[0] * C[2] - B[2] * C[0])
                + A[2] * (B[0] * C[1] - B[1] * C[0])) / 6.0
    return vol
if _signed_vol(nv, nt) < 0:
    nt = [(c, b, a) for (a, b, c) in nt]
    print('flipped all triangles for positive volume')
print('signed volume', round(_signed_vol(nv, nt), 2), 'mm^3')

new_obj = ET.Element(f'{{{NS}}}object', {
    'id': '5',
    'p:UUID': '00060004-81cb-4c03-9d28-80fed5dfa1dc',
    'type': 'model',
})
nm = ET.SubElement(new_obj, f'{{{NS}}}mesh')
nv_el = ET.SubElement(nm, f'{{{NS}}}vertices')
for (x, y, z) in nv:
    ET.SubElement(nv_el, f'{{{NS}}}vertex',
                  {'x': f'{x:.9f}', 'y': f'{y:.9f}', 'z': f'{z:.9f}'})
nt_el = ET.SubElement(nm, f'{{{NS}}}triangles')
for (a, b, c) in nt:
    ET.SubElement(nt_el, f'{{{NS}}}triangle',
                  {'v1': str(a), 'v2': str(b), 'v3': str(c)})
res.append(new_obj)

ET.register_namespace('', NS)
ET.register_namespace('p', NSP)
ET.register_namespace('BambuStudio', BNS)
tree.write(TARGET, encoding='UTF-8', xml_declaration=True)
print('wrote', TARGET)
