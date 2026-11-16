# Cross-browser WebKit capability register — audit every relevant feature, not “Safari hacks”

**Protocol for every item**: Inventory where used → verify relevant Safari version (Apple + MDN BCD) → feature detect / prototype check where possible → test actual behavior under device/context/permissions → supply accessible graceful fallback → performance check. A feature not mentioned in release notes is **not automatically unsupported**. Items below are audit prompts, not a blanket assertion of compatibility status.

| Family | Things to inventory, verify and test | Frequent latent regression |
|---|---|---|
| HTML base | viewport, doctype, character set, lang, dir, links/forms/buttons, native dialogs, popover, inert, details, template, iframe, media tags, responsive images | wrong semantics, focus, native UI differences |
| CSS layout | Flexbox, Grid, subgrid, grid lanes, fit-tolerance, gap, aspect-ratio, intrinsic sizes, `min-content`, `max-content`, `fit-content`, `minmax()`, `stretch` | auto min-size, percent height, overflow |
| CSS positioning | sticky/fixed/absolute, anchor positioning, z-index, stacking contexts, transforms and containing blocks | sticky under overflow, fixed within transformed ancestor |
| CSS viewport | vh/svh/lvh/dvh/vw, viewport-fit cover, safe-area inset, keyboard inset, viewport segments | tab bar occludes UI, landscape cutout, wrong keyboard offset |
| CSS media | orientation, hover/pointer, dynamic-range, prefers-color-scheme, prefers-contrast, prefers-reduced-motion, forced-colors, print | tap blocked, high-contrast inaccessible, false dark mode support |
| CSS typography | `@font-face`, WOFF2 subsets, variable font axis, font-synthesis, text-size-adjust, letter-spacing, hyphenation, text-wrap, line-clamp, bidi | text clipping, missing Persian glyphs, layout shift |
| CSS effects | border radius, box shadow, mask, -webkit-mask, clip-path, filter, backdrop-filter, blend modes, gradients, color-mix, P3/HDR, cross-fade | GPU/paint differences, dark icons disappear |
| CSS modern | custom properties, nesting, @layer, @scope, @container, :has, :is/:where, :focus-visible, :user-invalid, logical props, scroll timeline | legacy browser support gaps and selector invalidation cost |
| CSS animation | CSS transitions, Web Animations, scroll-driven animations, view transitions, interpolation, will-change, compositing | jank, event mismatch, reduced motion |
| DOM operations | querySelector, MutationObserver, ResizeObserver, IntersectionObserver, custom elements, shadow DOM, declarative shadow root | hydration timing, observer loop, event retargeting |
| JS language | dynamic import, ESM, import attributes, TLA, class fields, regex syntax, optional chaining, async/await, Intl, BigInt | parse failures, loader ordering, old-version bundling |
| JS platform | AbortController, structuredClone, Web Workers, Blob/File, URL, crypto, web streams, TextEncoder, fetch, PerformanceObserver | secure context, APIs partial and error handling |
| Event models | pointer/touch/wheel/click, passive, pointer capture, visualViewport events, pageshow, visibilitychange, pagehide | duplicate taps, blocked scroll, stale state after bfcache |
| Data and auth | cookie SameSite/HttpOnly/Secure, ITP, OAuth redirect/popup, Storage Access API, IndexedDB, localStorage, Cache Storage | cross-site login fails, eviction, private mode |
| Fetch + security | HTTPS, CORS/preflight, CSP, CORP/COOP/COEP, Permissions-Policy, iframe sandbox, postMessage, Referrer-Policy | blocked requests, token leak, insecure workaround |
| Files | input[type=file], accept/capture, HEIC/photo orientation, FileReader, Blob URLs, downloads, file name/mime, drag-drop | picker different, upload rejects, memory spikes |
| Native selectors | select/base-select, picker/select options, date/time, color, range, checkbox/radio, autofill, autocomplete, one-time-code | option styling, text contrast, locale mismatch |
| Media/video | autoplay, playsinline, .play() Promise, codec profile, HLS, MSE, EME, AirPlay, PiP, captions, seek/fullscreen | playback blocked, missing fallback, decode failure |
| Media/audio | Web Audio unlock, routing, AudioContext state, mic permission, interruptions | silence until gesture, resource leak |
| Real-time | getUserMedia, enumerateDevices, WebRTC, ICE, codec negotiation, screen sharing | permission/hardware/window policy mismatch |
| Graphics | Canvas2D, image decoding, colorspace, WebGL extensions and context loss, WebGPU, 3D model, SVG `<use>` | blank GPU canvas, enormous DPR allocation |
| Motion sensors | orientation, motion, geolocation and permissions, background limitations | no permission gesture / hardware unavailable |
| PWA | manifest, standalone display, SW scope/lifecycle, static routing, offline fallback, push/notifications, badges | installed app differs from browser tab |
| Device integrations | Share API, Clipboard API, WebAuthn/Passkeys, Payment Request/Apple Pay, Fullscreen | restricted transient activation or policy |
| Accessibility | keyboard, focus visible/return, VoiceOver, labels, ARIA, contrast, reduced motion, text scaling, target size | visual UI works but inaccessible |
| Localization | RTL/dir auto/bdi, number/date formatting, time zone, composition IME, copy/paste | mixed Persian/English direction corruption |
| Performance | LCP/INP/CLS instrumentation, JS long tasks, font swap, image load, filters, compositing, memory, power | synthetic scores good but iPhone janks |
| Runtime contexts | Mac Safari, iPhone Safari, iPad, private mode, Home Screen, WKWebView, in-app browser, Duo fold/split, real device vs simulator | passes WebKit automation not Apple Safari |

## Versioned feature flags explicitly relevant in late 2026

**Stable 27.0**: Safari MCP; ESM loader overhaul/TLA fixes; native customizable select; `<model>` across iOS/iPadOS/macOS; CSS `stretch`; Safari-side SW static routing; many rendering corrections.  
**Stable 27.1**: iPhone Duo viewport support; Device Posture/Viewport Segments only behind feature flags.  
**Stable 27.2**: select pseudo `::field-content`, UA control adjustments; grid lanes rename `flow-tolerance` → `fit-tolerance`; 20 fixes.  
**Beta 27.3**: opt-in Adaptive Dark Mode; **do not** require for production.  
**Safari 26.2**: Performance LCP + Event Timing support; do not blindly register observer types in 18.x without checking.

## Tests as capabilities, not assumptions

```js
const canBaseSelect = CSS.supports?.('appearance', 'base-select') ?? false;
const canBackdrop = (CSS.supports?.('backdrop-filter','blur(2px)') ||
                     CSS.supports?.('-webkit-backdrop-filter','blur(2px)')) ?? false;
const canShare = typeof navigator.share === 'function';
const canPersist = !!navigator.storage?.persist; // permission/returns still matter
const canGPU = !!navigator.gpu; // actual adapter/device may be unavailable
const canVideo = document.createElement('video').canPlayType('video/mp4');
const observerTypes = typeof PerformanceObserver !== 'undefined'
  ? (PerformanceObserver.supportedEntryTypes || []) : [];
```

CSS.supports validates syntax recognition, not perfect rendering; test actual UI. A successful API detection does not remove the need to handle rejected Promises.
