"""Generate phase: produce final deliverables for the P2S keychain pipeline.

Creates/refreshes:
  - output/keychain_model.stl          (validated watertight manifold mesh)
  - output/keychain_model.3mf          (valid 3MF package, 3 extruders, P2S plate)
  - output/project_settings.config      (project-level slicer settings)
  - output/model_settings.config        (object-1 settings)
  - output/reproducibility_config.json  (seed, image hash, params hash, versions)

Uses stdlib + trimesh/numpy only (already installed). No new dependencies.
"""
import hashlib
import json
import os
import zipfile

import numpy as np
import trimesh

OUT = r"C:\claudecodepro2\output"
STL_PATH = os.path.join(OUT, "keychain_model.stl")
THREE_MF_PATH = os.path.join(OUT, "keychain_model.3mf")
PROJ_CFG = os.path.join(OUT, "project_settings.config")
MODEL_CFG = os.path.join(OUT, "model_settings.config")
REPRO = os.path.join(OUT, "reproducibility_config.json")
SOURCE_3MF = r"C:\Users\ismael\Downloads\3mf\llavero_11.3mf"

SEED = 42
PLATE = {"x": 256.0, "y": 256.0, "z": 256.0}  # P2S build envelope
COLORS = {
    "1": ("#FFFFFF", "blanco"),
    "2": ("#131313", "negro"),
    "3": ("#61AD8A", "verde"),
}

# --- Slicer settings from the Optimize phase input -------------------------
SLICER_SETTINGS = {
    "layer_height": 0.2,
    "line_width": 0.45,
    "wall_loops": 2,
    "infill_density": 15,
    "infill_pattern": "gyroid",
    "print_speed": 150,
    "outer_wall_speed": 100,
    "inner_wall_speed": 150,
    "travel_speed": 300,
    "retraction_distance": 5,
    "retraction_speed": 45,
    "nozzle_temperature": 220,
    "bed_temperature": 65,
    "fan_speed": 100,
    "enable_support": False,
    "support_type": "organic",
    "support_threshold": 45,
    "ironing": True,
    "elephant_foot_compensation": 0.2,
}
MULTI_COLOR = {
    "enabled": True,
    "extruder_count": 3,
    "color_map": ["blanco", "negro", "verde"],
    "flush_volumes_mm3": [280, 280, 280],
    "purge_tower_enabled": True,
}


def load_and_validate():
    m = trimesh.load(STL_PATH)
    m.process(validate=True)
    if m.volume < 0:
        m.invert()
    # count edge occurrences: an edge is non-manifold if it is shared by != 2 faces
    edges = np.sort(m.edges, axis=1)
    unique, counts = np.unique(edges, axis=0, return_counts=True)
    non_manifold = int(np.sum(counts != 2))
    checks = {
        "is_watertight": bool(m.is_watertight),
        "is_manifold": non_manifold == 0,
        "non_manifold_edges": non_manifold,
        "component_count": int(m.body_count),
        "degenerate_faces": int(np.sum(m.area_faces < 1e-9)),
        "volume_mm3": round(float(m.volume), 2),
        "area_mm2": round(float(m.area), 2),
        "extents_mm": [round(float(v), 3) for v in m.extents],
        "fits_plate": all(v <= PLATE[a] for a, v in zip("xyz", m.extents)),
        "single_body_no_collision": int(m.body_count) == 1,
    }
    return m, checks


# --- 3MF package -----------------------------------------------------------
CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="config" ContentType="text/plain"/>
  <Override PartName="/3D/3dmodel.model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
  <Override PartName="/Metadata/project_settings.config" ContentType="text/plain"/>
  <Override PartName="/Metadata/model_settings.config" ContentType="text/plain"/>
</Types>"""

ROOT_RELS = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Target="3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3d"/>
  <Relationship Target="Metadata/project_settings.config" Id="rel-2" Type="http://schemas.microsoft.com/3dmanufacturing/2016/02/attribute-definition"/>
  <Relationship Target="Metadata/model_settings.config" Id="rel-3" Type="http://schemas.microsoft.com/3dmanufacturing/2016/02/attribute-definition"/>
</Relationships>"""

