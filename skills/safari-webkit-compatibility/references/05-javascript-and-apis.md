# JavaScript execution, Web APIs, modules, activation, and lifecycle

## Standards-first feature detection

- Never use `navigator.userAgent.includes('Safari')` to decide feature availability. It misses altered UA strings, third-party shells, WKWebViews, new devices, feature flags, and hardware constraints. Test capabilities and the result of actual operation.
- For CSS use `CSS.supports('property','value')`. For JS `typeof window.IntersectionObserver === 'function'`, `'share' in navigator`, `'visualViewport' in window`, `'clipboard' in navigator`, `HTMLVideoElement.prototype.canPlayType` or WebGPU adapter request. An exposed API can still reject due to permission/policy/activation: handle rejections.
- Check `window.isSecureContext`, Permissions Policy, iframe origin and permission entitlements for security-gated APIs. Use no arbitrary promise timeout assumptions.

```js
async function copyTextFromClick(text) {
  if (navigator.clipboard?.writeText && isSecureContext) {
    try { await navigator.clipboard.writeText(text); return true; }
    catch (error) { /* permissions or gesture may deny; provide manual select/copy */ }
  }
  return false;
}
```

## User activation

- Safari and other browsers restrict autoplay-with-sound, popup opening, clipboard, full-screen, share, some file pickers and permissions to user activation. Run the privileged operation **directly in the trusted click/keypress handler**; avoid pre-action `await fetch(...)` which may consume transient activation. Test failure paths and retry UI. Some restrictions vary by version and iframe.
- `video.play()` is asynchronous and may reject `NotAllowedError` or `NotSupportedError`. Never assume a video started because `.play()` was called.
- `window.open` blocked unless user-initiated; use normal anchor navigation when possible. Do not use hidden iframe/popup hacks for sign-in flows.
- For custom buttons ensure keyboard and VoiceOver activation dispatch works, not only touch pointerdown.

## Modules, language syntax and bundles

- Safari 27.0 rewrote ESM module loader, addressing spec compliance around execution ordering/top-level await. For older versions confirm bundler target/transpilation, dynamic imports, import assertions/attributes, modulepreload, Worker modules, Promise APIs and fallback behavior. Do **not** rewrite all top-level awaits as a universal Safari fix; repro first.
- Dynamic imports chunk MIME must be JavaScript; correct HTTP status, CORS, cache and Content-Type; stale service-worker chunks or CDN rewrites can cause Safari-only module failures.
- `type="module"` implies deferred behavior; don't mix duplicate `nomodule` polyfill and modern bundle causing double execution. Verify dependencies do not ship untranspiled experimental syntax incompatible with policy.
- JS compatibility includes syntax (cannot be polyfilled after parse error) AND APIs (can sometimes be polyfilled). Guard `?.`, class fields, regex syntax, `structuredClone`, `Array.at` etc based on **real targets** and support tables; no blanket shims without evidence.
- Service worker scripts run in a different environment; `window` and DOM absent. Avoid relying on unsupported streaming/requests paths without fallback.

## Events and state timing

- Prefer Pointer Events with click for activation; treat `pointerdown` vs `touchstart` vs `click` carefully or double fire can occur. Avoid dual handlers for same action without deduplication/gesture ownership. `event.isTrusted` is not a security mechanism.
- `wheel` exists on Mac trackpads/mouse; touch action differs on iOS. Avoid `preventDefault` on passive listeners; use `{passive:true}` for non-blocking touch listeners and `{passive:false}` only where a real interaction needs it and performance justified.
- Resize and scroll events: throttle updates with requestAnimationFrame; avoid layout reads after writes on every scroll. Clean up ResizeObserver/IntersectionObserver and listeners on component unmount.
- `requestAnimationFrame` and timers can be throttled or paused in background tabs. Never use wall-clock increments from timer callbacks as source of truth; compare `performance.now()` or Date as appropriate and resync after `visibilitychange`.
- `pagehide`/`pageshow` often more suitable than unload for bfcache-aware pages. `beforeunload` is unreliable for mobile app suspension; persist drafts incrementally when necessary. Idempotent subscription setup avoids duplicate handlers after bfcache restoration.
- History and back navigation: verify `popstate`, `pageshow` with `event.persisted`, scroll restoration, SPA route state and focus transfer.

## Networking and storage API caveats

- `fetch` with `credentials` correct, `SameSite` cookie policy, CORS response headers and preflight; check browser DevTools network failure reason. A network request can be denied by ITP or CSP even though identical URL works in Chrome.
- Handle `AbortError`, offline, network change, retries with backoff for idempotent operations, 401 refresh flow, and user-visible errors; avoid infinite auth redirect loops.
- Test URL.createObjectURL/revoke lifecycle, Blob downloads, `download` attribute cross-origin restrictions and Files app behavior. File system APIs vary; capability-test and offer input/download fallback.
- `localStorage`/IndexedDB are not permanent databases or guaranteed available. Handle quota/transaction failures and storage eviction; no secrets in client storage.
- Direct Clipboard, Share, Notifications, WebAuthn / passkeys and Web Payment are permission/origin/version/device-context dependent. Do capability AND real operation test with error messaging.

## Typical Safari root-cause diagnosis

1. JS syntax error before startup? Check emitted bundle + Safari Console + actual target version.
2. Promise rejection unhandled? Wrap API calls, inspect error.name, confirm secure context/gesture/policy.
3. UI state stale after back? bfcache restoration + service worker updates + hydration mismatch.
4. Touch only broken? Pointer capture, double listeners, overlapping transformed elements, passive/preventDefault and native gestures.
5. Request fails? Cookies/ITP/CORS/cache/SW/Content-Type/redirect chain.
6. API exists but silently fails? Permission, context, hardware codec or third-party embed sandbox.

Sources: https://webkit.org/blog/18325/webkit-features-for-safari-27-0/ ; https://developer.mozilla.org/en-US/docs/Web/API/Document/visibilitychange_event ; https://developer.mozilla.org/en-US/docs/Web/API/Window/pageshow_event ; https://developer.mozilla.org/en-US/docs/Web/API/Clipboard_API
