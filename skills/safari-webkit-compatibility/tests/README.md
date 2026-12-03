# Playwright WebKit supplemental tests (NOT real Safari)

Setup in a Node project (supports both CommonJS and ESM `"type": "module"`):

```bash
npm i -D @playwright/test
npx playwright install webkit
```

Run against one or multiple routes after starting your development or production server:

```bash
BASE_URL=http://127.0.0.1:3000 npx playwright test -c tests/playwright.safari.config.ts
ROUTES=/,/pricing,/login BASE_URL=http://127.0.0.1:3000 npx playwright test -c tests/playwright.safari.config.ts
```

Coverage included in `playwright.safari.config.ts` (aligned with `templates/browser-targets.json`):
- Mobile portrait: `320×640`, `375×667`, `390×844`
- Mobile landscape & split pane: `844×390`, `385×571`
- Tablet: `768×1024` portrait, `1024×768` landscape
- Desktop: `1280×800`, `1440×900` light, and `1440×900` dark + `prefers-reduced-motion: reduce`

**Important**: Playwright's WebKit is a patched browser build. It does not test iOS Safari chrome, virtual keyboard, real Apple codec stack, bfcache across all OS states, push/camera/native integrations, or device thermals. Real iPhone + Mac Safari verification remains a separate release gate.

Also includes Python unit tests for the static auditor:

```bash
python3 -m unittest discover -s skills/safari-webkit-compatibility/tests -p 'test_*.py' -v
```
