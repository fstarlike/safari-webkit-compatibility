# Safari developer tooling, MCP, Web Inspector, Playwright, Xcode

## Evidence ladder, from fastest to strongest

1. **Source analysis**: catches known anti-patterns, no runtime evidence.
2. **Playwright WebKit emulation**: catches many functional/visual regressions but its patched WebKit build and browser integrations are **not branded Apple Safari**. Platform codecs/APIs vary; Linux WebKit especially is not a valid iPhone video/OS integration test.
3. **macOS Safari 27.2 Web Inspector / Safari MCP**: genuine Safari desktop behavior; viewport resizing still ≠ iPhone browser UI/keyboard.
4. **Xcode iOS simulator**: useful OS UI and Safari behavior under simulator; hardware, camera, GPU, thermals and certain entitlements differ.
5. **Physical iPhone Safari**: necessary to make a credible final iPhone compatibility claim. Additional WKWebView / Home Screen app run if product uses it.

Playwright official: https://playwright.dev/docs/browsers (WebKit != Safari); https://playwright.dev/docs/emulation

## Safari MCP — released Safari 27.0

Apple WebKit documents Safari's built-in MCP server on supported macOS Safari 27. Enable Safari > Settings > Advanced > **Show features for web developers**; then Safari > Settings > Developer > **Allow remote automation and external agents**. Commands below run locally and are **optional**. Do not run them unprompted on someone else's Mac.

```bash
# Claude Code, macOS, Apple-provided safaridriver
claude mcp add safari-mcp -- "/usr/bin/safaridriver" --mcp
# Codex CLI, macOS
codex mcp add safari-mcp -- "/usr/bin/safaridriver" --mcp
```

Other MCP clients config:

```json
{
  "mcpServers": {
    "safari-mcp": {
      "command": "/usr/bin/safaridriver",
      "args": ["--mcp"]
    }
  }
}
```

Official: https://webkit.org/blog/18136/introducing-the-safari-mcp-server-for-web-developers/ ; https://webkit.org/blog/18325/webkit-features-for-safari-27-0/

Safari MCP supports: open/navigate tabs; DOM/page content; console; network listings and request detail; JavaScript evaluation; click/type/scroll/key press; screenshots; CSS media emulation and viewport sizes. Limitations: MCP API coverage isn't the full native Web Inspector or simulator; respect user privacy and host authorization.

## Safari Web Inspector workflow

1. On Mac, Safari Settings > Advanced > show developer features; enable development menu/remote inspect as appropriate.
2. For real iPhone, enable Web Inspector under iPhone Settings > Apps > Safari > Advanced (path may depend on OS). Trust/connect device to Mac; inspect the correct tab or embedded WebView (app may have to opt into inspection).
3. Inspect Console errors, Resources/Network (initiator, headers, cookies, CSP, MIME, 3xx), computed CSS & box model, Timelines layout/paint/JS, storage and service worker where available.
4. Log actual `location.href`, viewport dimensions, visualViewport, browser build, screenshot. Compare before/after on identical device state.
5. Profile critical touch/scroll with actual toolbar/keyboard state; do not trust only desktop responsive-design mode.

## Playwright WebKit smoke tests

Templates: `tests/playwright.safari.config.ts`, `tests/safari.smoke.spec.ts`. These are **project starters**, not executable out of the box without Node, `@playwright/test` and your `BASE_URL`. `npx playwright install webkit` installs Playwright WebKit, not Apple's Safari application.

```bash
npm i -D @playwright/test
npx playwright install webkit
BASE_URL=http://localhost:3000 npx playwright test -c tests/playwright.safari.config.ts
```

Run WebKit mobile emulation across several viewports and desktop; check navigation, expected selectors, console/pageerrors, failed network loads, horizontal overflow, keyboard/focus, stable forms, screenshots, reduced motion and color schemes. For actual Safari use macOS Safari MCP / Apple WebDriver or manual tests, **then** real iPhone.

## WebDriver

On macOS `safaridriver` supports WebDriver for Safari under appropriate Develop/automation settings, and Safari 27 provides MCP mode. Do not assume `safaridriver --mcp` works on Linux/Windows or on older macOS Safari. Selenium SafariDriver uses **real desktop Safari**, but not iOS Safari. Preserve security gates around remote automation.

## Diagnostic commands

```bash
python3 scripts/safari_static_audit.py . --json safari-static-report.json
# node projects: use existing lint/test/build commands.
# compare computed styles and performance in real Safari MCP if available.
```

Expected output sections: version/device evidence; reproduction; source path+line; suspected root cause; fix; code tests; real-device tests; screenshots; unresolved caveats.