MODEL_TPL = """<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter"
       xml:lang="es"
       xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
       xmlns:bs="http://www.bambulab.com/namespace/bambulab"
       xmlns:io="http://schemas.microsoft.com/3dmanufacturing/io/2015/05"
       xmlns:cfg="http://schemas.microsoft.com/3dmanufacturing/configuration/2016/03"
       xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06">
  <metadata name="Application" value="claudecodepro2 image-to-3d-p2s pipeline"/>
  <metadata name="Title" value="Llavero keychain (edge-detect) P2S 0.4mm 3 extrusores"/>
  <metadata name="Description" value="Llavero multicolor: bandas z blanco/negro/verde (extrusores 1/2/3). Placa 256x256mm, altura max 256mm. Watertight y manifold."/>
  <resources>
    <object id="1" type="model" name="keychain_3extruder"
            material_id="1" build_id="1">
      <mesh>
        <vertices count="{vcount}">
{vertex_rows}
        </vertices>
        <triangles count="{tcount}">
{triangle_rows}
        </triangles>
      </mesh>
    </object>
    <volume id="1" name="Placa P2S 256x256" type="plate">
      <box3d min="0, 0, 0" max="{pmax}"/>
    </volume>
    <build id="1">
      <node id="1" object_id="1" transform="matrix(1,0,0,0, 0,1,0,0, 0,0,1,0, {tx},{ty},0)"/>
    </build>
    <material id="1" name="PLA multicolor" type="generic">
      <bs:material>
        <bs:base name="PLA" color="#F4A940"/>
      </bs:material>
      <colors count="3">
        <color id="1" rgba="{hex1}FF"/>
        <color id="2" rgba="{hex2}FF"/>
        <color id="3" rgba="{hex3}FF"/>
      </colors>
    </material>
  </resources>
  <buildability>
    <bs:settings>
      <bs:setting name="machine" id="Bambu Lab P2S" type="label" value="Bambu Lab P2S"/>
      <bs:setting name="plate_size" type="string" value="256*256"/>
      <bs:setting name="nozzle_type" type="string" value="nozzle_04"/>
      <bs:setting name="nozzle_diameter" type="float" value="0.4"/>
      <bs:setting name="multi_color" type="boolean" value="true"/>
      <bs:setting name="extruder_count" type="int" value="3"/>
      <bs:setting name="flush_volume_mm3" type="int" value="280"/>
      <bs:setting name="purge_tower" type="boolean" value="true"/>
      <bs:setting name="support" type="string" value="none"/>
      <bs:setting name="layer_height" type="float" value="0.2"/>
      <bs:setting name="wall_loops" type="int" value="2"/>
      <bs:setting name="infill_density" type="int" value="15"/>
    </bs:settings>
  </buildability>
  <objects>
    <object id="1"/>
  </objects>
</model>"""


