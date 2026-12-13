<!-- refreshed: 2026-12-13 -->
# Architecture

**Analysis Date:** 2026-12-13

## System Overview

```text
┌─────────────────────────────────────────────────────────────┐
│              Image-to-3D P2S Pipeline (5 Phases)            │
├──────────────────┬──────────────────┬───────────────────────┤
│   Preprocess     │   Convert        │   Optimize            │
│  `image-to-3d-   │  `image-to-3d-   │  `image-to-3d-        │
│  p2s-workflow.js`│  p2s-workflow.js`│  p2s-workflow.js`     │
└────────┬─────────┴────────┬─────────┴──────────┬────────────┘
         │                  │                     │
         ▼                  ▼                     ▼
┌─────────────────────────────────────────────────────────────┐
│                    Generate & Post-Process                   │
│  `image-to-3d-p2s-workflow.js` (phases 4 & 5)              │
└─────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│  Output Artifacts                                            │
│  `output/` - STL, 3MF, G-code, configs, docs                │
└─────────────────────────────────────────────────────────────┘
```

## Component Responsibilities

| Component | Responsibility | File |
|-----------|----------------|------|
| Pipeline Orchestrator | Coordinates 5-phase image-to-3D conversion for BambuLab P2S | `image-to-3d-p2s-workflow.js` |
| Preprocess Phase | Image analysis, feature detection, method selection, P2S constraints definition | `image-to-3d-p2s-workflow.js:247-265` |
| Convert Phase | 3D model generation with watertight validation, P2S compliance | `image-to-3d-p2s-workflow.js:267-281` |
| Optimize Phase | Slicer settings calculation, print estimation, multi-color config | `image-to-3d-p2s-workflow.js:283-302` |
| Generate Phase | STL/3MF output, BambuStudio project files, reproducibility metadata | `image-to-3d-p2s-workflow.js:304-318` |
| Post-Process Phase | G-code generation, full parameter documentation, changelog, troubleshooting | `image-to-3d-p2s-workflow.js:320-336` |
| Utility Module | Basic math functions (add, multiply) for testing | `src/index.js` |

## Pattern Overview

**Overall:** Agent-based workflow pipeline with JSON Schema validation

**Key Characteristics:**
- Sequential 5-phase pipeline where each phase feeds into the next
- Each phase uses an `agent()` call with structured JSON Schema input/output
- Hardcoded BambuLab P2S 0.4mm nozzle constraints throughout
- Targeted at keychain/pendant production (multi-color, specific dimensions)
- Reproducibility-focused with seed, hashes, and software version tracking

## Layers

**Pipeline Layer (Orchestration):**
- Purpose: Execute sequential conversion phases with agent calls
- Location: `image-to-3d-p2s-workflow.js` (top-level)
- Contains: Phase definitions, agent invocations, data passing between phases
- Depends on: External `agent()` function (likely from AI SDK), JSON schemas
- Used by: CLI entry point or manual execution

**Schema Definition Layer:**
- Purpose: Define strict input/output contracts for each phase
- Location: `image-to-3d-p2s-workflow.js:13-245`
- Contains: 5 JSON Schema objects (PREPROCESS_SCHEMA, CONVERT_SCHEMA, OPTIMIZE_SCHEMA, GENERATE_SCHEMA, POSTPROCESS_SCHEMA)
- Depends on: None (pure schema definitions)
- Used by: Each phase's `agent()` call for validation

**Utility Layer:**
- Purpose: Provide reusable helper functions
- Location: `src/index.js`
- Contains: `add()`, `multiply()` functions
- Depends on: None
- Used by: Tests (`tests/index.test.js`)

**Output Layer:**
- Purpose: Persist generated artifacts
- Location: `output/`
- Contains: STL, 3MF, config files, markdown documentation, reproducibility JSON
- Depends on: Generate & Post-Process phases
- Used by: BambuStudio, 3D printers, documentation consumers

## Data Flow

### Primary Request Path

1. **Entry/Preprocess** (`image-to-3d-p2s-workflow.js:247-265`)
   - Input: User's 3MF keychain design (referenced as "Borrador de llavero.3mf")
   - Process: Analyze 30+ component objects, 3 extruders, multi-color setup
   - Output: `preprocess` object with imageAnalysis, recommendedMethod, p2sConstraints, keychainSpec

2. **Convert** (`image-to-3d-p2s-workflow.js:267-281`)
   - Input: `preprocess` output
   - Process: Generate model data (vertices, faces, volume), validate watertight, check P2S compliance
   - Output: `convert` object with modelData, conversionParams, p2sCompliance

3. **Optimize** (`image-to-3d-p2s-workflow.js:283-302`)
   - Input: `convert` output
   - Process: Calculate slicer settings (layer height 0.2mm, line width 0.45mm, etc.), print time, filament usage
   - Output: `optimize` object with printEstimate, slicerSettings, multiColor config

