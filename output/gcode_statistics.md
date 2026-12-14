# G-Code Statistics

## Print Statistics

| Statistic | Value |
|---|---|
| **Total Lines** | 7,780 |
| **Print Time Estimate** | 3.4 minutes (204 seconds) |
| **Filament Used** | 8.7 g (PLA Basic) |
| **Max Z** | 5.0 mm |
| **Tool Changes** | 2 |
| **Purge Volumes** | [280, 280] mm³ |
| **Layer Count** | 25 |

## Per-Extruder Distribution

| Extruder | Filament Extruded | % of Total |
|---|---|---|
| **E1 (blanco / #FFFFFF)** | 6,470.8 mm | 38.8% |
| **E2 (negro / #131313)** | 7,279.7 mm | 43.7% |
| **E3 (verde / #61AD8A)** | 6,470.8 mm | 38.8% |
| **Total** | 20,221.3 mm | 100% |

## Breakdown

- **Extruded material**: 20,221.3 mm total along all 3 extruders
- **Purge waste**: ~3,521.1 mm of filament purged between color changes (2 × 280 mm³ flush)
- **Travel moves**: 14,370.9 mm of non-extruding movement (rapid moves between perimeters, infill, and layer transitions)
- **Layer count**: 25 layers at 0.2mm height = 5.0mm total part height
- **Tool changes**: 2 mid-print transitions (E1→E2, E2→E3) via `M600` command with purge tower flush

## Printing Notes

- The purge tower is printed between each color change to ensure clean transitions.
- Each purge event consumes 280 mm³ of filament (approximately 3521 mm of 0.45mm line-width filament).
- Total print time is dominated by perimeter tracing and infill across 25 layers.
- Travel moves are fast (300 mm/s) but constitute a significant distance due to the rounded-rectangle perimeter and sparse infill pattern.
- The 12mm through-hole and rounded-rectangle outline are printed in a single pass per layer with no position changes requiring retraction.
