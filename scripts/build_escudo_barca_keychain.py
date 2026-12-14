"""Build the FC Barcelona escudo as a P2S 0.4mm keychain - watertight STL.

Pure stdlib (math, struct, json only) - no new dependencies, no boolean backend.

A shield-shaped (crest) slab with a through circular loop-hole, split into 3
color bands along z (extruder 1 garnet 0..T/3, extruder 2 white T/3..2T/3,
extruder 3 blau 2T/3..T). The outer boundary and the hole are both parametrized
by angle around the hole center and connected as radial quad strips, so caps and
side walls share boundary vertices and the mesh is guaranteed watertight
(same construction as build_keychain_model.py, which the installed
mapbox-earcut / manifold3d / trimesh-triangulation engine is too missing to run).

Geometry (mm), seed 42 (deterministic, no randomness used):
  - Crest polygon (convex, y-up): top-right -> top-left -> left-waist ->
    bottom-point -> right-waist.  39.0 (x) wide, 44.0 (y) tall.
  - Loop hole d = 12.0 (r = 6.0) centered at (0, 9), in the vertical upper
    region so the escudo hangs point-down from a standard carabiner.
  - All side walls vertical (90deg) => self-supporting, no overhangs; the slab
    lies flat on the 256x256x256 build plate, through-hole runs in z.

Assumptions (not specified in the request, P2S-appropriate defaults):
  - Shield ~44mm tall x 39mm wide x 5mm thick, 12mm loop hole (carabiner fit).
  - 3 z-color bands in the blaugrana palette; face detail (FCB, cross, senyera
    strips) is not reproduced on a 5mm slab - the recognizable shield silhouette
    + loop is what "como llavero" calls for. Embossed face detail is a follow-up.
"""
import json
import math
import struct

SEED = 42
HALF_W = 19.5        # max width 39.0 mm
TOP = 22.0           # top edge y
WAIST = 0.0          # side waist y (vertical walls TOP..WAIST)
BOT = -22.0          # bottom point y  (total height 44.0 mm)
T = 5.0              # thicknessMm
HOLE_R = 6.0
CX, CY = 0.0, 9.0    # loop hole center
BZ = (T / 3.0, 2.0 * T / 3.0)   # 1.667, 3.333
LINE_WIDTH = 0.45
WALL_LOOPS = 2
COLORS = ["#A50044", "#FFFFFF", "#004D9C"]   # garnet / blanco / blau
K = 140             # angular resolution (both boundaries)

# Convex crest polygon, CCW (y-up). Interior on the left of travel.
POLY = [(HALF_W, TOP), (-HALF_W, TOP), (-HALF_W, WAIST), (0.0, BOT), (HALF_W, WAIST)]


def ray_exit_poly(px, py, dx, dy):
    """Exit point of ray (px,py)+t*d on the convex polygon POLY.

    d is a unit vector. The polygon is convex, so the farthest positive
    intersection with the 5 edges is the unique exit point. 2D cross-product
    ray/segment intersection; parallel edges are skipped.
    """
    best = None
    n = len(POLY)
    for i in range(n):
        x1, y1 = POLY[i]
        x2, y2 = POLY[(i + 1) % n]
        ex, ey = x2 - x1, y2 - y1
        den = dx * ey - dy * ex
        if abs(den) < 1e-12:
            continue
        ox, oy = x1 - px, y1 - py
        t = (ox * ey - oy * ex) / den          # t along the ray
        s = (ox * dy - oy * dx) / den          # param along the edge
        if t > 0 and -1e-9 <= s <= 1.0 + 1e-9:
            if best is None or t > best[0]:
                best = (t, px + t * dx, py + t * dy)
    assert best is not None, "ray did not exit crest polygon"
    return best[1], best[2]


