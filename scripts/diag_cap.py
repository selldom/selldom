import sys
import xml.etree.ElementTree as ET

SRC = sys.argv[1]   # object_6.model (original, objects 1..4)

NS  = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'

tree = ET.parse(SRC)
root = tree.getroot()
res = root.find(f'{{{NS}}}resources')

def svolume(vs, ts):
    v = 0.0
    for (a, b, c) in ts:
        A, B, C = vs[a], vs[b], vs[c]
        v += (A[0] * (B[1] * C[2] - B[2] * C[1])
            + B[0] * (C[1] * A[2] - C[2] * A[1])
            + C[0] * (A[1] * B[2] - A[2] * B[1])) / 6.0
    return v

for o in res.findall(f'{{{NS}}}object'):
    oid = o.get('id')
    m = o.find(f'{{{NS}}}mesh')
    vs = [(float(x.get('x')), float(x.get('y')), float(x.get('z')))
          for x in m.find(f'{{{NS}}}vertices').findall(f'{{{NS}}}vertex')]
    ts = [(int(t.get('v1')), int(t.get('v2')), int(t.get('v3')))
          for t in m.find(f'{{{NS}}}triangles').findall(f'{{{NS}}}triangle')]
    xs = [p[0] for p in vs]; ys = [p[1] for p in vs]; zs = [p[2] for p in vs]
    vol = svolume(vs, ts)
    print(f'obj {oid}: verts {len(vs)} tris {len(ts)}')
    print(f'   x [{min(xs):.3f} {max(xs):.3f}]  y [{min(ys):.3f} {max(ys):.3f}]  z [{min(zs):.3f} {max(zs):.3f}]')
    print(f'   signed volume {vol:.1f} mm^3 (abs {abs(vol):.1f})')
