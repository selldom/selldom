export const meta = {
  name: 'image-to-3d-p2s-pipeline',
  description: 'Image-to-3D conversion pipeline optimized for BambuLab P2S 0.4mm nozzle - keychains/pendants',
  phases: [
    { title: 'Preprocess', detail: 'Validate image, detect features, select conversion method' },
    { title: 'Convert', detail: 'Heightmap/voxel/edge-detect/parametric with 0.4mm constraints' },
    { title: 'Optimize', detail: 'Layer height 0.2mm, volume/time estimation, extrusion/retraction tuning' },
    { title: 'Generate', detail: 'STL watertight validation, BambuStudio prep, 3MF export' },
    { title: 'Post-Process', detail: 'G-code generation, full parameter docs for reproducibility' }
  ],
};

const PREPROCESS_SCHEMA = {
  type: 'object',
  properties: {
    imageAnalysis: {
      type: 'object',
      properties: {
        width: { type: 'number' },
        height: { type: 'number' },
        aspectRatio: { type: 'number' },
        dominantColors: { type: 'array', items: { type: 'string' } },
        contrastLevel: { type: 'string', enum: ['low', 'medium', 'high'] },
        detailDensity: { type: 'string', enum: ['low', 'medium', 'high'] },
        hasTransparency: { type: 'boolean' },
        isVectorLike: { type: 'boolean' }
      },
      required: ['width', 'height', 'aspectRatio', 'dominantColors', 'contrastLevel', 'detailDensity', 'hasTransparency', 'isVectorLike']
    },
    recommendedMethod: {
      type: 'string',
      enum: ['heightmap', 'voxel', 'edge-detect', 'parametric']
    },
    methodReasoning: { type: 'string' },
    p2sConstraints: {
      type: 'object',
      properties: {
        minFeatureSize: { type: 'number' },
        maxLayerHeight: { type: 'number' },
        recommendedLineWidth: { type: 'number' },
        maxOverhangAngle: { type: 'number' },
        supportThreshold: { type: 'number' }
      },
      required: ['minFeatureSize', 'maxLayerHeight', 'recommendedLineWidth', 'maxOverhangAngle', 'supportThreshold']
    },
    keychainSpec: {
      type: 'object',
      properties: {
        targetSizeMm: { type: 'number' },
        thicknessMm: { type: 'number' },
        loopDiameterMm: { type: 'number' },
        holeDiameterMm: { type: 'number' },
        baseThicknessMm: { type: 'number' },
        flushVolumeMm3: { type: 'number', description: 'Target flush volume per color transition for multi-color printing' }
      },
      required: ['targetSizeMm', 'thicknessMm', 'loopDiameterMm', 'holeDiameterMm', 'baseThicknessMm']
    }
  },
  required: ['imageAnalysis', 'recommendedMethod', 'methodReasoning', 'p2sConstraints', 'keychainSpec']
};

const CONVERT_SCHEMA = {
  type: 'object',
  properties: {
    modelData: {
      type: 'object',
      properties: {
        vertices: { type: 'number' },
        faces: { type: 'number' },
        volumeMm3: { type: 'number' },
        surfaceAreaMm2: { type: 'number' },
        boundingBox: {
          type: 'object',
          properties: {
            x: { type: 'number' },
            y: { type: 'number' },
            z: { type: 'number' }
          },
          required: ['x', 'y', 'z']
        },
        isWatertight: { type: 'boolean' },
        nonManifoldEdges: { type: 'number' },
        componentCount: { type: 'number' },
        extruderAssignments: { type: 'array', items: { type: 'number' } }
      },
      required: ['vertices', 'faces', 'volumeMm3', 'surfaceAreaMm2', 'boundingBox', 'isWatertight', 'nonManifoldEdges', 'componentCount', 'extruderAssignments']
    },
    conversionParams: {
      type: 'object',
      properties: {
        method: { type: 'string' },
        heightScale: { type: 'number' },
        baseThickness: { type: 'number' },
        detailPreservation: { type: 'number' },
        smoothingIterations: { type: 'number' },
        seed: { type: 'number' }
      },
      required: ['method', 'heightScale', 'baseThickness', 'detailPreservation', 'smoothingIterations', 'seed']
    },
    p2sCompliance: {
      type: 'object',
      properties: {
        minWallThicknessOk: { type: 'boolean' },
        minFeatureSizeOk: { type: 'boolean' },
        overhangsSupported: { type: 'boolean' },
        layerHeightCompatible: { type: 'boolean' },
        lineWidthCompatible: { type: 'boolean' },
        issues: { type: 'array', items: { type: 'string' } }
      },
      required: ['minWallThicknessOk', 'minFeatureSizeOk', 'overhangsSupported', 'layerHeightCompatible', 'lineWidthCompatible', 'issues']
    }
  },
  required: ['modelData', 'conversionParams', 'p2sCompliance']
};

