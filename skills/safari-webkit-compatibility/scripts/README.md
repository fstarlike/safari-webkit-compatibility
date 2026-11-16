# Executable helpers

## Offline heuristic source scanner

`python3 scripts/safari_static_audit.py . --json /tmp/safari-risk.json`

- Uses Python stdlib only, scans source-ish extensions and skips generated/vendor folders by default.
- Risk flags are **not confirmed bugs**. Multiline HTML, generated CSS, CSS-in-JS, templating and AST semantics may be missed. It doesn't run Safari.
- Report excludes source snippets by default for privacy. `--show-snippets` opts into excerpts (might expose confidential code). No network or file changes except the specified JSON report.
- Optional unit tests: `python3 -m unittest discover -s tests -p 'test_*.py'`.

## Real Safari Web Inspector runtime probe

Open the page you own in Safari Web Inspector Console, paste contents of `scripts/safari_runtime_probe.js` and run. It logs `window.__safariProbeResult` with viewport, feature support, potential overflowing elements, media MIME flags and navigation timing. It does **not** read cookies/forms or make network calls. Avoid putting copied logs from authenticated/PII pages in public issue trackers; UA still provides device context.

Output is **diagnostic only**: a function existing doesn't mean it can successfully run; CSS.supports does not prove correct rendering; screen-size emulation doesn't model iPhone browser UI. Check real device behavior.

## MDN Browser Compat Data (optional)

`npm install --no-save @mdn/browser-compat-data` then

`node scripts/check_mdn_bcd.mjs css.properties.backdrop-filter api.VisualViewport`

A feature's exact BCD key can change; inspect the package for the appropriate path. Keep the npm package current. Version metadata is not verification of a browser behavior. See `references/17-sources.md` for Apple release notes.
