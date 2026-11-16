# Playwright supplemental tests (NOT real Safari)

Setup in a Node project: `npm i -D @playwright/test` then `npx playwright install webkit`.

Run: `BASE_URL=http://127.0.0.1:3000 npx playwright test -c tests/playwright.safari.config.ts` after starting your development or production server. Paths assume you copy the `tests/` folder to your project root (or adjust `testDir`).

**Important**: Playwright's WebKit is a patched browser build. This does not test Safari iOS chrome, virtual keyboard, real Safari codec stack, bfcache in every environment, push/camera/native integrations or thermals. Real Safari verification is a separate release gate.

Customize to your application: add tests for routes, forms, auth, file upload, payment, PWA, RTL, modal keyboard, voiceover manual review and performance. Screenshots/traces can include personal data: don't share without authorization. Device names in Playwright's registry may differ by installed Playwright version; if the config reports an unknown device profile, replace with a known `devices` entry and record replacement.
