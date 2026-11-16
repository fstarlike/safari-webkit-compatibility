# HTML, parsing, metadata, semantics, resource loading

## Minimal reliable document

- Start with `<!doctype html>`, `<html lang="..." dir="...">`, `<meta charset="utf-8">` early, viewport `width=device-width, initial-scale=1`; avoid `user-scalable=no` or restrictive `maximum-scale` (accessibility), except where an embedded app has a documented special need and tested compromise.
- In a CSS edge-to-edge design `viewport-fit=cover` permits content in cutout areas; pair it with safe areas on all relevant edges. See `04-viewport-scroll-and-keyboard.md`. Safe-area handling in Safari 26+ needs real hardware test.
- Semantic landmarks: `header/nav/main/footer`, one `<main>`, sensible heading order, true buttons for actions / anchors for navigation, accessible dialogs. `aria-*` never replaces actual native controls when native is workable.
- Interactive elements must be keyboard accessible. Do not use `<div onClick>` and fake `<select>` unless necessary; maintain focus, disabled/invalid state and form association if custom.
- Explicit `<label for>` / unique IDs, `name`, `autocomplete`, `inputmode`, appropriate `type` and `<form>` to support mobile keyboard, autofill/password managers/passkeys. OTP can use `autocomplete="one-time-code"`; don't intercept SMS or OTP unethically.
- Server-rendered and hydrated HTML must align. Verify invalid nesting, duplicate IDs, interactive children, mismatched locale/date formatting, and hydration errors in Safari.

## Media and loading markup

- Prefer `<picture>` with legitimate `type` alternatives and/or `<img srcset sizes>`, `width/height` (or aspect ratio) to prevent CLS. On older targets test new `sizes="auto"` behavior: Safari 27 supports it when used with lazy images; provide a valid fallback sizes list when appropriate.
- Do **not** lazy load the likely LCP image or critical above-fold hero. Use `fetchpriority="high"` only for actual high-priority assets after measurement; preconnect only critical domains; avoid redundant preload that downloads twice.
- `loading="lazy"` for non-critical images/iframes; make loading conditional on user consent for trackers; use `decoding="async"` strategically. Keep fallback `src` and meaningful `alt`.
- `<video muted autoplay playsinline loop>` for decorative silent playback **if** appropriate; include poster, source type and non-video fallback; `controls` for content video, captions/transcripts. Autoplay may be blocked; don't hide vital information inside it.
- Add `width` and `height` to SVG and image boxes or otherwise stabilize intrinsic sizing; test inline SVG viewBox. Avoid SVG icon font glyph dependencies for critical UI.
- Prefetch and resource-hint support must not be assumed; test server caching and actual waterfall.

## Form edge cases

- Native `<select>` provides accessible browser picker behavior. Safari 27 `appearance:base-select` customization can be progressively applied with tested CSS; old Safari retains standard native select. Do not require `::field-content`, `<selectedcontent>` or CSS Grid Lanes for core form function without fallback.
- Check `input type=date/time/month`, locale-specific browser UI and value normalization, `type=number` with decimal separators and accidental `e` or `-`, `inputmode=decimal` vs `numeric`, negative/decimal validation, `autocomplete` and `autocapitalize`.
- `<input type=file accept capture multiple>` is device/permissions dependent; test camera/photo-picker, file sizes, MIME and content validation. Never assume path exists or that HEIC uploads are decodable by backend.
- Do not prevent `submit` without validation feedback. Ensure `enterkeyhint` maps to intended action; forms submit from on-screen keyboard. VoiceOver can reach validation messages; use `aria-describedby` and summary or live region as appropriate.
- `<details>/<summary>` and `<dialog>` are semantic mechanisms; still test focus return, scroll lock, dismissal and containment in Safari.
- For embeds: `iframe sandbox` and permissions policy with least privilege; test third-party cookie absence, `postMessage` origin checks, resizing, focus and keyboard.

## Text, language, and SEO

- Set correct `lang="fa" dir="rtl"` for Persian documents, or `dir="auto"` for mixed user text. Use logical CSS properties; `bdi` for isolated numbers/codes/usernames inside RTL. Test dates, direction of phone numbers, punctuation and bidi in real Safari.
- Supply WOFF2 font variants and tested fallback stack; avoid flash of invisible text, test diacritics and Persian shaping. Match `font-weight`/variable axis metadata to avoid synthetic bold/italic.
- Avoid text as an image for critical content; test selection, copy, zoom, autofill and print.
- Safari Reader mode and macOS Print may alter layouts; make basic semantic content accessible without JS and provide print CSS where needed.

## Checklist

`[ ]` doctype/charset/viewport; `[ ]` language+direction; `[ ]` semantic landmarks; `[ ]` form keyboard+submit; `[ ]` images sized; `[ ]` no key content autoplay-only; `[ ]` no invalid markup; `[ ]` security for embeds; `[ ]` no zoom suppression; `[ ]` functional no-JS fallback on critical pages if requirement.
