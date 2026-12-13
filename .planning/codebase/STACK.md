# Technology Stack

**Analysis Date:** 2026-12-13

## Languages

**Primary:**
- JavaScript (Node.js) [ES2024] - Core language throughout the codebase

## Runtime

**Environment:**
- Node.js - Runtime for executing the image-to-3D pipeline scripts

**Package Manager:**
- npm - Used for dependency management (package.json, package-lock.json)
- Lockfile: present (package-lock.json)

## Frameworks

**Testing:**
- Jest [30.5.2] - Test runner used (configured in package.json scripts.test)

**Build/Dev:**
- None detected - project uses plain Node.js without a build step

## Key Dependencies

**Critical:**
- anthropic [0.0.0] - Stub package present in dependencies; no actual Anthropic API integration detected
- jest [^30.5.2] - Test framework dependency

**Infrastructure:**
- None detected

## Configuration

**Environment:**
- package.json - Main configuration file with project metadata and scripts
- No .env files detected; no environment variable usage found in source

**Build:**
- No build configuration files detected (tsconfig, webpack, etc. - not present)

## Platform Requirements

**Development:**
- Node.js environment to run the image-to-3D pipeline scripts

**Production:**
- Output directory contains generated files (STL, 3MF, G-code, documentation) from the pipeline

---

*Stack analysis: 2026-12-13*