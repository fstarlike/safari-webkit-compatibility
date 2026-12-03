/** Supplemental WebKit smoke suite (v2.0).
 * No app-specific selectors required. Extend with auth, checkout, media, and modal flows.
 * Configure multiple routes via ROUTES=/,/pricing,/login.
 * IMPORTANT: Green WebKit runs do NOT prove real iPhone/macOS Safari compatibility. */
import { test, expect } from '@playwright/test';

const routes = (process.env.ROUTES || '/')
  .split(',')
  .map((r) => r.trim())
  .filter(Boolean);

for (const route of routes) {
  test.describe(`WebKit smoke [${route}]`, () => {
    test('loads cleanly with no overflow, broken images, or zoom lock', async ({ page }, testInfo) => {
      const fatalErrors: string[] = [];
      const firstPartyFailures: string[] = [];
      const origin = new URL(testInfo.project.use.baseURL || 'http://127.0.0.1:3000').origin;

      page.on('pageerror', (e) => fatalErrors.push(e.message));
      page.on('requestfailed', (r) => {
        // Blocked third-party trackers can be normal under Safari ITP; fail only on first-party assets.
        try {
          if (new URL(r.url()).origin === origin) {
            firstPartyFailures.push(`${r.method()} ${r.url()}: ${r.failure()?.errorText}`);
          }
        } catch {
          /* ignore non-HTTP URLs */
        }
      });

      const response = await page.goto(route, { waitUntil: 'domcontentloaded' });
      expect(response, 'No server response').not.toBeNull();
      expect(response!.status(), `HTTP error on ${route}`).toBeLessThan(400);

      await page.locator('body').waitFor({ state: 'visible' });
      await page.evaluate(() => document.fonts?.ready);
      await page.waitForLoadState('load').catch(() => {});

      const measure = await page.evaluate(() => {
        const doc = document.documentElement;
        const viewportMeta = document.querySelector('meta[name="viewport"]')?.getAttribute('content') || '';
        const zoomRestricted = /user-scalable\s*=\s*(?:no|0)|maximum-scale\s*=\s*1(?:\.0)?(?:\b|$)/i.test(viewportMeta);

        const brokenImages = [...document.images]
          .filter((img) => img.complete && img.naturalWidth === 0)
          .map((img) => img.currentSrc || img.src);

        const smallMobileInputs = [...document.querySelectorAll('input, select, textarea')]
          .filter((el) => {
            const input = el as HTMLInputElement;
            if (input.type === 'hidden' || input.type === 'checkbox' || input.type === 'radio') return false;
            const r = el.getBoundingClientRect();
            if (r.width === 0 || r.height === 0) return false;
            return parseFloat(getComputedStyle(el).fontSize) < 16;
          })
          .map((el) => ({
            tag: el.tagName.toLowerCase(),
            name: el.getAttribute('name') || el.id || null,
            fontSizePx: parseFloat(getComputedStyle(el).fontSize),
          }));

        return {
          vw: doc.clientWidth,
          pageWidth: doc.scrollWidth,
          title: document.title,
          viewportMeta,
          zoomRestricted,
          interactiveCount: document.querySelectorAll('a[href],button,input,select,textarea').length,
          brokenImages,
          smallMobileInputs,
        };
      });

      await testInfo.attach('webkit-measurements.json', {
        body: JSON.stringify({ route, ...measure, fatalErrors, firstPartyFailures }, null, 2),
        contentType: 'application/json',
      });

      expect(measure.pageWidth, 'Unexpected document horizontal overflow').toBeLessThanOrEqual(measure.vw + 2);
      expect(measure.zoomRestricted, 'Viewport meta disables pinch-zoom').toBe(false);
      expect(measure.brokenImages, 'Broken images detected').toEqual([]);
      expect(fatalErrors, 'Unhandled JavaScript errors').toEqual([]);
      expect(firstPartyFailures, 'First-party network failures').toEqual([]);
    });

    test('keyboard focus reaches primary interactive element', async ({ page }) => {
      await page.goto(route, { waitUntil: 'domcontentloaded' });
      const first = page
        .locator('a[href],button:not([disabled]),input:not([disabled]):not([type="hidden"]),select:not([disabled]),textarea:not([disabled])')
        .first();
      if (!(await first.count())) {
        test.skip(true, 'No interactive controls found on route');
        return;
      }
      await first.focus();
      await expect(first).toBeFocused();
    });

    test('narrow resize and reload remain stable without errors', async ({ page }) => {
      const errors: string[] = [];
      page.on('pageerror', (e) => errors.push(e.message));
      await page.goto(route, { waitUntil: 'domcontentloaded' });
      await page.setViewportSize({ width: 320, height: 640 });
      await page.waitForTimeout(100);
      const metrics = await page.evaluate(() => ({
        w: document.documentElement.clientWidth,
        s: document.documentElement.scrollWidth,
      }));
      expect(metrics.s, 'Horizontal overflow at 320px width').toBeLessThanOrEqual(metrics.w + 2);
      await page.reload({ waitUntil: 'domcontentloaded' });
      await page.locator('body').waitFor({ state: 'visible' });
      expect(errors, 'Errors during narrow resize/reload').toEqual([]);
    });
  });
}
