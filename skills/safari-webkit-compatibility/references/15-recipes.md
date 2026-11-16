# Practical copy-ready Safari patterns (adapt to app architecture)

## Recipe A. Viewport + safe areas without zoom lock

```html
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
```

```css
html, body { margin:0; min-width:0; }
.page { min-height: 100vh; min-height: 100svh; }
.viewport-filling { min-height: 100vh; min-height: 100dvh; }
.fixed-bottom {
  position: fixed;
  inset-inline: 0;
  bottom: 0;
  padding: 12px max(16px, env(safe-area-inset-right, 0px))
    max(12px, env(safe-area-inset-bottom, 0px))
    max(16px, env(safe-area-inset-left, 0px));
  background: Canvas;
}
.main-content { padding-bottom: calc(80px + env(safe-area-inset-bottom, 0px)); }
```

**Adapt** `80px` to actual footer size or use flow/grid layout; test keyboard, safe-area and full-bleed mode on iPhone. Do not blindly apply `viewport-fit=cover` when no full-bleed design exists.

## Recipe B. Flex/Grid overflow fixes

```css
.layout { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 320px); }
.flex-child { min-width: 0; }
.long-url { overflow-wrap: anywhere; }
.media { max-inline-size: 100%; height: auto; }
@media (max-width: 720px) { .layout { grid-template-columns: minmax(0, 1fr); } }
```

Do not globally hide overflow to mask child sizing issue.

## Recipe C. User-initiated video/audio

```html
<video id="clip" playsinline preload="metadata" controls poster="preview.jpg">
  <source src="clip.mp4" type="video/mp4">
  Your browser cannot play this video. <a href="clip.mp4">Open video file</a>.
</video>
<button type="button" id="start-video">Play video</button>
<p id="video-status" role="status"></p>
```

```js
const video = document.querySelector('#clip');
document.querySelector('#start-video').addEventListener('click', () => {
  video.play().catch((error) => {
    document.querySelector('#video-status').textContent =
      'Playback could not start. Use the video controls or download the file.';
    console.warn('video play blocked', error.name);
  });
});
```

Calling `.play()` synchronously inside click handler matters; autoplay sound still restricted. For silent decorative background: `<video muted autoplay loop playsinline poster="...">` and graceful fallback.

## Recipe D. Optional feature, never forced

```js
async function shareOrCopy(url) {
  if (typeof navigator.share === 'function') {
    try { await navigator.share({ url }); return 'shared'; }
    catch (e) { if (e?.name === 'AbortError') return 'cancelled'; }
  }
  if (navigator.clipboard?.writeText && isSecureContext) {
    try { await navigator.clipboard.writeText(url); return 'copied'; } catch {}
  }
  return 'manual-copy';
}
```

Run directly within click handler; intermediate async operations and activation loss can still matter. Show selectable link in manual fallback.

## Recipe E. VisualViewport observer **only when necessary**

```js
export function observeVisualViewport(onChange) {
  const vv = window.visualViewport;
  if (!vv) return () => {};
  let raf = 0;
  const update = () => {
    if (raf) cancelAnimationFrame(raf);
    raf = requestAnimationFrame(() => {
      raf = 0;
      onChange({
        height: vv.height,
        width: vv.width,
        offsetTop: vv.offsetTop,
        offsetLeft: vv.offsetLeft,
        scale: vv.scale,
      });
    });
  };
  vv.addEventListener('resize', update);
  vv.addEventListener('scroll', update);
  update();
  return () => {
    vv.removeEventListener('resize', update);
    vv.removeEventListener('scroll', update);
    if (raf) cancelAnimationFrame(raf);
  };
}
```

**Use measurement, not a fixed magic keyboard px.** The callback is intentionally read-only; the component decides if a keyboard-avoiding overlay needs to move. Keep user scroll intact.

## Recipe F. CSS graceful enhancement

```css
.glass { background: rgba(22,28,40,.94); }
@supports (backdrop-filter: blur(10px)) or (-webkit-backdrop-filter: blur(10px)) {
  .glass { background: rgba(22,28,40,.65); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); }
}
@media (prefers-reduced-motion: reduce) {
  .decorative-animation { animation: none !important; transition: none !important; }
}
```

Do not use huge blur everywhere; measure. Accessibility reduced-motion override should not conceal content that depends on final animation state.

## Recipe G. Bfcache + visibility-safe resync

```js
function syncUIFromServerOrState() { /* idempotent and secure */ }
window.addEventListener('pageshow', (event) => {
  if (event.persisted) syncUIFromServerOrState();
});
document.addEventListener('visibilitychange', () => {
  if (!document.hidden) syncUIFromServerOrState();
});
```

Don't attach listeners multiple times on hydration; avoid refetch storms. Keep sensitive authentication in secure first-party backend.

## Recipe H. RTL and mixed-direction inputs

```html
<html lang="fa" dir="rtl">
  <label for="email">ایمیل</label>
  <input id="email" name="email" type="email" autocomplete="email" dir="ltr">
  <p>کد سفارش: <bdi>INV-20/A3</bdi></p>
</html>
```

Use logical CSS spacing and test Persian glyphs in real Safari.

## Recipe I. Image LCP and fallback

```html
<picture>
  <source type="image/avif" srcset="hero-640.avif 640w, hero-1280.avif 1280w">
  <source type="image/webp" srcset="hero-640.webp 640w, hero-1280.webp 1280w">
  <img src="hero-1280.jpg"
       srcset="hero-640.jpg 640w, hero-1280.jpg 1280w"
       sizes="(max-width: 640px) 100vw, 900px"
       width="1280" height="720" decoding="async" fetchpriority="high"
       alt="Descriptive hero content">
</picture>
```

Make source choices match actual encoded files, and use `fetchpriority=high` only if this is truly LCP. Do **not** add lazy-loading to LCP candidate.

## Recipe J. Resilient CSS select

```css
select { font: inherit; max-width: 100%; }
/* Enhanced Safari 27 native select: optional, only after checking browser targets */
@supports (appearance: base-select) {
  select.enhanced, select.enhanced::picker(select) { appearance: base-select; }
}
```

The basic select remains semantic and interactive; `::field-content` added 27.2 may need separate progressive detection and visual QA. Do not rely on enhancement in legacy Safari.

## Recipe K. Defensive storage

```js
function safeLoad(key) {
  try { return localStorage.getItem(key); } catch { return null; }
}
function safeSave(key, value) {
  try { localStorage.setItem(key, value); return true; }
  catch { return false; } // Show warning / sync critical data with server
}
```

Never treat client storage as durable sole copy of an important document.
