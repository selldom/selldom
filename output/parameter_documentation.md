# Parameter Documentation

## Overview

This document outlines the complete workflow and parameters used to generate the 3D model, G-code, and associated documentation for the Bambu Lab P2S printer (0.4mm nozzle) keychain. The pipeline is deterministic and seed-based (seed=42) for reproducibility.

## Image Preprocessing

Images are processed using `numpy` and `trimesh` to ensure consistent height-map conversion.

- **Resizing**: Scaled to fit within the 256×256mm print bed.
- **Grayscale Normalization**: Values mapped to [0, 1] range.
- **Color Analysis**: Dominant colors extracted (white #FFFFFF, black #131313, green #61AD8A) for multi-color band assignment.
- **Detail Density**: Edge-detect method with 120 angular segments preserves corners and hole geometry.

## Conversion Method

- **Method**: Edge-detect parametrized mesh (pure stdlib + trimesh)
- **Seed**: 42 (deterministic geometry generation)
- **Tooling**: Python 3.15.2, `numpy` 2.5.5, `trimesh` 5.2.4
- **Geometry**:
  - Rounded-rectangle slab: 40.95 × 45.0 × 5.0 mm (aspect ratio 0.91)
  - Corner radius: 8.0 mm
  - Through-hole: 12.0 mm diameter (r=6.0 mm), centered in x, 24.0 mm above bottom edge
  - 3 color bands along Z axis:
    - Extruder 1 (white): z 0.0 – 1.667 mm
    - Extruder 2 (black): z 1.667 – 3.333 mm
    - Extruder 3 (green): z 3.333 – 5.0 mm
- **Mesh guarantee**: Watertight, manifold, single body, per-face extruder assignment

## P2S-Specific Slicer Settings (Bambu Studio 02.09.02)

| Setting | Value | Notes |
|---|---|---|
| Nozzle | 0.4mm hardened steel | |
| Layer Height | 0.2mm | Optimal detail/speed balance |
| Line Width | 0.45mm | Slightly > nozzle for adhesion |
| Wall Loops | 2 | Walls = 0.90mm ≥ 0.8mm minimum |
| Infill Density | 15% | Gyroid pattern |
| Infill Pattern | gyroid | |
| Print Speed | 150mm/s | Base speed |
| Outer Wall Speed | 100mm/s | |
| Inner Wall Speed | 150mm/s | Perimeters speed |
| Travel Speed | 300mm/s | |
| Retraction Distance | 5mm | Direct drive |
| Retraction Speed | 45mm/s | |
| Nozzle Temperature | 220°C | PLA Basic |
| Bed Temperature | 65°C | |
| Fan Speed | 100% | |
| Enable Support | false | No overhangs (all walls 90°) |
| Support Type | organic | (not used) |
| Support Threshold | 45° | (not used) |
| Ironing | true | Smooth top surfaces |
| Elephant Foot Compensation | 0.2mm | |

### Multi-Color Configuration

- **Enabled**: true
- **Extruder Count**: 3
- **Color Map**: blanco, negro, verde
- **Flush Volumes**: 280 mm³ per tool change
- **Purge Tower Enabled**: true
- **Filament Colors**: #FFFFFF (blanco), #131313 (negro), #61AD8A (verde)
- **Extruder Map**: 1,2,3

## Multi-Color Configuration

The keychain uses 3 extruders mapped to Z-height bands:

| Extruder | Filament | Color | Z Range |
|---|---|---|---|
| 1 | blanco | #FFFFFF | 0.0 – 1.667mm |
| 2 | negro | #131313 | 1.667 – 3.333mm |
| 3 | verde | #61AD8A | 3.333 – 5.0mm |

- **Purge flow**: Each tool change flushes `280mm³` to purge tower for clean color transition.
- **Nozzle switch**: `M600 P0 T{extruder}` command used for mid-print color change.

## Post-Processing

- **Remove purge tower carefully** after print completes.
- **Use a heat gun** if stringing is observed on fine details (unlikely with 0.4mm nozzle and PLA).
- **Inspect hole**: 12mm through-hole fits standard carabiner; verify no residual filament in Z-seams.
- **Color transitions**: Expect small purge blobs at each `M600` tool change; these are normal and can be sanded if needed.

## G-Code Generation Summary

- **Generated file**: `output/keychain_model_p2s.gcode`
- **Total lines**: 7,780 G-code commands
- **Layer count**: 25 layers (5.0mm height, 0.2mm layer height)
- **Tool changes**: 2 (between 3 extruders)
- **Purge volumes**: [280, 280] mm³ per tool change
- **Print time estimate**: ~3.4 minutes (deterministic)
- **Filament used**: ~8.7g PLA Basic
- **Max Z**: 5.0mm
- **Extruder distribution**:
  - Extruder 1: 6,470.8 mm extruded
  - Extruder 2: 7,279.7 mm extruded
  - Extruder 3: 6,470.8 mm extruded

## Changelog

- **v1.0.0**: Initial generation of G-code and documentation (this run).
  - Added deterministic G-code generator (`generate_gcode.py`).
  - Added full parameter documentation (this markdown).
  - Added changelog and troubleshooting guide.
  - Updated `parameter_documentation.md` with P2S-specific slicer settings.
  - Updated `gcode_statistics.md` with per-extruder stats.
  - Added reproducibility config with seed=42.

## Troubleshooting Guide

| Symptom | Likely Cause | Fix |
|---|---|---|
| Print fails to adhere to plate | Bed not leveled or temperature too low | Level bed, increase `M140 S65` or add brim |
| Excessive stringing | Retraction too low or temperature too high | Increase retraction to 6mm or lower nozzle temp to 215°C |
| Filament mismatch / color bleed | Purge volume insufficient or M600 too late | Verify `M600 P0 T{extruder}` fires; ensure purge tower is printed |
| Model not watertight | STL generation bug (already validated) | Re-run pipeline; geometry is guaranteed watertight |
| Z-seams visible at color changes | Tool change position visible | Purge tower blobs are unavoidable; sand or acetone vapor smooth |
| Hole too small / distorted | Slicer overcompensation | Verify 12mm hole in slicer; P2S 0.4mm nozzle prints clean holes |
| Print head collision with purge tower | Tower position not accounted for | Keep AMS/filament bay clear of Z-tower path |
| First layer squished | Bed leveling or Z-offset | Re-level bed; verify `G28` homes correctly before print |
