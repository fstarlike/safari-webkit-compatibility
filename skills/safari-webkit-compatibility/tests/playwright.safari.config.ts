/** Starter config. Requires npm i -D @playwright/test; npx playwright install webkit.
 * WebKit automation is NOT a real iPhone Safari test. */
import { defineConfig, devices } from '@playwright/test';

const baseURL = process.env.BASE_URL || 'http://127.0.0.1:3000';
export default defineConfig({
  testDir: __dirname,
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
  projects: [
    { name: 'webkit-iphone-375', use: { ...devices['iPhone 13'], browserName:'webkit', viewport:{width:375,height:667} } },
    { name: 'webkit-iphone-landscape', use: { ...devices['iPhone 13 landscape'], browserName:'webkit' } },
    { name: 'webkit-narrow-split', use: { ...devices['iPhone 13'], browserName:'webkit', viewport:{width:385,height:571} } },
    { name: 'webkit-ipad', use: { ...devices['iPad (gen 7)'], browserName:'webkit' } },
    { name: 'webkit-macos', use: { ...devices['Desktop Safari'], browserName:'webkit', viewport:{width:1280,height:800} } },
    { name: 'webkit-macos-dark-reduced', use: { ...devices['Desktop Safari'], browserName:'webkit', viewport:{width:1440,height:900}, colorScheme:'dark', reducedMotion:'reduce' } },
  ],
});