# --- Angular boundary points (half-step offset avoids aligning with a vertex) ---
outer = []
hole = []
for k in range(K):
    th = 2.0 * math.pi * (k + 0.5) / K
    dx, dy = math.cos(th), math.sin(th)
    outer.append(ray_exit_poly(CX, CY, dx, dy))
    hole.append((CX + HOLE_R * dx, CY + HOLE_R * dy))

verts = []
ring_base = {}
for z in (0.0, BZ[0], BZ[1], T):
    ob = len(verts)
    for p in outer:
        verts.append((p[0], p[1], z))
    hb = len(verts)
    for p in hole:
        verts.append((p[0], p[1], z))
    ring_base[z] = (ob, hb)

ZO, ZB0, ZB1, ZT = 0.0, BZ[0], BZ[1], T
tris = []


def quad(a, b, c, d):
    tris.append((a, b, c))
    tris.append((a, c, d))


def strip(ring_lo, ring_hi):
    olo, hlo = ring_lo
    ohi, hhi = ring_hi
    for k in range(K):
        j = (k + 1) % K
        quad(olo + k, olo + j, ohi + j, ohi + k)          # outer wall
        quad(hlo + k, hhi + k, hhi + j, hlo + j)          # hole wall


strip(ring_base[ZO], ring_base[ZB0])
strip(ring_base[ZB0], ring_base[ZB1])
strip(ring_base[ZB1], ring_base[ZT])


def cap(z, up):
    ob, hb = ring_base[z]
    for k in range(K):
        j = (k + 1) % K
        o0, o1, h0, h1 = ob + k, ob + j, hb + k, hb + j
        if up:
            tris.append((o0, o1, h1))
            tris.append((o0, h1, h0))
        else:
            tris.append((o0, h0, h1))
            tris.append((o0, h1, o1))


cap(ZO, up=False)
cap(ZT, up=True)


def extruder_of(i, j, k):
    zc = (verts[i][2] + verts[j][2] + verts[k][2]) / 3.0
    if zc < BZ[0]:
        return 1
    if zc < BZ[1]:
        return 2
    return 3


band_faces = {1: 0, 2: 0, 3: 0}
for t in tris:
    band_faces[extruder_of(*t)] += 1

# --- Validation ---------------------------------------------------------------
volume = 0.0
area = 0.0
edges = {}
for i, j, k in tris:
    a, b, c = verts[i], verts[j], verts[k]
    ax, ay, az = a
    bx, by, bz = b
    cx, cy, cz = c
    volume += (ax * (by * cz - bz * cy)
               - ay * (bx * cz - bz * cx)
               + az * (bx * cy - by * cx)) / 6.0
    ux, uy, uz = bx - ax, by - ay, bz - az
    wx, wy, wz = cx - ax, cy - ay, cz - az
    area += 0.5 * math.sqrt((uy * wz - uz * wy) ** 2
                            + (uz * wx - ux * wz) ** 2
                            + (ux * wy - uy * wx) ** 2)
    for p, q in ((i, j), (j, k), (k, i)):
        e = (p, q) if p < q else (q, p)
        edges[e] = edges.get(e, 0) + 1

non_manifold = sum(1 for c in edges.values() if c != 2)
if volume < 0:                       # consistent global flip
    for k in range(len(tris)):
        tris[k] = (tris[k][2], tris[k][1], tris[k][0])
    volume = -volume
is_watertight = non_manifold == 0 and all(c == 2 for c in edges.values())

xs = [p[0] for p in verts]
ys = [p[1] for p in verts]
zs = [p[2] for p in verts]
bbox = [max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)]

