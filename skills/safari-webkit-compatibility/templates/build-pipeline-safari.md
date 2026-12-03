# Build Pipeline Alignment for Safari & WebKit

Use this checklist to keep your bundler, TypeScript compiler, PostCSS/Tailwind pipeline, and PWA manifests aligned with `templates/browser-targets.json` without conflicting targets.

## 1. Browserslist (single source of truth)

Copy a profile from `templates/browserslistrc.safari` into `.browserslistrc` or `package.json`. Never add `not safari` or `not ios_saf`.

## 2. Vite (`vite.config.ts`)

Vite's default `esbuild` target does not always read `.browserslistrc` unless bridged (e.g. via `browserslist-to-esbuild`). Pin explicit JS and CSS targets when supporting Safari < 26:

```ts
import { defineConfig } from 'vite';

export default defineConfig({
  build: {
    // Match your Safari policy: e.g. 'safari18' for broad support, 'safari26' for modern-only
    target: ['es2022', 'safari18'],
    cssTarget: ['safari18'],
  },
});
```

## 3. TypeScript (`tsconfig.json`)

Ensure `compilerOptions.target` does not emit syntax newer than what your downstream bundler (Vite, SWC, Babel) transpiles for your minimum Safari version:

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "lib": ["ES2022", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "moduleResolution": "bundler"
  }
}
```

## 4. PostCSS / Tailwind CSS

- Tailwind v4 uses modern CSS (`@layer`, `color-mix()`, cascade layers, `:has()`, `dvh`/`svh`). Verify your minimum Safari target supports the emitted CSS or run Lightning CSS / PostCSS fallback plugins targeting your `.browserslistrc`.
- Prefer `min-h-dvh` / `min-h-svh` over `min-h-screen` (`100vh`) for full-height mobile layouts, and use `text-base md:text-sm` on `<input>`, `<select>`, and `<textarea>` controls to avoid iOS focus zoom.

## 5. Verification command

Run the static audit with your target Safari version to detect config mismatches automatically:

```bash
python3 skills/safari-webkit-compatibility/scripts/safari_static_audit.py . --target-safari 18.6 --format markdown
```
