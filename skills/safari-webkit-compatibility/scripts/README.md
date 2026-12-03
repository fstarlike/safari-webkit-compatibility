# Executable helpers (v2.0)

## 1. Offline static code & build-config scanner

```bash
python3 -I scripts/safari_static_audit.py /path/to/site --target-safari 27.2 --json /tmp/safari-risk.json
python3 -I scripts/safari_static_audit.py /path/to/site --format markdown --out /tmp/safari-risk.md
python3 -I scripts/safari_static_audit.py /path/to/site --format sarif --out /tmp/safari-risk.sarif --fail-on high
```

- Uses Python 3.10+ stdlib only; zero network requests and zero project mutations.
- Scans HTML, JSX/TSX, Vue, Svelte, Astro, PHP, CSS/SCSS/Less, JS/TS, Tailwind height/input utilities, multiline HTML/JSX tags, and build configs (`package.json`, `.browserslistrc`, `tsconfig.json`, `vite.config.*`, `manifest.*`).
- Recognizes progressive enhancement (`100vh` paired with `100svh`/`100dvh`) to avoid false positives, and supports reviewed inline suppressions (`/* safari-audit-ignore: S003 */` or `// safari-audit-ignore: S006`).
- Risk flags are **not confirmed bugs**. Report excludes source snippets by default; pass `--show-snippets` only when safe.
- Unit tests: `python3 -m unittest discover -s tests -p 'test_*.py'`.

## 2. Real Safari Web Inspector runtime probe

Open a page you own in Safari Web Inspector Console (or evaluate via Safari MCP), paste `scripts/safari_runtime_probe.js`, and run. It logs `window.__safariProbeResult` with:
- Synthesized `warnings[]` summary
- Computed safe-area insets (`top`/`right`/`bottom`/`left`), viewport meta parsing, and `visualViewport`
- Overflowing elements, `position: sticky` overflow blockers, `<16px` mobile form controls, `<44×44` touch targets, autoplay `<video>` checks, broken images, and above-the-fold lazy images
- Safari 26–27 CSS/JS capabilities, media codec support, `color-scheme`, and navigation timings

Zero network calls and zero cookies/form values/PII collected. Output is **diagnostic only** and does not replace real iPhone + Mac Safari QA.

## 3. Offline Safari feature support checker (`check_mdn_bcd.mjs`)

Works out of the box using a built-in curated Safari 15–27 register, and automatically upgrades to the full MDN dataset when `@mdn/browser-compat-data` is installed locally (`npm install --no-save @mdn/browser-compat-data`). Zero automatic network requests.

```bash
node scripts/check_mdn_bcd.mjs --target 18.6 --format table css.properties.appearance.base-select api.VisualViewport
node scripts/check_mdn_bcd.mjs --search tolerance
node scripts/check_mdn_bcd.mjs --target 26.6 --strict css.properties.fit-tolerance
```

## 4. Skill self-validator (`validate_skill.py`)

```bash
python3 scripts/validate_skill.py
```

Verifies manifest JSON, YAML frontmatter, version alignment, internal markdown links, Python/Node syntax, unit tests, and zero false positives on `examples/`.
