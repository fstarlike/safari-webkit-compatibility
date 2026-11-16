# Safari accessibility, VoiceOver, Dynamic Type, RTL/Persian, color/zoom

## Accessibility baselines

- Target WCAG 2.2 AA as practical floor and include real **VoiceOver on iPhone and macOS Safari**. Automated axe/static checks are helpful but not sufficient. Keyboard navigation on Mac must work without pointer, and touch/screen reader interactions must work on iPhone.
- Landmarks, labels, accessible names, heading order, link purpose, live status, error handling, alternative text, semantic tables, dialogs with focus trap/return, skip link, visible focus ring, logical DOM/reading order. Avoid ARIA role contradictions and `aria-hidden` on focused ancestors.
- Verify native form controls before replacing with faux controls. Required/error status and selection must be announced. Support `Escape`, Tab/Shift+Tab, Enter/Space, arrow keys where widget pattern requires.
- Touch target: use comfortably-sized hit areas (~44 CSS px), inspect WCAG 2.2 minimum target exceptions rather than blindly applying one number; be robust with spacing.

## Preferences and zoom

- Honor `prefers-reduced-motion`; stop decorative motion/autoplay where feasible and avoid vestibular scroll/zoom effects, including scroll-driven animation and 3D transitions. Functional loading states still need status visibility.
- Honor `prefers-contrast`, `forced-colors` where available, system light/dark; test actual contrast with WCAG methods. Do not use color alone to encode error or state.
- Text resize/Dynamic Type: avoid fixed-height buttons/line boxes clipping 200%-400% text, support line wrapping and layout reflow at narrow widths; do not disable text-size-adjust to work around bad CSS. Verify Safari settings enlarged text and pinch zoom.
- Mac Safari full keyboard access is affected by system/browser settings; test with Keyboard Navigation enabled and document setup. Verify focus outlines under dark mode.
- VoiceOver: rotor navigation landmarks/headings/links, form labels, modal focus, live updates, carousels stop controls, custom keyboard shortcuts and media controls.

## RTL and Persian/Farsi

- `<html lang="fa" dir="rtl">`; use `dir="auto"` for user-generated mixed-direction text; use `<bdi>` to isolate codes, URLs, numbers, usernames, SKU and phone strings; avoid manually inserting directional Unicode characters without need.
- Prefer CSS logical properties `margin-inline-start`, `padding-inline-end`, `inset-inline-start`, `border-inline-start`, text alignment `start/end` rather than hardcoded left/right, with tested fallback only for old targets.
- Distinguish navigation arrows from back/forward under RTL, date/time numeric formatting, `Intl.NumberFormat`, calendar/locale, sorting, digit shaping and keyboard copy/paste. Mixed English/Persian punctuation often changes line wrapping and perceived alignment in Safari.
- Font quality: use legal reliable `woff2`, proper `@font-face` family/style/weight descriptors, variable font axes, `font-display:swap` or carefully tuned strategy, fallback fonts with Persian glyph coverage. Check bold synthetic faces and English numeral metrics. Don't force a font that lacks Arabic shaping tables.
- Form inputs may need explicit `dir="ltr"` for email/URL/verification codes while outer labels remain RTL. For phone numbers use `type=tel`, avoid global letter spacing that ruins Arabic shaping.
- Test Safari selection, placeholder bidi, `text-overflow`, line-clamp, typography on real Mac/iPhone Safari as font rasterization and fallback differ.

## Safari 27.3 beta Adaptive Dark Mode warning

- Safari 27.3 beta can optionally adapt light pages; if your app correctly implements dark mode, signal support via accurate `color-scheme` and test in light+dark. Don't lie with `color-scheme:light dark` to manipulate auto-dark behavior while dark colors are absent. Custom logos, canvas, gradient overlays and mix-blend modes can require scrutiny. See 01 and 03.

## Accessibility scenarios not to skip

- 320 CSS px layout; 200%/400% zoom; high contrast/dark; reduced motion; font scaling; VoiceOver phone and Mac; keyboard only; form invalid state; toast/live status; focus after route/modal; media captions; landscape; screen reader under virtual keyboard; RTL mixed-direction prices.
