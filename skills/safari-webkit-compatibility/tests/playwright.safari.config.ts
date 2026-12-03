/** Starter Playwright WebKit config (ESM + CJS compatible).
 * Setup: npm i -D @playwright/test && npx playwright install webkit
 * Run:   BASE_URL=http://127.0.0.1:3000 npx playwright test -c tests/playwright.safari.config.ts
 * Multi-route: ROUTES=/,/pricing,/login BASE_URL=http://127.0.0.1:3000 npx playwright test -c tests/playwright.safari.config.ts
 *
 * IMPORTANT: Playwright WebKit is a patched build, NOT real Apple iPhone/macOS Safari. */
import { defineConfig, devices, type PlaywrightTestProject } from '@playwright/test';

const baseURL = process.env.BASE_URL || 'http://127.0.0.1:3000';

function pickDevice(name: string, fallback: Record<string, unknown>) {
  return (devices as Record<string, Record<string, unknown>>)[name] ?? fallback;
}

const mobileBase = pickDevice('iPhone 13', {
  viewport: { width: 390, height: 844 },
  deviceScaleFactor: 3,
  isMobile: true,
  hasTouch: true,
});

const mobileLandscapeBase = pickDevice('iPhone 13 landscape', {
  viewport: { width: 844, height: 390 },
  deviceScaleFactor: 3,
  isMobile: true,
  hasTouch: true,
});

const tabletBase = pickDevice('iPad (gen 7)', {
  viewport: { width: 768, height: 1024 },
  deviceScaleFactor: 2,
  isMobile: true,
  hasTouch: true,
});

const desktopBase = pickDevice('Desktop Safari', {
  viewport: { width: 1440, height: 900 },
  deviceScaleFactor: 2,
  isMobile: false,
  hasTouch: false,
});

const projects: PlaywrightTestProject[] = [
  { name: 'webkit-narrow-320', use: { ...mobileBase, browserName: 'webkit', viewport: { width: 320, height: 640 } } },
  { name: 'webkit-iphone-375', use: { ...mobileBase, browserName: 'webkit', viewport: { width: 375, height: 667 } } },
  { name: 'webkit-iphone-390', use: { ...mobileBase, browserName: 'webkit', viewport: { width: 390, height: 844 } } },
  { name: 'webkit-iphone-landscape', use: { ...mobileLandscapeBase, browserName: 'webkit', viewport: { width: 844, height: 390 } } },
  { name: 'webkit-narrow-split', use: { ...mobileBase, browserName: 'webkit', viewport: { width: 385, height: 571 } } },
  { name: 'webkit-ipad-portrait', use: { ...tabletBase, browserName: 'webkit', viewport: { width: 768, height: 1024 } } },
  { name: 'webkit-ipad-landscape', use: { ...tabletBase, browserName: 'webkit', viewport: { width: 1024, height: 768 } } },
  { name: 'webkit-macos-compact', use: { ...desktopBase, browserName: 'webkit', viewport: { width: 1280, height: 800 } } },
  { name: 'webkit-macos-light', use: { ...desktopBase, browserName: 'webkit', viewport: { width: 1440, height: 900 }, colorScheme: 'light' } },
  { name: 'webkit-macos-dark-reduced', use: { ...desktopBase, browserName: 'webkit', viewport: { width: 1440, height: 900 }, colorScheme: 'dark', reducedMotion: 'reduce' } },
];

export default defineConfig({
  // Relative '.' works in both CommonJS and ESM ("type": "module") projects without __dirname errors.
  testDir: '.',
  testMatch: '**/*.smoke.spec.ts',
  timeout: 30_000,
  expect: { timeout: 10_000 },
  fullyParallel: true,
  retries: process.env.CI ? 1 : 0,
  reporter: [['list'], ['html', { open: 'never', outputFolder: 'playwright-report-safari' }]],
  use: {
    baseURL,
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },
  projects,
});
