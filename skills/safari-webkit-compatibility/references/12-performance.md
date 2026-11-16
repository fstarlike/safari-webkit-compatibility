# Safari-specific web performance, Core Web Vitals, memory, energy

## Measurement principles

- Prioritize **real user experience** on mobile Safari: startup, responsiveness, rendering, scroll jank, keyboard, input latency, animation and memory-pressure reloads. Capture baseline vs change on the **same** device/network/build to reduce noise; label cold/warm cache.
- Use Core Web Vitals: **LCP** good ≤2.5s at p75, **INP** good ≤200ms, **CLS** good ≤0.1 (standard CWV thresholds), segmented by mobile/desktop/browser/network; sample size and attribution matter. Safari **26.2** added LCP and Event Timing API support used for INP measurement; on older Safari, metrics or RUM reporting might be incomplete. Do not assume `PerformanceObserver` emits every entry on every version.
- Safari Web Inspector Timelines/Network, JavaScript profiles, Layout & Rendering and memory tools are more authoritative for Apple engine behavior than Chrome Lighthouse alone. Safari MCP gives access to navigation/resource timings and DOM/network state, not full native device thermals. For RUM use sampled performance observers with capability check and privacy-conscious analytics.

## Resource priorities

- LCP: compress and right-size hero image; correct format/srcset/sizes; set dimensions, preload only actual LCP candidate; eliminate render-blocking scripts/css and server TTFB. Don't lazy-load above-fold LCP elements.
- Ship only required JS; code split, tree-shake, defer noncritical scripts, no heavy synchronous hydration. Avoid giant hydration JSON and repeated layout passes. Measure JS parse/execute particularly on older iPhones.
- Fonts: WOFF2 subset carefully with language coverage, unicode ranges and fallback, avoid 10+ redundant styles, choose stable font-display strategy; prevent layout shift caused by font metric mismatch.
- Third-party: defer trackers/chat/widgets, lazy-load embeds, evaluate cost in RUM; content blockers and ITP can make them unavailable, so site must work without them.
- Media: lazy-load background video or use poster; responsive sources; pause invisible decorative video; prefer short compressed clips to giant unoptimized GIFs; test actual decode+battery and user-motion settings.

## CSS, rendering and GPU

- Limit expansive `backdrop-filter:blur`, `filter:blur`, `mix-blend-mode`, box shadows, full-page SVG filters, transparent stacking layers, infinite parallax; they trigger expensive repaints/compositing and memory. Safari 27 fixed an extreme blur slowdown but not all expensive designs.
- Animate transform/opacity if suitable, but only promote layers when profiler shows benefit. Too many GPU textures/layers and `will-change` rules degrade low-memory iPhones.
- Virtualize giant tables/lists with accessibility-preserving flow; avoid recalc from broad `:has()` selectors and layout thrash. Use `content-visibility` with care; test focus navigation and Safari/VoiceOver.
- For scroll handler use passive listener + rAF scheduling, cache measurements, avoid read/write oscillation. Offload heavy computation to worker where appropriate, ensure fallback for worker failure.
- Canvas/WebGL: cap DPR backing-store resolution and image decode sizes; tear down unused contexts, handle context loss, test memory/thermal throttling; only use WebGPU where hardware and context support confirmed.

## Backgrounding and networking

- iOS tabs can be backgrounded/suspended/discarded. Avoid assuming active intervals, websocket persistence or reliable background work; reconnect and resync state on visibility/pageshow.
- Service worker cache size and IndexedDB quotas are finite and eviction-prone; measure offline recovery. Don't prefetch hundreds of large media files indiscriminately.
- Safari HTTP caching, content hashing, compression brotli/gzip, CDN cache-control, TLS/HTTP/2+ connection setup, CORS preflight and preload mistakes can dominate loading.
- Navigation bfcache helps speed; avoid unnecessary `unload` listeners or broken restoration; test actual `pageshow.persisted`.

## Suggested performance budget (starting point, revise against user requirements)

| Category | Practical target / gate | Evidence |
|---|---|---|
| LCP | p75 ≤2.5s on representative mobile Safari | RUM where supported; field/perf trace |
| INP | p75 ≤200ms | Safari 26.2+ Event Timing; synthetic interaction trace elsewhere |
| CLS | p75 ≤0.1 | actual layout shifts & report |
| JS boot | avoid long blocking tasks; set project-specific budget | Safari JS profiler + CPU samples |
| Responsiveness | no dropped frames during routine scroll/menus; allow reduced motion | on-device recording and Timelines |
| Memory | no repeated reload/OOM after representative session | repeated iPhone session + profiler |
| Media | no 4K decode where rendered 300px; no autoplay sound | actual media info + network |

## Procedure

1. Baseline: record device/version and repeat cold/warm page load ≥3 times; report median/variance, not anecdotal single number.
2. Inspect waterfall, main-thread JS, layout/paint, images/fonts, scroll interactions, memory and network. Safari 26.2+ can expose LCP/Event Timing; handle partial support.
3. Fix largest user-affecting bottleneck; measure again under same conditions. Avoid "optimization" that hides content or breaks VoiceOver.
4. Record before/after figures with evidence; if real Safari not accessible, report only synthetic WebKit numbers and mark device performance NOT VERIFIED.

Sources: https://webkit.org/blog/17640/webkit-features-for-safari-26-2/ ; https://web.dev/articles/optimize-inp ; https://web.dev/articles/vitals/ ; https://webkit.org/blog/18325/webkit-features-for-safari-27-0/
