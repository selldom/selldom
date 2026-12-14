import sys
import xml.etree.ElementTree as ET

SRC = sys.argv[1]
NS = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'

tree = ET.parse(SRC)
root = tree.getroot()
res = root.find(f'{{{NS}}}resources')

objs = {o.get('id'): o for o in res.findall(f'{{{NS}}}object')}
print('object ids:', sorted(objs.keys(), key=int))

o5 = objs['5']
mesh = o5.find(f'{{{NS}}}mesh')
verts = [tuple(float(v.get(a)) for a in ('x','y','z')) for v in mesh.find(f'{{{NS}}}vertices')]
tris = [tuple(int(t.get(a)) for a in ('v1','v2','v3')) for t in mesh.find(f'{{{NS}}}triangles')]
print('obj5 verts', len(verts), 'tris', len(tris))
zs = [v[2] for v in verts]
xs = [v[0] for v in verts]; ys = [v[1] for v in verts]
print('obj5 z range', min(zs), max(zs))
print('obj5 x', min(xs), max(xs), 'y', min(ys), max(ys))

# edge balance: closed manifold => every undirected edge in exactly 2 tris
edge = {}
for (a,b,c) in tris:
    for u,v in ((a,b),(b,c),(c,a)):
        key = (min(u,v),max(u,v))
        edge[key] = edge.get(key,0)+1
open_edges = sum(1 for k,n in edge.items() if n == 1)
multi = {k:n for k,n in edge.items() if n > 2}
print('distinct undirected edges', len(edge))
print('open edges (in 1 tri)', open_edges, '| non-manifold (>2)', len(multi))
# signed volume
vol = 0.0
for (a,b,c) in tris:
    A,B,C = verts[a],verts[b],verts[c]
    vol += (A[0]*(B[1]*C[2]-B[2]*C[1]) - A[1]*(B[0]*C[2]-B[2]*C[0])
           + A[2]*(B[0]*C[1]-B[1]*C[0]))/6.0
print('signed volume (mm^3)', round(vol,2))
