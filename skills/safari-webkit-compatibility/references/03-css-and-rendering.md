# Safari CSS and rendering — diagnostic catalogue

## 1. Standards-first cascading and feature checks

Use browser-neutral CSS as baseline, with controlled fallback and opt-in advanced treatment. `@supports (property: value) { ... }` is capability detection, but not always proof rendering is correct: verify a test case. Avoid blanket prefixing everything. Configure and pin Autoprefixer/PostCSS Browserslist based on actual market target, avoiding manual duplication or overly permissive `last 2 versions` when long-tail Safari support matters.

Examples:

```css
.panel { background: rgb(255 255 255 / .95); }
@supports (backdrop-filter: blur(12px)) or (-webkit-backdrop-filter: blur(12px)) {
  .panel { backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); }
}
.card { width: 100%; width: stretch; } /* later declaration needs verified target/fallback semantics */
```

Be cautious: `width: stretch` and percentage width with margins can behave differently. Modern WebKit Safari 27 supports `stretch`, while legacy may use prefixed implementations; don't blindly substitute.

## 2. Flexbox, Grid and overflow

- Flex/grid auto-minimum sizes prevent columns shrinking when content contains long strings/images/pre blocks. Apply `min-width: 0` to flex/grid children and `minmax(0,1fr)` where justified. Use `overflow-wrap:anywhere` or line-clamp for unbreakable content rather than `overflow-x:hidden` on body, which can mask bugs and interfere with sticky.
- Check `flex-basis` vs width, `flex:1` shorthand, percentage heights with indefinite parent, `align-items:stretch`, aspect-ratio, intrinsic replaced elements, nested grid and row/column gaps. Safari 27 fixed many layout bugs, but keep older supported target tests.
- Avoid `100vw` for containers if browser scrollbars, safe-area insets or fixed controls cause overflow; prefer `width:100%` when correct.
- Grid masonry / Grid Lanes and `fit-tolerance` (27.2) are advanced and evolve; use grid/flex fallback. Keep DOM logical reading / tab order independent of visual columns.
- Test container queries (`@container`), `:has()`, `@scope`, CSS nesting, custom properties and modern color functions against **supported legacy versions**, not only latest. `:has()` on huge mutated DOM trees may affect rendering performance; narrow selector scopes and test large lists.

## 3. Positioning, stacking and clipping

- `position: sticky` can fail when ancestors have unintended `overflow` scrolling/clipping; inspect containing scroll container. `transform`, `filter`, `perspective`, `contain` can create containing blocks and stacking contexts altering `position:fixed` and `z-index`.
- Check fixed footer/header after expanding Safari browser chrome and when keyboard opens; avoid fixed heights covering inputs. Ensure content scrolling still works through modal/drawer.
- Layering: z-index applies **within stacking context**, not globally. Compare `opacity`, `isolation`, `mix-blend-mode`, transforms and `will-change` on parent.
- Complex clip-path, mask, filter and border radius combinations may produce Safari GPU/render artifacts. Reduce effects and use tested fallback before browser-specific special cases. When masks require WebKit prefix, keep both prefixed and unprefixed variants; verify rendered mask. `backdrop-filter` over large translucent areas is GPU-costly.
- A CSS transform forcing its own compositor layer (`translateZ(0)`) is not universal fix; can blur text, increase memory and worsen scrolling. Only apply after profiling and documenting specific issue.
- Large `filter: blur(...)` historically harmed performance on iPhone; Safari 27 fixes a case, but still profile blur radius × pixel area. For background blur use reduced areas, static assets when appropriate, or CSS gradients.

## 4. Text, input styles, UI widgets

- `appearance:none` removes UA styling but may break expected visual/focus state; restore affordance, hit target, focus visible, disabled state. Prefer native styling for date and select unless strong reason.
- Safari supports `-webkit-line-clamp` legacy; ensure `display:-webkit-box; -webkit-box-orient:vertical; -webkit-line-clamp:N; overflow:hidden;`. Test actual wrapping with localized text. `line-clamp` syntax availability varies by version; don't claim a fallback that isn't rendered.
- Font antialiasing and `-webkit-font-smoothing` are not cross-platform typography solutions. Test glyph width, variable fonts, font-feature-settings, font synthesis, fallback fonts, spacing and baseline across Safari and Chromium.
- Do not set `-webkit-text-size-adjust: none` globally to defeat user text scaling; honor accessibility and real dynamic type.
- Test native form control high-contrast/dark mode, `<select>` popovers, caret, placeholder and password autofill. Check `color-scheme` only when both themes implemented.
- `::selection`, marker, pseudo-elements with filter/mask can have engine-specific behavior; minimal codepath and visual tests.

## 5. Animation and transitions

- Prefer `transform` and `opacity` for smooth effects, but measure layer count and memory. Avoid animating huge filters, box-shadows and full-viewport background on every frame. Avoid layout thrash via repeated measuring and synchronous writing in same frame.
- Provide `@media (prefers-reduced-motion: reduce)` fallback; ensure important content/control state not dependent on animation completion. Also check page visibility, Safari background tab suspension and scroll-tied animation support per version.
- CSS scroll-driven animation, view transitions and anchor positioning have modern Safari support but differing stages across versions; feature detect, offer nonanimated final-state fallback and test sticky/scroll contexts.
- Animate **logical** properties judiciously and check Safari RTL writing modes.

## 6. Color, dark mode and backgrounds

- Manage `prefers-color-scheme`, `color-scheme`, meta `theme-color`, built-in form controls, SVG and image backgrounds consistently. A `color-scheme: light dark` declaration without functional dark CSS is false advertising and can worsen form/UI rendering and suppress 27.3 beta Adaptive Dark Mode transformation.
- Test Display P3/HDR gradients and dynamic range on compatible devices; sRGB baseline fallback, accessible contrast in both schemes.
- Edge-to-edge Safari UI may sample page background; paint the root/body consistently. Test the interface behind browser controls rather than assuming the page extends behind them.

## 7. Recommended minimal investigation

1. Find actual bad element via Safari Web Inspector: computed styles, box metrics, overflow and stacking ancestors.
2. Compare same DOM/computed values on Chromium and Safari. Toggle offending property one at a time.
3. Test in modern 27.2 and if policy demands in 26.x/18.x; avoid legacy hacks on fixed bugs.
4. Add smallest scoped CSS fallback, document trigger and regression screenshot.
5. Check zoom 200%, font scaling, hover:none/coarse pointer, RTL and landscape.

Source references: https://webkit.org/blog/18325/webkit-features-for-safari-27-0/ ; https://webkit.org/blog/18515/webkit-features-for-safari-27-2/ ; https://developer.mozilla.org/en-US/docs/Web/CSS/@supports ; https://developer.mozilla.org/en-US/docs/Web/CSS/@container
