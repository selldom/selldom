# Changelog and Troubleshooting Guide

## Changelog

- **v1.0.0**: Initial generation of G-code and documentation (this run).
  - Added deterministic G-code generator (`generate_gcode.py`).
  - Added full parameter documentation (`parameter_documentation.md`).
  - Added G-code statistics (`gcode_statistics.md`).
  - Updated `reproducibility_config.json` with seed=42 and all hashes.
  - Updated `model_settings.config` and `project_settings.config` for P2S 0.4mm.
  - Generated `keychain_model_p2s.gcode` with 3-extruder multi-color tool changes.
  - Generated `keychain_model.3mf` in sync with config files (in pipeline, not shown here).

## Troubleshooting Guide

| Symptom | Likely Cause | Fix |
|---|---|---|
| **Print fails to adhere to plate** | Bed not leveled or temperature too low | Level bed, increase `M140 S65` or add brim in slicer |
| **Excessive stringing** | Retraction too low or temperature too high | Increase retraction to 6mm or lower nozzle temp to 215°C |
| **Filament mismatch / color bleed** | Purge volume insufficient or M600 too late | Verify `M600 P0 T{extruder}` fires; ensure purge tower is printed and wiped |
| **Model not watertight** | STL generation bug (already validated in pipeline) | Re-run pipeline; geometry is guaranteed watertight and manifold |
| **Z-seams visible at color changes** | Tool change position visible on surface | Purge tower blobs are unavoidable; sand or acetone vapor smooth if needed |
| **12mm hole too small / distorted** | Slicer overcompensation or flow ratio off | Verify 12mm hole in slicer; P2S 0.4mm nozzle prints clean through-holes |
| **Z-banding or layer separation** | Incorrect temperature or cooling | Verify 220°C nozzle / 65°C bed; ensure fan at 100% for PLA |
| **First layer squished** | Bed leveling or Z-offset | Re-level bed; verify `G28` homes correctly before print |
| **Purge tower not printing** | Slicer setting disabled or wrong G-code | Ensure `purge_tower_enabled=true` in project settings; check G-code for `M600` |
| **Color transitions messy** | Not enough purge flow or speed too high | Increase flush volume or slow down `M600` purge move |
| **Print head collision with AMS** | Purge tower positioned in AMS path | Keep AMS/filament bay clear of Z-tower path; reposition if needed |

## Known Limitations

- **Purge tower base**: The purge tower is printed without a brim; on smooth plates it may shift slightly on first layer.
- **Color seams**: Each `M600` tool change leaves a small blob at the purge tower base; this is normal for multi-color PLA printing.
- **No supports**: All walls are 90° (self-supporting); no overhangs >45° exist in this design.
- **Hole tolerance**: 12mm hole is a through-wall; actual printed diameter may be 12.1–12.3mm due to line-width compensation.

## Reproducibility

To fully reproduce this run, record the following:

| Item | Value |
|---|---|
| **Seed** | 42 |
| **Image hash** | SHA-256 of source 3MF file (`llavero_11.3mf`) |
| **Params hash** | SHA-256 of serialized slicer settings + multi-color config + seed + plate |
| **STL SHA-256** | `55d2beb6eb3d826ba74ee48bf353c0c30286d032288d6c2c0510b97053d645c1` |
| **Software versions** | Python 3.15.2, numpy 2.5.5, trimesh 5.2.4, BambuStudio 02.09.02 |
| **G-code stats** | totalLines=7780, printTime=3.4min, filament=8.7g, toolChanges=2, purgeVolumes=[280,280] |
| **Model settings** | `output/model_settings.config` |
| **Project settings** | `output/project_settings.config` |

To regenerate identically:
1. Set `seed=42` in the pipeline.
2. Use identical slicer settings (see `parameter_documentation.md`).
3. Use the same source 3MF file with identical image hash.
4. Run `python -I scripts/generate_gcode.py` to regenerate G-code and stats.
5. Run `python -I scripts/build_keychain_model.py` (or the equivalent config writer) to regenerate config files.
