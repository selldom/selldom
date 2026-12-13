# Testing Patterns

**Analysis Date:** 2026-12-13

## Test Framework

**Runner:**
- Jest ^30.5.2 (only devDependency)
- No `jest.config.js` detected — Jest runs with default config (auto-detects `tests/` via default test match patterns; the root `image-to-3d-p2s-workflow.js` is not matched by default patterns)

**Assertion Library:**
- Jest built-in `expect()` — no additional assertion packages

**Run Commands:**
```bash
npm test              # Run all tests (jest)
npx jest              # Run all tests directly
npx jest --watch      # Watch mode
npx jest --coverage   # Coverage
```

## Test File Organization

**Location:**
- Separate directory: `tests/`
- One test file per source module, named after the source file with `.test.js` suffix
- `tests/index.test.js` tests `src/index.js`

**Naming:**
- Pattern: `tests/<moduleName>.test.js`
- Test block names are lowercase, specific to the function: `test('add', ...)` in `tests/index.test.js`

**Structure:**
```
tests/
└── index.test.js
```

## Test Structure

**Suite Organization:**
- No `describe` blocks; flat `test()` calls at top level (observed in `tests/index.test.js`)
- Multiple `expect` assertions per test for a single function:
```javascript
test('add', () => {
  expect(add(1, 2)).toBe(3);
  expect(add(-1, 1)).toBe(0);
});
```

**Patterns:**
- Setup: none (pure functions, no state)
- Teardown: none
- Assertion: `expect(...).toBe(...)` for exact value equality

**Prescriptive rule:** For non-trivial modules, group related tests with `describe('functionName', () => { test('case', ...) })`. Keep the flat style only for 1–3 trivial cases per function.

## Mocking

**Framework:** None in use. No `jest.mock`, no manual mocks.

**What to Mock:**
- I/O (fs, HTTP), the `agent()`/`phase()` workflow globals, time-dependent logic

**What NOT to Mock:**
- Pure math/utility functions in `src/index.js` — test them directly

## Fixtures and Factories

**Test Data:** Inline literals only (e.g., `add(1, 2)`). No fixture files.

**Location:** If fixtures are needed, place them in `tests/fixtures/` (directory not yet present).

## Coverage

**Requirements:** None enforced — no `coverageThreshold` config, no CI coverage gate.

**View Coverage:**
```bash
npx jest --coverage
```
Output lands in `coverage/` (not committed; add to `.gitignore` if generated).

## Test Types

**Unit Tests:**
- Current scope: pure-function unit tests (`tests/index.test.js`)

**Integration Tests:**
- None. The workflow in `image-to-3d-p2s-workflow.js` is agent-driven and not covered by Jest. If tests for workflow logic are added, they belong in `tests/` with the `agent`/`phase` globals mocked.

**E2E Tests:** Not used.

## Common Patterns

**Async Testing:**
Not yet used. If a function returns a Promise:
```javascript
test('async case', async () => {
  const result = await fn();
  expect(result).toBe(expected);
});
```

**Error Testing:**
Not yet used. Standard Jest pattern for throw assertions:
```javascript
test('throws on bad input', () => {
  expect(() => fn(badInput)).toThrow(DescriptiveMessage);
});
```

---

*Testing analysis: 2026-12-13*