4. **Generate** (`image-to-3d-p2s-workflow.js:304-318`)
   - Input: `optimize` output
   - Process: Create watertight STL, 3MF package with metadata, plate config (256×256mm), filament assignments
   - Output: `generate` object with outputFiles paths, validation results, reproducibility data

5. **Post-Process** (`image-to-3d-p2s-workflow.js:320-336`)
   - Input: `generate` output
   - Process: Generate G-code, compute statistics, create full documentation (markdown), changelog, troubleshooting
   - Output: `postprocess` object with gcodePath, gcodeStats, documentation

**State Management:**
- Each phase passes its entire output object to the next phase via template literal interpolation
- No persistent state between runs - each execution is independent
- Reproducibility achieved through seed (42), image hash, params hash, software versions

## Key Abstractions

**Phase Schema:**
- Purpose: Contract definition for each pipeline stage
- Examples: `PREPROCESS_SCHEMA` (lines 13-59), `CONVERT_SCHEMA` (lines 61-113), etc.
- Pattern: JSON Schema Draft 7 with required fields, enums, nested objects

**Agent Invocation:**
- Purpose: Execute phase logic via AI agent with schema validation
- Pattern: `await agent(prompt, { schema: SCHEMA_NAME, label: 'phase-name' })`
- File: `image-to-3d-p2s-workflow.js` (5 invocations)

**P2S Constraints Object:**
- Purpose: Encapsulate BambuLab P2S 0.4mm nozzle physical limits
- Fields: minFeatureSize (0.5mm), maxLayerHeight (0.3mm), recommendedLineWidth (0.4-0.5mm), maxOverhangAngle (45°), supportThreshold
- Location: `PREPROCESS_SCHEMA` lines 35-45, referenced throughout

**Keychain Spec:**
- Purpose: Define keychain/pendant dimensional requirements
- Fields: targetSizeMm, thicknessMm, loopDiameterMm, holeDiameterMm, baseThicknessMm
- Location: `PREPROCESS_SCHEMA` lines 46-56

## Entry Points

**Main Pipeline:**
- Location: `image-to-3d-p2s-workflow.js` (top-level script)
- Triggers: Direct Node.js execution (`node image-to-3d-p2s-workflow.js`)
- Responsibilities: Execute all 5 phases sequentially, return final result object

**Test Suite:**
- Location: `tests/index.test.js`
- Triggers: `npm test` (runs Jest)
- Responsibilities: Verify utility functions in `src/index.js`

## Architectural Constraints

- **Execution Model:** Single-threaded Node.js script with async/await for agent calls
- **Global State:** None - pure functional pipeline with data passing
- **Circular Imports:** None detected (only 2 source files, no inter-dependencies)
- **External Dependencies:** Requires `agent()` function (likely from Anthropic SDK or similar AI agent framework)
- **Schema Validation:** Runtime validation via JSON Schema on each agent response

## Anti-Patterns

### Hardcoded Configuration in Workflow

**What happens:** P2S nozzle constraints, slicer settings, and keychain dimensions are embedded directly in the workflow script and schema definitions
**Why it's wrong:** Changing printer profile or keychain type requires modifying source code; not reusable for other printers or product types
**Do this instead:** Extract configuration to external files (e.g., `config/p2s-constraints.json`, `config/keychain-spec.json`) and load at runtime

### Tight Coupling to Specific Input File

**What happens:** Preprocess phase prompt references "Borrador de llavero.3mf" directly with specific object IDs (4615-4672), colors, and settings
**Why it's wrong:** Pipeline cannot process different input files without code changes; not a general image-to-3D converter
**Do this instead:** Accept input file path as parameter; analyze generically without hardcoded object IDs

### Missing Error Handling

**What happens:** No try/catch around agent calls; no validation of phase outputs before passing to next phase
**Why it's wrong:** Single phase failure crashes entire pipeline; no retry logic or graceful degradation
**Do this instead:** Wrap each phase in try/catch; validate output against schema before proceeding; add retry logic for transient failures

### Single Responsibility Violation in Main File

**What happens:** `image-to-3d-p2s-workflow.js` contains schemas, prompts, pipeline orchestration, and all phase logic in one 337-line file
**Why it's wrong:** Hard to test individual phases; difficult to maintain; violates separation of concerns
**Do this instead:** Split into `schemas/`, `phases/`, `pipeline.js` modules; each phase in its own file with exported function

## Error Handling

**Strategy:** None implemented - relies on agent() throwing on failure

**Patterns:**
- No explicit error handling observed in workflow
- Schema validation presumably handled by agent() internally
- No logging or error recovery mechanisms

## Cross-Cutting Concerns

**Logging:** Not implemented - only final return object

**Validation:** JSON Schema validation on each phase via agent() schema parameter

**Authentication:** Not applicable (local execution)

**Reproducibility:** Built into pipeline via seed (42), imageHash, paramsHash, softwareVersions tracked through all phases to final output

---

*Architecture analysis: 2026-12-13*