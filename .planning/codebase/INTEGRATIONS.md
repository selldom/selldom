# External Integrations

**Analysis Date:** 2026-12-13

## APIs & External Services

No external APIs or third-party services detected in the codebase.

The `anthropic` dependency (^0.0.0) is a stub package with no actual API integration or SDK usage. No `import anthropic` or `require('anthropic')` calls found in source files.

## Data Storage

**Databases:**
- None detected - no database clients, ORMs, or connection strings present

**File Storage:**
- Local filesystem only - output/ directory contains generated files (STL, 3MF, G-code, documentation, config)
- No cloud storage services (S3, GCS, Azure Blob) detected

**Caching:**
- None detected

## Authentication & Identity

**Auth Provider:**
- Custom / None - No authentication implementation, providers, or token handling found in the codebase

## Monitoring & Observability

**Error Tracking:**
- None detected

**Logs:**
- Console output via the pipeline phases (preprocess → convert → optimize → generate → postprocess); no structured logging framework configured

## CI/CD & Deployment

**Hosting:**
- None detected - this is a local CLI/pipeline script, not a deployed web service

**CI Pipeline:**
- Jest test runner configured (npm test); no CI pipeline configuration detected

## Environment Configuration

**Required env vars:**
- None detected - no .env files or process.env references found

**Secrets location:**
- Not applicable - no secrets or credentials in the codebase

## Webhooks & Callbacks

**Incoming:**
- None detected

**Outgoing:**
- None detected

---

*Integration audit: 2026-12-13*