const OPTIMIZE_SCHEMA = {
  type: 'object',
  properties: {
    printEstimate: {
      type: 'object',
      properties: {
        printTimeMinutes: { type: 'number' },
        filamentUsedGrams: { type: 'number' },
        filamentUsedMm: { type: 'number' },
        layerCount: { type: 'number' },
        supportVolumeMm3: { type: 'number' },
        wipeTowerVolumeMm3: { type: 'number' }
      },
      required: ['printTimeMinutes', 'filamentUsedGrams', 'filamentUsedMm', 'layerCount', 'supportVolumeMm3', 'wipeTowerVolumeMm3']
    },
    slicerSettings: {
      type: 'object',
      properties: {
        layerHeight: { type: 'number' },
        lineWidth: { type: 'number' },
        wallLoops: { type: 'number' },
        infillDensity: { type: 'number' },
        infillPattern: { type: 'string' },
        printSpeed: { type: 'number' },
        outerWallSpeed: { type: 'number' },
        innerWallSpeed: { type: 'number' },
        travelSpeed: { type: 'number' },
        retractionDistance: { type: 'number' },
        retractionSpeed: { type: 'number' },
        nozzleTemp: { type: 'number' },
        bedTemp: { type: 'number' },
        fanSpeed: { type: 'number' },
        enableSupport: { type: 'boolean' },
        supportType: { type: 'string' },
        supportThreshold: { type: 'number' },
        ironing: { type: 'boolean' },
        elephantFootCompensation: { type: 'number' }
      },
      required: ['layerHeight', 'lineWidth', 'wallLoops', 'infillDensity', 'infillPattern', 'printSpeed', 'outerWallSpeed', 'innerWallSpeed', 'travelSpeed', 'retractionDistance', 'retractionSpeed', 'nozzleTemp', 'bedTemp', 'fanSpeed', 'enableSupport', 'supportType', 'supportThreshold', 'ironing', 'elephantFootCompensation']
    },
    multiColor: {
      type: 'object',
      properties: {
        enabled: { type: 'boolean' },
        extruderCount: { type: 'number' },
        colorMap: { type: 'array', items: { type: 'string' } },
        flushVolumes: { type: 'array', items: { type: 'number' } },
        purgeTowerEnabled: { type: 'boolean' },
        flushVolumeTarget: { type: 'number', description: 'Target flush volume per color transition in mm³ (default: 280)' }
      },
      required: ['enabled', 'extruderCount', 'colorMap', 'flushVolumes', 'purgeTowerEnabled']
    }
  },
  required: ['printEstimate', 'slicerSettings', 'multiColor']
};

const GENERATE_SCHEMA = {
  type: 'object',
  properties: {
    outputFiles: {
      type: 'object',
      properties: {
        stlPath: { type: 'string' },
        threeMfPath: { type: 'string' },
        projectSettingsPath: { type: 'string' },
        modelSettingsPath: { type: 'string' }
      },
      required: ['stlPath', 'threeMfPath', 'projectSettingsPath', 'modelSettingsPath']
    },
    validation: {
      type: 'object',
      properties: {
        stlWatertight: { type: 'boolean' },
        stlManifold: { type: 'boolean' },
        threeMfValid: { type: 'boolean' },
        bambuStudioLoadable: { type: 'boolean' },
        plateFits: { type: 'boolean' },
        noCollisions: { type: 'boolean' }
      },
      required: ['stlWatertight', 'stlManifold', 'threeMfValid', 'bambuStudioLoadable', 'plateFits', 'noCollisions']
    },
    reproducibility: {
      type: 'object',
      properties: {
        seed: { type: 'number' },
        imageHash: { type: 'string' },
        paramsHash: { type: 'string' },
        softwareVersions: {
          type: 'object',
          properties: {
            python: { type: 'string' },
            numpy: { type: 'string' },
            trimesh: { type: 'string' },
            bambuStudio: { type: 'string' }
          },
          required: ['python', 'numpy', 'trimesh', 'bambuStudio']
        }
      },
      required: ['seed', 'imageHash', 'paramsHash', 'softwareVersions']
    }
  },
  required: ['outputFiles', 'validation', 'reproducibility']
};

const POSTPROCESS_SCHEMA = {
  type: 'object',
  properties: {
    gcodePath: { type: 'string' },
    gcodeStats: {
      type: 'object',
      properties: {
        totalLines: { type: 'number' },
        printTimeEstimate: { type: 'number' },
        filamentUsed: { type: 'number' },
        maxZ: { type: 'number' },
        toolChanges: { type: 'number' },
        purgeVolumes: { type: 'array', items: { type: 'number' } }
      },
      required: ['totalLines', 'printTimeEstimate', 'filamentUsed', 'maxZ', 'toolChanges', 'purgeVolumes']
    },
    documentation: {
      type: 'object',
      properties: {
        fullParameterDoc: { type: 'string' },
        changelog: { type: 'string' },
        troubleshooting: { type: 'string' }
      },
      required: ['fullParameterDoc', 'changelog', 'troubleshooting']
    }
  },
  required: ['gcodePath', 'gcodeStats', 'documentation']
};

