---
paths:
  - "**/*.ts"
  - "**/*.tsx"
  - "**/*.js"
  - "**/*.jsx"
  - "**/*.mjs"
  - "**/package.json"
---
# TypeScript / Node rules

- **Package manager**: the lockfile decides (`pnpm-lock.yaml` → pnpm, `yarn.lock` → yarn,
  `package-lock.json` → npm, `bun.lockb` → bun). Never mix.
- **Types**: `strict: true`; no `any` (use `unknown` + narrowing); no non-null `!` without a
  comment explaining why. Validate external input at boundaries (zod/valibot).
- **Quality gate**: `tsc --noEmit`, eslint, prettier, then unit tests (vitest/jest). Run the
  repo's scripts (`<pm> run lint|typecheck|test`) rather than ad-hoc commands.
- **Code**: prefer pure functions and explicit return types on exported APIs; async errors
  handled (no floating promises); no secrets in client bundles.
- **Deps**: justify new runtime dependencies; prefer devDependencies for tooling.
