# Codebase Structure

**Analysis Date:** 2026-12-13

## Directory Layout

```
claudecodepro2/
├── .claude/                  # Claude Code local settings (settings.local.json, scheduled_tasks.lock)
├── .planning/                # GSD planning documents
│   └── codebase/            # Codebase analysis docs (ARCHITECTURE.md, STRUCTURE.md, ...)
├── node_modules/             # Installed dependencies (gitignored)
├── output/                   # Pipeline artifacts: STL, 3MF, G-code stats, configs, docs
├── src/                      # Core library code (utility module)
├── tests/                    # Jest test suite
├── image-to-3d-p2s-workflow.js  # Main 5-phase image-to-3D pipeline script (package.json "main")
├── package.json              # Project manifest (CommonJS, Jest, anthropic SDK)
├── package-lock.json         # Lockfile
├── CLAUDE.md                 # Project instructions for Claude
└── .gitignore                # Ignores node_modules/, .env, *.log
```

## Directory Purposes

**`.claude/`:**
- Purpose: Claude Code local configuration
- Contains: `settings.local.json`, `scheduled_tasks.lock`
- Key files: local-only; do not commit secrets from here

**`.planning/codebase/:**
- Purpose: GSD codebase analysis documents consumed by planning/execution
- Contains: `ARCHITECTURE.md`, `STRUCTURE.md` (other docs created on demand)
- Key files: this directory's documents

**`output/`:**
- Purpose: Generated artifacts from the P2S pipeline runs
- Contains: 3D model files, slicer configs, documentation
- Key files:
  - `model.stl` - watertight STL model
  - `project.3mf` - 3MF package
  - `project_settings.config`, `model_settings.config` - BambuStudio settings
  - `gcode_statistics.md` - G-code stats (125,042 lines, ~142 min, 48.3g filament)
  - `parameter_documentation.md`, `troubleshooting.md` - reproducibility docs
  - `reproducibility_config.json` - seed (42), imageHash, paramsHash, software versions (python 3.15.2, numpy 2.5.5, trimesh 5.2.4, bambuStudio 1.9.0)

**`src/`:**
- Purpose: Reusable library code
- Contains: single module `index.js` exporting `add(a, b)` and `multiply(a, b)` (CommonJS)
- Key files: `src/index.js`

**`tests/`:**
- Purpose: Jest unit tests
- Contains: `index.test.js` testing `src/index.js` functions
- Key files: `tests/index.test.js`

## Key File Locations

**Entry Points:**
- `image-to-3d-p2s-workflow.js`: Main pipeline script (also declared as `main` in `package.json`); runs 5 agent-driven phases (Preprocess → Convert → Optimize → Generate → Post-Process) with JSON Schema contracts; returns combined result object
- `tests/index.test.js`: Test entry via `npm test`

**Configuration:**
- `package.json`: project manifest, scripts (`test: jest`), dependencies (`anthropic`, `jest`)
- `CLAUDE.md`: project rules (spanish-only responses, no /config edits without asking, no new deps, no date libraries other than date-fns)
- `output/reproducibility_config.json`: pipeline run reproducibility metadata

**Core Logic:**
- `image-to-3d-p2s-workflow.js:13-245`: five JSON Schema definitions (PREPROCESS/CONVERT/OPTIMIZE/GENERATE/POSTPROCESS_SCHEMA)
- `image-to-3d-p2s-workflow.js:247-336`: sequential `phase()` + `agent()` pipeline body
- `src/index.js`: utility math functions

**Testing:**
- `tests/index.test.js`: Jest tests using `require('../src/index')`

## Naming Conventions

**Files:**
- Main script: kebab-case with domain suffix - `image-to-3d-p2s-workflow.js`
- Source modules: lowercase, plain - `index.js`
- Tests: mirror source name + `.test.js` suffix - `index.test.js`
- Output artifacts: lowercase with descriptive names and standard extensions (`.stl`, `.3mf`, `.config`, `.md`, `.json`)

**Directories:**
- lowercase, plural for collections - `src/`, `tests/`, `output/`
- dot-directories for tooling - `.planning/`, `.claude/`

**Code identifiers:**
- Functions: camelCase - `add`, `multiply`
- Schema constants: UPPER_SNAKE_CASE - `PREPROCESS_SCHEMA`, `CONVERT_SCHEMA`
- Phase labels: lowercase single word - `'preprocess'`, `'convert'`
- Module export: CommonJS `module.exports = { add, multiply }`

## Where to Add New Code

**New Pipeline Phase:**
- Schemas: add to the schema block at the top of `image-to-3d-p2s-workflow.js` (lines 13-245) following the UPPER_SNAKE_CASE `_SCHEMA` pattern
- Phase invocation: add after the last `phase()`/`agent()` block, passing previous phase output via `${JSON.stringify(previous)}`

**New Feature/Module:**
- Primary code: `src/` (CommonJS, export via `module.exports`)
- Tests: `tests/<name>.test.js` using `require('../src/<name>')` and Jest `test`/`expect`

**New Output Artifact Types:**
- Files: `output/` with lowercase names
- Reproducibility metadata: extend `output/reproducibility_config.json` structure

**Utilities:**
- Shared helpers: `src/` modules; keep them pure functions with named exports

## Special Directories

**`output/`:**
- Purpose: pipeline run artifacts
- Generated: Yes (by the workflow; currently committed with one sample run)
- Committed: Yes (not in `.gitignore`)

**`node_modules/`:**
- Purpose: npm dependencies
- Generated: Yes
- Committed: No (gitignored)

**`.planning/`:**
- Purpose: GSD planning and codebase analysis docs
- Generated: Yes (by GSD commands)
- Committed: Yes

**`.claude/`:**
- Purpose: Claude Code local settings
- Generated: Yes (by Claude Code)
- Committed: `settings.local.json` implies local-only content

---

*Structure analysis: 2026-12-13*