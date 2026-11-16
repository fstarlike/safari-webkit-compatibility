# Safari symptom → diagnosis → safe fix playbook

## Triage decision tree

**1. Blank page or JS crash** → Safari console first; failed script MIME/chunk fetch, unsupported syntax on older version, ESM ordering, hydration/SSR, CSP, stale SW. Fix build target/chunk delivery/caches/root error, not CSS. Test latest stable + required old target.

**2. Page shifts or bottom action hidden** → compare `document.documentElement.clientHeight`, `window.innerHeight`, `visualViewport`, `100vh/svh/dvh`, safe area and keyboard; check fixed ancestor transforms and nested overflow. Prefer fluid in-flow layout, measured footer, safe-area padding, and scroll into view; no global overflow-hidden hack.

**3. Horizontal scroll at 375px** → identify offender by element bounding boxes; check grid/flex auto min-size, `100vw`, fixed width children, SVG/images, long URL, translations, negative margins. `min-width:0`, responsive `max-inline-size`, and line breaking. Don't just set `body{overflow-x:hidden}`.

**4. Touch doesn't activate, works with mouse** → `:hover` dependent UI, overlap/pointer-events hit layer, pointercancel, duplicate click/touch action, gesture preventDefault, iframe origin. Replace with semantic buttons and pointer events; preserve scrolling.

**5. Form input zooms or bottom fixed covers keyboard** → inspect control font and focus, OS zoom, VisualViewport; use legible inputs and flow layout; no maximum-scale.

**6. Sticky header flickers/disappears** → overflow ancestor/containing block, transform/will-change/filter, huge backdrop blur, scroll rubberband; isolate minimal CSS, compare 27.2 and older supported versions, measure before workaround.

**7. Fonts glyphs/bold/lineclamp wrong** → font-face weight/range, missing Persian subset, font swap, variable axes, line metrics, WebKit truncation; verify exact file loaded and computed style, not CSS reset.

**8. Glass blur/mask absent** → check `backdrop-filter` vs `-webkit-backdrop-filter`/`mask` prefix and `@supports`, stacking contexts, backdrop availability, GPU cost; simple opaque fallback preserves contrast.

**9. Muted hero video static or sound blocked** → autoplay policy / `muted`/`playsinline`/visibility/canPlayType/network Range, `.play()` rejection. Add poster fallback and user Play for audible media; don't hack activation.

**10. OAuth or iframe logged out** → ITP blocks third-party cookie; check SameSite/Secure/HttpOnly/hostnames/CNAME/redirect/Storage Access. Redesign first-party or permission-mediated access. Never bypass privacy with tracking workarounds.

**11. Service worker loads old JS/white page** → stale cache, chunk hash mismatch, rollout ordering; clear in controlled environment, inspect SW lifecycle, implement safe versioned cache and update strategy, test offline.

**12. PWA vs Safari inconsistencies** → standalone display mode, app scope/deep links, iOS push Home Screen requirements, data storage counters, status-bar-safe-area and native app lifecycle. Run installed Home Screen app separately.

**13. App freezes on long page** → full-screen filters/blur, compositing layers, huge images or canvas backing store, large DOM, broad `:has()` with frequent mutations, JS long tasks, memory pressure. Profile Web Inspector + actual older iPhone, reduce layers/image sizes and DOM work.

**14. Dark logo invisible in Safari 27.3 beta** → Adaptive Dark Mode opt-in transforms UI but may not transform canvas and effects. Implement true light/dark with accurate `color-scheme`, theme-sensitive icons, test both. Do not mark beta behavior as production regression for 27.2.

**15. Feature works in Playwright but not actual Safari** → patched WebKit differs from branded Safari, platform/OS media codec, permission, toolbar, keyboard and hardware. Prioritize real device test; record environment. Never change user agent to “force compatibility”.

## Minimal root-cause investigation template

- Build reproducible test page isolating suspect CSS/API.
- Capture actual browser build, device context, expected/actual evidence.
- Validate intended spec behavior via sources; compare WebKit 27.2 vs older target and Chromium/Firefox.
- Develop smallest standards-based patch with fallback and regression test.
- Verify functional + accessibility + performance on actual target.
- Record bugs not fixed upstream, and work around only if reproduction justifies it.
