# Safari input, touch, keyboard, native form controls, gestures

## Touch / pointer

- Separate **activation** from **gesture**. `<button>` + `click` handles mouse, keyboard, touch and VoiceOver. Use Pointer Events for drags, swipes, stylus and pointer capture. Do not bind one action on both `touchend` and `click` without strategy: it can double-submit.
- `hover` is not a reliable iPhone activation state. Query `@media (hover:hover) and (pointer:fine)` for hover-only decor; still make action available via tap and keyboard. `:focus-visible` focus ring must remain visible. Avoid requiring mouseover to reveal controls.
- `touch-action: pan-y`/`pan-x`/`manipulation` should match intended gesture. `touch-action:none` on large region blocks native scroll/zoom; reserve for isolated canvases with accessible alternatives. Use passive listeners where not preventing scroll.
- For sliders/carousels test vertical scroll vs horizontal drag, momentum, rubberbanding, touch-target and VoiceOver swipe. Native scrolling or scroll-snap is often more reliable than custom touch physics.
- A transparent overlay with `pointer-events:auto` can steal taps from inputs/CTA on Safari; inspect transformed stacking contexts and hit testing. `pointer-events:none` on decorator layers must not accidentally disable children intended to interact.
- `pointercancel`, `lostpointercapture`, orientation changes and tab switching should reset drag state. Treat contextmenu, long-press text selection, callouts as usability features unless a justified exception.

## Inputs and keyboard

- Practical baseline: controls legible at normal and enlarged text; 16px CSS font for iPhone input to reduce focus-zoom surprises in many Safari contexts; **do not disable pinch zoom** to avoid unwanted input zoom.
- Keyboard types: `type="email" autocomplete="email"`, `type="tel" autocomplete="tel" inputmode="tel"`, `type="search" enterkeyhint="search"`, `inputmode="numeric"` for short codes (but retain `type="text"` if leading zeros matter), `inputmode="decimal"` for decimal user entry. Avoid using `type=number` for ID/phone/OTP/credit-card strings.
- Handle `input`, `change`, compositionstart/update/end for IMEs; do not reject intermediate composition states or assume one keyup=one character. Test Persian/Arabic, accents, emoji, autocorrect, spellcheck and paste.
- Test selection, autocapitalize, `autocorrect`, copy/paste, hidden password reveal toggles, autofill overlays, one-time code and contact autofill. Passkeys require secure context and proper WebAuthn RP ID; don't inspect sensitive autofill value.
- For multiline editor and `contenteditable`, check insertion, caret scroll, programmatic focus restrictions, keyboard toolbar, undo/redo, clipboard, bidirectional selection and voice dictation. Don't remount focused node on every keystroke.
- The visual viewport may shrink when keyboard opens, but the layout viewport remains. Test bottom sticky submit, active field focus, and scroll into view after errors. Do not blindly calculate keyboard height from `window.innerHeight` changes.
- Prevent duplicate submission via state+server idempotency; keep button semantic/disabled, display errors, don't break Enter-key form submit.

## Select, date, picker and controls

- Native selects, radio, checkbox, file/date/time/range are robust by default; custom styling must preserve VoiceOver reading, keyboard, focus, labels, validation and high contrast. On Safari 27.2, `appearance:base-select` and `::field-content` support advanced customization, **not a reason to remove legacy fallback**. Test older versions.
- `input[type=date]` visual format follows locale and OS; HTTP/API values still use standard input values. Never assume DD/MM is what `value` returns. Date parsing should use explicit ISO local date handling; avoid `new Date('2026-11-16')` when expecting local midnight in arbitrary TZ.
- For `<input type=file>` allow camera/gallery picker and multiple files as intended; Safari may supply HEIC images, and MIME/extensions are not validation security boundaries. Check upload cancellation and backgrounding.
- Ensure aria live region reports server form errors; move focus to validation summary intentionally, avoid disorienting reflow.

## Accessibility interaction

- WCAG 2.2 AA target size minimum (with exceptions) differs from Apple platform guidance; prefer ~44×44 CSS px comfortable hit target for critical mobile controls, without claiming every CSS control must legally be 44px. Verify actual touch target and spacing, pinch, VoiceOver.
- Accessible drag alternatives: move up/down buttons, keyboard arrow support, or direct action; touch-only gestures are insufficient.
- Screen reader readout order follows DOM and ARIA semantics, not CSS visual order. Focus management of modals and SPA routes needs explicit testing.

## Diagnostic matrix

| Symptom | Common cause | Check |
|---|---|---|
| Double form submission | touchend + click, repeated handler | event tracing; network requests |
| Input zooms | very small form font / browser behavior | focus on iPhone and user zoom |
| CTA hidden while typing | fixed footer + keyboard | visualViewport and scroll into view |
| Dropdown offscreen | custom absolute popup + viewport | native picker / collision placement |
| Scroll stops in drawer | touch-action:none or body scroll lock | gesture listeners and overflow chain |
| Select text unreadable in dark | incorrect color-scheme & UA control colors | real Safari light/dark |
| Swipe works in Chrome only | pointercancel, missing touch-action, hit layers | Pointer Events, pointer capture |
| Autofill inaccessible | nonsemantic inputs / autocomplete missing | device autofill/password manager |