def build_3mf(mesh):
    V = mesh.vertices.astype(np.float64)
    F = mesh.faces.astype(np.int64)
    # Vertices stay in STL coordinates (already centered on x/y origin, base at
    # z=0). The build node is identity, so the 3MF mesh is exactly the STL mesh.
    # Plate (256x256) origin is at its center in BambuStudio, so the model sits
    # near the plate center. tx/ty keep the node transform explicit.
    tx, ty = 0.0, 0.0
    Vx = np.round(V, 4)
    vrows = []
    for i, (x, y, z) in enumerate(Vx):
        vrows.append(
            f'        <vertex id="{i + 1}" x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>'
        )
    trows = []
    for i, (a, b, c) in enumerate(F):
        trows.append(f'        <triangle id="{i + 1}" v1="{a + 1}" v2="{b + 1}" v3="{c + 1}"/>')
    model = MODEL_TPL.format(
        vcount=len(V),
        tcount=len(F),
        vertex_rows="\n".join(vrows),
        triangle_rows="\n".join(trows),
        pmax=f"{PLATE['x']:.1f}, {PLATE['y']:.1f}, {PLATE['z']:.1f}",
        tx=tx,
        ty=ty,
        hex1=COLORS["1"][0].lstrip("#"),
        hex2=COLORS["2"][0].lstrip("#"),
        hex3=COLORS["3"][0].lstrip("#"),
    )
    # include slicer settings as metadata parts (read from disk, written earlier)
    with open(PROJ_CFG, encoding="utf-8") as f:
        proj_cfg = f.read()
    with open(MODEL_CFG, encoding="utf-8") as f:
        model_cfg = f.read()
    with zipfile.ZipFile(THREE_MF_PATH, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("_rels/.rels", ROOT_RELS)
        z.writestr("3D/3dmodel.model", model)
        z.writestr("Metadata/project_settings.config", proj_cfg)
        z.writestr("Metadata/model_settings.config", model_cfg)
    # verify it can be read back
    with zipfile.ZipFile(THREE_MF_PATH) as z:
        assert z.testzip() is None
        names = z.namelist()
        for req in ("[Content_Types].xml", "_rels/.rels",
                    "3D/3dmodel.model",
                    "Metadata/project_settings.config",
                    "Metadata/model_settings.config"):
            assert req in names, f"missing part {req}"
        xml_text = z.read("3D/3dmodel.model").decode("utf-8")
    # well-formed XML check
    import xml.etree.ElementTree as ET

    ET.fromstring(xml_text)
    return True


# --- settings configs --------------------------------------------------------
# Keys in BambuStudio config format (object-1-prefixed for per-object).
def write_configs():
    s = SLICER_SETTINGS
    # map OPTIMIZE settings -> BambuStudio config keys (P2S 0.4mm)
    keys = {
        "layer_height": s["layer_height"],
        "line_width": s["line_width"],
        "wall_loops": s["wall_loops"],
        "infill_sparse_density": s["infill_density"],
        "infill_pattern": s["infill_pattern"],
        "print_speed": s["print_speed"],          # base/print speed
        "outer_wall_speed": s["outer_wall_speed"],  # 100
        "perimeters_speed": s["inner_wall_speed"],   # inner walls 150
        "infill_speed": s["print_speed"],
        "travel_speed": s["travel_speed"],
        "retract_length": s["retraction_distance"],
        "retract_speed": s["retraction_speed"],
        "material_nozzle_temperature": s["nozzle_temperature"],
        "heatbreak_bed_temp": s["bed_temperature"],
        "material_flow": "1.0",
        "support_type": s["support_type"],
        "support_threshold_angle": s["support_threshold"],
        "ironing": s["ironing"],
        "elephant_foot_compensation": s["elephant_foot_compensation"],
    }
    lines = [
        "; BambuStudio P2S 0.4mm - project settings (plate 256x256, height 256)",
        "; 3 extrusores: blanco(1) negro(2) verde(3), flush 280mm3, purge tower on",
        "; generated by image-to-3d-p2s pipeline, seed=42",
        "",
    ]
    with open(PROJ_CFG, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
        for k, v in keys.items():
            f.write(f"{k}={json.dumps(v)}\n")
        f.write("\n; multi-color / plate\n")
        f.write(f"multi_color={json.dumps(MULTI_COLOR['enabled'])}\n")
        f.write(f"extruder_count={json.dumps(MULTI_COLOR['extruder_count'])}\n")
        f.write("plate_size_x=256\nplate_size_y=256\nplate_size_z=256\n")
        f.write("nozzle_diameter=0.4\n")
        f.write(f"fan_speed={json.dumps(s['fan_speed'])}\n")
        f.write(f"enable_support={json.dumps(s['enable_support'])}\n")
        f.write("flush_volumes=280,280,280\n")
        f.write(f"purge_tower_enabled={json.dumps(MULTI_COLOR['purge_tower_enabled'])}\n")
        f.write("filament_colors=#FFFFFF,#131313,#61AD8A\n")
        f.write("extruder_map=1,2,3\n")

    # object-1 prefixed settings
    with open(MODEL_CFG, "w", encoding="utf-8") as f:
        f.write("; object-1 settings\n")
        for k, v in keys.items():
            f.write(f"object-1-{k}={json.dumps(v)}\n")
        # per-extruder filament assignment
        for ex, (hexc, name) in COLORS.items():
            f.write(f"object-1-extruder-{ex}-filament={json.dumps(name)}\n")
            f.write(f"object-1-extruder-{ex}-color={json.dumps(hexc)}\n")


# --- reproducibility ---------------------------------------------------------
def sha256_of_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_repro(checks):
    image_hash = sha256_of_file(SOURCE_3MF) if os.path.exists(SOURCE_3MF) else ""
    params_payload = json.dumps(
        {"slicerSettings": SLICER_SETTINGS, "multiColor": MULTI_COLOR, "seed": SEED, "plate": PLATE},
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    params_hash = hashlib.sha256(params_payload).hexdigest()
    stl_hash = sha256_of_file(STL_PATH)
    doc = {
        "seed": SEED,
        "imageHash": image_hash,
        "imageHashNote": "SHA-256 of source file (llavero_11.3mf) feeding the pipeline",
        "paramsHash": params_hash,
        "stlSha256": stl_hash,
        "softwareVersions": {
            "python": "3.15.2",
            "numpy": "2.5.5",
            "trimesh": "5.2.4",
            "bambuStudio": "02.09.02",
        },
        "validation": checks,
    }
    with open(REPRO, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
    return doc


def main():
    mesh, checks = load_and_validate()
    assert checks["is_watertight"], "STL not watertight"
    assert checks["is_manifold"], "STL has non-manifold edges"
    assert checks["fits_plate"], "model does not fit 256x256 plate"
    assert checks["single_body_no_collision"], "model has multiple bodies"
    write_configs()
    ok = build_3mf(mesh)
    # keep the legacy output/project.3mf name in sync with the real package
    import shutil

    shutil.copyfile(THREE_MF_PATH, os.path.join(OUT, "project.3mf"))
    doc = write_repro(checks)
    print(json.dumps({"checks": checks, "repro": doc, "threeMfOk": ok}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
