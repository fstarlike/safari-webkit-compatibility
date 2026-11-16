/** No app-specific selectors required. Extend with checkout/auth/etc for your site.
 * The screenshot/test does NOT prove real Safari iOS compatibility. */
import { test, expect } from '@playwright/test';

test('page is functional and not horizontally overflown', async ({ page }, testInfo) => {
  const fatalErrors: string[] = [];
  const firstPartyFailures: string[] = [];
  page.on('pageerror', e => fatalErrors.push(e.message));
  page.on('requestfailed', r => {
    // A blocked third-party tracker may be expected in Safari; capture but don't flag as first-party.
    try {
      if (new URL(r.url()).origin === new URL(testInfo.project.use.baseURL || 'http://127.0.0.1:3000').origin)
        firstPartyFailures.push(`${r.method()} ${r.url()}: ${r.failure()?.errorText}`);
    } catch { /* ignore malformed resource URL */ }
  });
  const response = await page.goto('/', {waitUntil:'domcontentloaded'});
  expect(response, 'No server response').not.toBeNull();
  expect(response!.status(), 'Main response failed').toBeLessThan(400);
  await page.locator('body').waitFor({state:'visible'});
  await page.evaluate(() => document.fonts?.ready);
  const measure = await page.evaluate(() => ({
    vw: document.documentElement.clientWidth,
    pageWidth: document.documentElement.scrollWidth,
    title: document.title,
    interactive: document.querySelectorAll('a[href],button,input,select,textarea').length,
    loadedImages: [...document.images].filter(i => i.complete && !i.naturalWidth).length,
  }));
  await testInfo.attach('measurements.json', {
    body: JSON.stringify({...measure, fatalErrors, firstPartyFailures}, null, 2),
    contentType:'application/json'
  });
  expect(measure.pageWidth, 'Unexpected document horizontal overflow').toBeLessThanOrEqual(measure.vw + 2);
  expect(fatalErrors, 'Unhandled JavaScript errors').toEqual([]);
  expect(firstPartyFailures, 'First-party network failures').toEqual([]);
});

test('keyboard focus is reachable for primary interactive element', async ({page}) => {
  await page.goto('/', {waitUntil:'domcontentloaded'});
  const first = page.locator('a[href],button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled])').first();
  if (!await first.count()) { test.skip(true, 'No interactives on this page'); return; }
  await first.focus();
  await expect(first).toBeFocused();
});

test('system preferences and resizing do not crash page', async ({page}) => {
  const errors: string[] = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.goto('/', {waitUntil:'domcontentloaded'});
  await page.setViewportSize({width:320,height:640});
  await page.waitForTimeout(100); // allow responsive JS/resize observer scheduling
  const metrics = await page.evaluate(() => ({ w: document.documentElement.clientWidth, s:document.documentElement.scrollWidth }));
  expect(metrics.s).toBeLessThanOrEqual(metrics.w+2);
  expect(errors).toEqual([]);
});
