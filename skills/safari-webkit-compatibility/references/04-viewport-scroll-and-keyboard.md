# iPhone Safari viewport, safe areas, scroll, keyboard and browser chrome

This is a top cause of “looks fine in Chrome, broken on iPhone”. Distinguish **layout viewport**, **visual viewport**, **CSS dynamic viewport units**, visible toolbar, on-screen keyboard, orientation, safe inset and home screen standalone mode. Do not assume viewport height equals physical display height.

## Basic policy

- Standard viewport: `<meta name="viewport" content="width=device-width, initial-scale=1">`.
- If deliberately painting edge to edge: `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">` and protect interactive elements with `env(safe-area-inset-*)` on **top, bottom, left and right**. Do not set `user-scalable=no`.
- `100vh` may reflect large browser viewport behavior rather than currently visible area; modern `100svh` (small, UI showing), `100lvh` (large), `100dvh` (dynamic as chrome changes) have different uses. Prefer `min-height:100svh` for static hero with no jumps, `min-height:100dvh` for UI that must track bars after testing; don't impose a fixed height when content needs scrolling.
- **Safe area is not a universal keyboard-height measurement**. iOS virtual keyboard often changes the *visual* viewport and not the layout viewport. Measure and respond only when needed.
- Safari 26 introduced new toolbar/chrome behavior; open WebKit reports exist around `viewport-fit=cover` and UI insets. Treat reported regressions as hypotheses, not universal facts; reproduce on specific build before workarounds. https://bugs.webkit.org/show_bug.cgi?id=301108

## CSS baseline

```css
:root { --page-gutter: 16px; }
html { min-height: 100%; }
body { min-height: 100vh; min-height: 100svh; margin: 0; }
.full-height-screen { min-height: 100vh; min-height: 100dvh; }
.edge-to-edge-header {
  padding-block-start: max(16px, env(safe-area-inset-top, 0px));
  padding-inline-start: max(16px, env(safe-area-inset-left, 0px));
  padding-inline-end: max(16px, env(safe-area-inset-right, 0px));
}
.bottom-actions {
  padding: 12px max(16px, env(safe-area-inset-right, 0px))
           max(12px, env(safe-area-inset-bottom, 0px))
           max(16px, env(safe-area-inset-left, 0px));
}
```

Caution: `max()` with `env()` is fine on modern targets but evaluate support if old iOS versions included. Prefer separate background painted under safe areas and actual content padded within. Avoid double-applying safe areas inside nested containers.

## Keyboard and fixed bottom actions

Symptoms: user taps input and bottom CTA covers it; fixed dialog doesn't scroll; scroll-to-focus jumps or caret invisible. Sequence:

1. Reproduce on iPhone Safari with keyboard, rotation, browser toolbar, scroll and zoom; compare with Home Screen app if used.
2. Prefer **in-flow layout and native scroll**, proper `scroll-margin-bottom`, `overscroll-behavior` where supported, and an accessible focus target. Avoid brittle "keyboard height = window.innerHeight difference" assumptions.
3. If fixed UI is essential, observe `window.visualViewport` **on resize and scroll**, measure offsets, debounce to rAF, clean up listeners and guard `null`; keep layout/focus stable. Only shift a keyboard-avoiding overlay where proven necessary (code recipe in `15-recipes.md`).
4. Avoid hard-coding an exact 44px/88px browser chrome gap; it varies by Safari version, device, orientation, keyboard, display mode and settings.
5. Check virtual keyboard Enter/Done flow and scroll restoration after close/back.

## Scroll and rubberbanding

- `position: sticky` is relative to nearest appropriate scrolling ancestor; a parent with `overflow:hidden`, `auto`, `scroll`, transforms or `contain` may change results.
- Lock background scrolling for modal **without** trapping page or VoiceOver; prefer native `<dialog>` where appropriate and test iOS. `body {position:fixed}` scroll lock can jump scroll position unless saved/restored; use only with careful verification.
- Rubber-band scrolling and overscroll can cause overlays to flicker. Avoid `-webkit-overflow-scrolling: touch` as a blanket compatibility ritual; it is a historical iOS tool and may be redundant in modern engines.
- Scroll snap: verify touch inertial scrolling, focus/keyboard, dynamic content insertions, and scroll anchoring. Dynamic additions above scroll position may shift view; test `overflow-anchor` behavior carefully.
- On route navigation, restore focus and scroll consistently; bfcache pageshow handler can reinitialize UI if appropriate without duplicating subscriptions.
- Do not globally suppress `touchmove` or `overscroll-behavior` just to hide browser bars. Native navigation and accessibility matter.

## Orientation, split views, Duo, pinch zoom

- Test 320, 375, 390, 430 CSS widths and unusual narrow split-pane sizes; 844×390 landscape; 768/1024 iPad; macOS resizable windows.
- Safari 27.1 iPhone Duo can present viewports **382–951px wide** depending on folded/expanded/multiwindow mode; use fluid design, not device-specific detection. Device Posture/Viewport Segments API are **behind flags**.
- Check horizontal landscape safe-area left/right: not only `env(safe-area-inset-bottom)`.
- Pinch zoom and iOS accessibility font scaling must preserve form/CTA reachability. Avoid setting `maximum-scale=1`.
- On focus, viewport can scroll unexpectedly if input is tiny or cramped; prefer adequately sized readable fields (~16px CSS font size for controls) rather than blocking zoom. This is a pragmatic visual test heuristic, not a Safari API guarantee.

## Debug visual viewport values

```js
function getViewportDebug() {
  const vv = window.visualViewport;
  return {
    innerWidth, innerHeight, docClientWidth: document.documentElement.clientWidth,
    visual: vv && {width: vv.width, height: vv.height, offsetTop: vv.offsetTop, pageTop: vv.pageTop, scale: vv.scale},
    scrollY, orientation: screen.orientation?.type || 'unknown',
  };
}
```

Sources: https://developer.mozilla.org/en-US/docs/Web/API/VisualViewport ; https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/env ; https://webkit.org/blog/18486/webkit-features-for-safari-27-1/ ; https://bugs.webkit.org/show_bug.cgi?id=301108
