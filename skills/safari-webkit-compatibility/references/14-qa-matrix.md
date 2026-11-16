# Exhaustive Safari regression & release test matrix

**Recording rule**: Every case must be PASS / FAIL / BLOCKED / NOT RUN / N/A **per environment** with evidence. Do not prefill PASS. Group A must pass on **real iPhone Safari and Mac Safari**, if making a verified full-compatibility claim. Group B applies when product feature exists. Prioritize actual user journeys, not random pages.

## A. Universal high-priority test cases

| ID | Scenario | Test steps / pass criteria |
|---|---|---|
| A01 | Cold load | hard navigate on clean storage; HTML, CSS, JS, fonts load; no fatal errors |
| A02 | Warm load | reload and bfcache back/forward; state/scroll correct; no duplicate subscriptions |
| A03 | Navigation | every primary route works, browser back/forward and opening new tabs |
| A04 | Network failures | offline/slow/timeout/403/404/500 fallback is readable and recoverable |
| A05 | Font | all localized glyphs, weights and line heights, fallback & swapping stable |
| A06 | Narrow portrait | 320/375/390 CSS px, no cut-off/hidden CTA/horizontal overflow |
| A07 | Wide phone landscape | safe areas both sides and bottom; keyboard / sticky work |
| A08 | Safari toolbar | show/hide tab bar, scroll top/bottom, dynamic units and backgrounds clean |
| A09 | Pinch/zoom | 200% and up when feasible; all content/control usable, no locked zoom |
| A10 | Text sizing | OS large-text and 200% text; buttons don't clip, content reflows |
| A11 | Focus & keyboard | focus input, keyboard shown/dismissed, CTA and error visible |
| A12 | Touch & click | every button/tap works once, no ghost/double taps, hover not required |
| A13 | Keyboard-only | Mac Tab/Shift+Tab/Enter/Space, visible focus, no trap |
| A14 | VoiceOver | labels, headings, landmarks, inputs, status, modals and focus readable |
| A15 | Dark mode | correct themes, UA controls legible, no invisible logo/text |
| A16 | Reduced motion | no essential info animation-only, motion reduced according to setting |
| A17 | Responsiveness | iPad split and compact Mac window; grid/flex collapse gracefully |
| A18 | Content | large paragraphs, long titles/URLs, emoji, RTL, price/dates, no overflow |
| A19 | Images | actual images load, srcset correct, no massive layout shift |
| A20 | Print/share | print if used, download/export/share if used and accessible |
| A21 | Security console | no CSP/CORS/mixed-content leaks or exposed secrets in logs |
| A22 | Performance | load, interaction and scroll reasonable on representative iPhone, no repeat crash |
| A23 | Lifecycle | app switch/background/resume, tabs refresh, essential state preserved |
| A24 | Private browsing | privacy mode does not hard-block essential flow |
| A25 | Accessibility status | invalid form errors/alerts/notifications announced without focus loss |

## B. Product-feature-specific cases

| ID | Applies when | Cases |
|---|---|---|
| B01 | Auth / SSO | first visit, existing account, expiration, logout, 2FA/passkey, redirect, popup blocked, subdomain, ITP |
| B02 | E-commerce | add/remove cart, prices, promo, payment, 3DS, return redirect, duplicate-submit, receipt |
| B03 | Forms | select/date/time, file uploads, camera gallery, paste, OTP/autofill, validation, large text |
| B04 | Modals/drawers | open, Escape, background lock, focus return, drawer overflow, nested scroll |
| B05 | Editor | IME, cut/paste, undo, selection, voice dictation, rich text, contenteditable |
| B06 | Autoplay videos | muted playsinline; visible; fallback poster; user-initiated sound; promise error |
| B07 | Streams | seek, live/HLS/DRM, captions, airplay/PiP, fullscreen orientation, network stalls |
| B08 | Canvas/WebGL/WebGPU | capability/fallback, context loss, memory pressure and GPU load |
| B09 | Map | geolocation permissions, pinch vs page scroll, pointer gestures, render fallback |
| B10 | PWA | installation, icon, startup, offline, version update, links, login, push, data integrity |
| B11 | Storage | quota exceeded, private browsing, ITP conditions, cache version mismatch |
| B12 | Embedded apps | iframe denied cookies, responsive height, secure postMessage, sandbox/permissions |
| B13 | WKWebView | native bridge, app lifecycle, cookies, navigation, file/media access, external URL |
| B14 | iPhone Duo | outer/inner views, split windows, ~382/385/669/951 widths and posture transition |
| B15 | 27.3 beta readiness | optional adaptive dark: symbols, gradients, blend-modes, canvas unaffected |
| B16 | RTL | Persian shaping, mixed LTR content, input direction, tabs, truncation, punctuation |
| B17 | Accessibility complex UI | drag alternatives, sortable list, date widgets, searchable selects |
| B18 | Consent & tracking | widgets without third-party cookies, consent blocking & denial |
| B19 | Localization | locale dates/numbers/timezones, multi-language content & input caret |
| B20 | Offline save | draft persistence, retry idempotency, server conflict/reconciliation |

## C. Test environments (replace example with actual supported devices)

| Device/runtime | Purpose | Status to record |
|---|---|---|
| iPhone actual Safari 27.2 | **mandatory** real iOS proof | device/OS/build, PASS/FAIL |
| Mac actual Safari 27.2 | **mandatory** real Mac proof | OS/build, PASS/FAIL |
| iPhone actual Safari 26.x | older audience branch | required if agreed |
| iPhone actual Safari 18.x | optional long-tail | if contractual |
| iPad Safari | tablet/split view | if audience |
| Home Screen web app | installed PWA differences | if feature |
| WKWebView | host-app behavior | if embedded |
| Private browsing | session/storage | on auth-dependent site |
| Playwright WebKit desktop/mobile | automation regression | **supplementary** |
| Safari Technology Preview 256 | future regressions | experimental only |
| Safari 27.3 beta | Adaptive Dark Mode readiness | beta only |

## D. Pass thresholds

- 0 open P0/P1 on critical journeys. Each P2 needs assessment/waiver, P3 can be planned.
- No horizontal overflow at target narrow widths unless intentionally scrollable region and clearly signaled.
- No invisible/focus-trapped required controls; no disabled zoom, no inaccessible essential content.
- No accidental duplicate purchase/submit caused by pointer event architecture.
- Functional fallbacks when APIs absent, activation denied, network blocked, permission denied.
- Performance compared with an explicit baseline; quantify if data exists; otherwise "not measured".
- Must disclose NOT RUN for missing real Safari device, don't label Playwright pass as real iPhone PASS.