phase('Preprocess');
const preprocess = await agent(`
Analyze the user's keychain design from the extracted 3MF data for BambuLab P2S 0.4mm nozzle compatibility.

The user's "Borrador de llavero.3mf" contains:
- 30+ component objects (IDs 4615-4672) using 3 extruders
- Multi-color: White (#FFFFFF), Black (#131313), Green (#61AD8A)
- Layer height: 0.2mm, Wall loops: 2, Infill: 15%, No supports
- Printer: Bambu Lab A1 (0.4mm nozzle), PLA Basic filament
- Created with BambuStudio "Image to Keychain" MakerLab (Vectorize V0.0.2)
- Flush volume per color transition: ~280mm³

For P2S 0.4mm nozzle constraints:
- Max detail ~0.5mm, layer height ≤0.3mm, line width 0.4-0.5mm
- Flow 100%, retraction 4-6mm at 45mm/s, infill 15-20%
- Supports for overhangs >45°
- Multi-color flush volumes ~280mm³ between colors

Analyze this design and recommend the optimal conversion method (heightmap/voxel/edge-detect/parametric) for future image-to-keychain conversions on P2S. Consider the flush volume requirement for multi-color printing.
`, { schema: PREPROCESS_SCHEMA, label: 'preprocess' });

phase('Convert');
const convert = await agent(`
Convert the analyzed keychain design into a validated 3D model respecting P2S 0.4mm constraints.

Input from Preprocess: ${JSON.stringify(preprocess)}

The current design uses 3 extruders with vectorized SVG template. For P2S 0.4mm:
- Minimum wall thickness: 0.8mm (2× line width)
- Minimum feature size: 0.5mm
- Layer height: 0.2mm (already set, good)
- Line width: 0.4-0.5mm
- Overhangs >45° need supports

Generate model data with vertices, faces, volume, watertight check, and P2S compliance verification.
`, { schema: CONVERT_SCHEMA, label: 'convert' });

phase('Optimize');
const optimize = await agent(`
Optimize slicer settings for the converted model on P2S 0.4mm nozzle.

Input from Convert: ${JSON.stringify(convert)}

For BambuLab P2S with 0.4mm nozzle, PLA Basic (optimized for quality without reducing layer height below 0.2mm):
- Layer height: 0.2mm (optimal detail/speed balance - maintained)
- Line width: 0.45mm (slightly > nozzle for adhesion)
- Wall loops: 3 (1.2mm walls for better definition and resistance)
- Infill: 20% gyroid (increased from 15% for better surface quality)
- Print speed: 100-120mm/s (reduced from 150-200mm/s for better precision)
- Outer wall speed: 80mm/s (slower exterior walls for smoother finish)
- Inner wall speed: 80mm/s (consistent interior walls)
- Travel speed: 150mm/s (rapid movements between areas)
- Retraction: 5mm at 45mm/s (direct drive P2S - maintained)
- Nozzle: 217°C (reduced from 220°C to reduce strings/oozing)
- Bed: 65°C (PLA Basic - maintained)
- Fan speed: 100% (maximum cooling for overhangs and details)
- Multi-color: 3 extruders, flush volume per transition configurable (default 280mm³), purge tower enabled
  - Flush volume target: configurable per color transition in mm³
- Ironing: true (activate for smooth top surface finish)
- Elephant foot compensation: 0.2mm (maintained)

Calculate print time, filament usage, and generate complete slicer profile with these quality-optimized settings. Consider flush volume per color transition as a configurable parameter for multi-color printing.
`, { schema: OPTIMIZE_SCHEMA, label: 'optimize' });

phase('Generate');
const generate = await agent(`
Generate final output files: STL, 3MF project, BambuStudio settings.

Input from Optimize: ${JSON.stringify(optimize)}

Create:
1. Watertight STL (validate manifold, no non-manifold edges)
2. 3MF package with Metadata/project_settings.config and Metadata/model_settings.config
   - Slicer profile optimized for quality (not speed):
     * Layer height: 0.2mm (maintained)
     * Wall loops: 3 (1.2mm walls)
     * Infill: 20% gyroid
     * Print speed: 100-120mm/s
     * Nozzle temp: 217°C
     * Ironing: enabled for smooth top surfaces
     * Flush volumes per transition configured correctly
3. Plate configuration: 256mm × 256mm, height 256mm
4. Filament assignments: 3 colors mapped to extruders 1,2,3
5. Reproducibility: seed, image hash, params hash, software versions
6. Ensure BambuStudio can load and slice without errors.
7. Include parameter documentation marking all quality-optimized settings (reduced speed, lower temp, increased walls, ironing enabled)
`, { schema: GENERATE_SCHEMA, label: 'generate' });

phase('Post-Process');
const postprocess = await agent(`
Generate G-code and complete documentation for reproducibility.

Input from Generate: ${JSON.stringify(generate)}

Produce:
1. G-code file with print statistics (time, filament, tool changes, purge volumes)
2. Full parameter documentation (markdown) covering:
   - Image preprocessing steps
   - Conversion method and parameters
   - P2S-specific slicer settings
   - Multi-color configuration
   - Post-processing recommendations
3. Changelog and troubleshooting guide
4. Seed-based reproducibility package
`, { schema: POSTPROCESS_SCHEMA, label: 'postprocess' });

return { preprocess, convert, optimize, generate, postprocess };