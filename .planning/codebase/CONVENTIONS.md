# Coding Conventions

**Analysis Date:** 2026-12-13

## Naming Patterns

**Files:**
- `src/` modules: lowercase, no dashes for single-purpose modules (`src/index.js`)
- Workflow scripts: kebab-case, domain-descriptive at repo root (`image-to-3d-p2s-workflow.js`)
- Test files: mirror source name + `.test.js` (`tests/index.test.js` mirrors `src/index.js`)

**Functions:**
- camelCase, verb-first, short and specific (`add`, `multiply` in `src/index.js`)

**Variables:**
- camelCase (`const preprocess = ...` in `image-to-3d-p2s-workflow.js`)
- Phase results stored in `const` per phase, passed to next phase via `JSON.stringify`

**Types / Schemas:**
- PascalCase + `_SCHEMA` suffix for JSON schemas (`PREPROCESS_SCHEMA`, `CONVERT_SCHEMA`, `OPTIMIZE_SCHEMA`, `GENERATE_SCHEMA`, `POSTPROCESS_SCHEMA` in `image-to-3d-p2s-workflow.js`)
- Schema fields: camelCase, `Mm3`/`Mm2`/`Mm` suffix for physical units (`volumeMm3`, `surfaceAreaMm2`, `filamentUsedMm`)

## Code Style

**Formatting:**
- No Prettier or style config detected — no `.prettierrc`, no `biome.json`
- Observed style: single quotes, 2-space indentation, semicolons, ~100-char lines

**Linting:**
- No ESLint or Biome config detected

## Import Organization

**Order:**
1. `src/` modules: no imports (pure CommonJS, zero dependencies)
2. `tests/index.test.js`: single destructured `require` of the module under test
3. Workflow script: no imports — relies on runtime globals (`agent`, `phase`) provided by the Claude Code workflow runner

**Path Aliases:**
- None — relative paths only (`../src/index` in `tests/index.test.js`)

## Module System (inconsistency to watch)

- `package.json` declares `"type": "commonjs"`, and `src/index.js` + `tests/index.test.js` use CommonJS (`require` / `module.exports`)
- `image-to-3d-p2s-workflow.js` uses ESM syntax (`export const meta`) despite the CommonJS package type — it is executed by the Claude Code workflow runner, not directly by Node
- **Prescriptive rule:** keep library/test code in `src/` and `tests/` as CommonJS. Do not add ESM syntax to files run by plain Node.

## Error Handling

**Patterns:**
- Not applicable for `src/index.js` — pure functions with no throwing paths
- Workflow script (`image-to-3d-p2s-workflow.js`) uses JSON schemas (`{ schema: X_SCHEMA, label: 'preprocess' }`) passed to `agent()` for response validation rather than try/catch
- No try/catch, no custom error classes, no error codes anywhere in the codebase

**Prescriptive rule for new code:**
- Keep `src/` functions pure and side-effect-free; validate inputs at the workflow boundary using schemas
- When adding fallible logic, throw `Error` with a descriptive message (no existing convention to conflict with)

## Logging

**Framework:** None. No `console.log` statements in source files.

## Comments

**When to Comment:**
- No comments in `src/index.js` (trivial functions)
- Workflow prompts carry their documentation inline as agent prompt text, including numeric constraints (e.g., "Layer height: 0.2mm", "Flush volumes ~280mm³")
- Project rule from `CLAUDE.md`: always write user-facing text in Spanish; code identifiers remain English

**JSDoc/TSDoc:** Not used.

## Function Design

**Size:** Small, single-purpose functions (`src/index.js` is 9 lines total)
**Parameters:** Positional, no defaults used; prefer explicit arguments
**Return Values:** Direct return of computed value; workflow phases return a single object with one key per phase (`return { preprocess, convert, optimize, generate, postprocess }`)

## Module Design

**Exports:**
- Single object export per module: `module.exports = { add, multiply };` in `src/index.js`
- No default exports, no named ESM exports in `src/`

**Barrel Files:** `src/index.js` effectively acts as the barrel for the `src/` directory (currently the only module there)

---

*Convention analysis: 2026-12-13*