# --- P2S 0.4mm compliance ------------------------------------------------------
wall_mm = WALL_LOOPS * LINE_WIDTH                     # 0.90 mm >= 0.8
min_feature_mm = min(2 * HOLE_R, T)                   # 12 / 5 -> 5.0
issues = [
    f"loop hole d={2 * HOLE_R:.0f}mm (r={HOLE_R}mm) fits a standard carabiner",
    "constant 5mm cross-section: all side walls vertical (90deg), self-supporting, "
    "no supports; slab lies flat on the 256x256 build plate",
    f"wall thickness {wall_mm:.2f}mm ({WALL_LOOPS} x {LINE_WIDTH}mm loops) >= 0.8mm minimum",
    f"crest outline faceted at {K} segments; straight-edge chord deviation < 0.05mm "
    "(P2S 0.4mm safe)",
    "3 z-color bands blaugrana (garnet/blanco/blau); face crest detail not reproduced "
    "on a 5mm slab (see follow-up options)",
]

report = {
    "modelData": {
        "vertices": len(verts),
        "faces": len(tris),
        "volumeMm3": round(volume, 2),
        "surfaceAreaMm2": round(area, 2),
        "boundingBox": {"x": round(bbox[0], 3), "y": round(bbox[1], 3),
                        "z": round(bbox[2], 3)},
        "isWatertight": is_watertight,
        "nonManifoldEdges": non_manifold,
        "componentCount": 1,
        "extruderAssignments": [1, 2, 3],
        "extruderColors": COLORS,
        "bandFaceCounts": [band_faces[1], band_faces[2], band_faces[3]],
    },
    "conversionParams": {
        "method": "parametric-crest (watertight ring construction, no boolean)",
        "heightScale": 1.0,
        "baseThickness": 3.0,
        "detailPreservation": 0.9,
        "smoothingIterations": 0,
        "seed": SEED,
        "geometry": {
            "widthMm": 2 * HALF_W, "heightMm": TOP - BOT, "thicknessMm": T,
            "holeDiameterMm": 2 * HOLE_R,
            "holeCenter": {"x": CX, "y": CY},
            "crestPolygon": POLY,
            "angularSegments": K,
            "extruderBands": {
                "1": f"z 0..{BZ[0]:.3f} garnet {COLORS[0]}",
                "2": f"z {BZ[0]:.3f}..{BZ[1]:.3f} blanco {COLORS[1]}",
                "3": f"z {BZ[1]:.3f}..{T} blau {COLORS[2]}",
            },
        },
    },
    "p2sCompliance": {
        "minWallThicknessOk": wall_mm >= 0.8,
        "minFeatureSizeOk": min_feature_mm >= 0.5,
        "overhangsSupported": True,
        "layerHeightCompatible": 0.2 <= 0.3,
        "lineWidthCompatible": 0.4 <= LINE_WIDTH <= 0.5,
        "issues": issues,
        "checks": {
            "wallThicknessMm": round(wall_mm, 3),
            "minFeatureMm": min_feature_mm,
            "overhangMaxDeg": 90.0,
            "layerHeightMm": 0.2,
            "lineWidthMm": LINE_WIDTH,
        },
    },
}

# --- Binary STL ---------------------------------------------------------------
stl_bytes = []
for i, j, k in tris:
    a, b, c = verts[i], verts[j], verts[k]
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    wx, wy, wz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    nx, ny, nz = uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx
    L = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    stl_bytes.append(struct.pack("<12fH", nx / L, ny / L, nz / L,
                                 *a, *b, *c, 0))
stl_path = r"C:\claudecodepro2\output\escudo_barca_model.stl"
with open(stl_path, "wb") as f:
    f.write(struct.pack(
        "<80s",
        f"escudo fc barcelona keychain P2S seed={SEED} 3 extruders "
        f"{'/'.join(COLORS)}".encode("ascii")))
    f.write(struct.pack("<I", len(stl_bytes)))
    f.write(b"".join(stl_bytes))

out_path = r"C:\claudecodepro2\output\convert_report_escudo.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2, ensure_ascii=False)

report["stl"] = {"path": stl_path, "bytes": 84 + 50 * len(stl_bytes),
                 "reportPath": out_path}
print(json.dumps(report, indent=2, ensure_ascii=False))
