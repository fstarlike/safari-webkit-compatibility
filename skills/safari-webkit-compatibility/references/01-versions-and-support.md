# Safari release targets, Apple environments, and feature-trust rules

**Verified on 2026-11-16 from Apple release notes / WebKit release blogs**. Time-sensitive; re-check before a new project.

| Channel | State | Release date | How to use |
|---|---|---|---|
| Safari 27.2 (WebKit build 20625.2.8) | STABLE | 2026-10-26 | Primary current target on macOS and iOS/iPadOS as applicable |
| Safari 27.1 | STABLE historically | 2026-10-23 | iPhone Duo launch, viewport/posture changes |
| Safari 27.0 | STABLE historically | 2026-09-14 (Apple); WebKit post 09-17 | Major platform release; Safari MCP, ESM loader rebuild |
| Safari 27.3 beta (20626.1.12) | BETA | 2026-11-03 | Future-readiness only; Adaptive Dark Mode beta |
| Safari Technology Preview 256 | TECHNOLOGY PREVIEW | 2026-11-04 | Experimentation and WebKit regression signals, not stable support proof |
| Safari 26.6 | PRIOR PRODUCTION | 2026-07-27 | Optional historical target depending on analytics/support policy |
| Safari 18.6 | PRIOR PRODUCTION | 2025-07-29 | Optional, avoid blanket claims that all 27 APIs exist |

Primary: https://developer.apple.com/documentation/safari-release-notes/ ; https://webkit.org/blog/18515/webkit-features-for-safari-27-2/ ; https://webkit.org/blog/18602/release-notes-for-safari-technology-preview-256/

## Safari 27 features that affect engineering

- **27.0**: Safari MCP integration with agents; WebKit core/rendering corrections including a new ECMAScript module loader (top-level await/module execution ordering), new responsive image `sizes="auto"` behavior on appropriate lazy images, customizable native `<select>`, CSS `stretch` sizing, new `<model>` 3D HTML support, SW static routing API, broader CSS/graphics fixes, refreshed scroll anchoring. Build fallbacks for earlier target versions; do not assume all browser engines support `<model>` or `base-select`.
- **27.1**: iPhone Duo has outer/inner/split viewports and posture modes. **Device Posture API / Viewport Segments API are behind feature flags**. Do not require them for core UX. Known CSS pixel viewport examples from official article: outer portrait **382 × 580 SVH / 618 LVH**; outer landscape **594 × 368 / 406**; inner portrait **669 × 867 / 902**; inner landscape **951 × 585 / 620**; side-by-side panes **385 × 571 / 609**. Treat as test examples, not CSS breakpoints tied to device identification.
- **27.2**: customizable-select refinements including `::field-content` and UA layout; `fit-tolerance` replaces `flow-tolerance` for Grid Lanes while old spelling remains a deprecated alias. Includes accessibility, CSS, network and user-activation bug fixes. Do not rewrite existing valid controls for novelty. Source: https://webkit.org/blog/18515/webkit-features-for-safari-27-2/
- **27.3 beta**: user-optional **Adaptive Dark Mode** can transform light sites. Sites claiming actual dark support through `color-scheme: light dark` or `<meta name="color-scheme" content="light dark">` are treated differently: do **not** falsely declare dark support without implementing it. On SVG/logos/gradients check contrast, blending and canvas unchanged. Source https://webkit.org/blog/18541/introducing-adaptive-dark-mode/
- **STP 256**: experimental fixes and features in a preview branch. Shipping code must not rely solely on STP behavior. https://webkit.org/blog/18602/release-notes-for-safari-technology-preview-256/

## Support policy, not mythology

Ask for analytics to determine required audience versions; if unavailable use Safari current stable + previous major branch as meaningful coverage, and note trade-off. Target browser **by version**, not just platform. iOS browser shell, WKWebView, and Home Screen app can have different permissions, lifecycles, cookie stores, rendering/chrome, media policies even when sharing WebKit technology. Never equate Mac desktop viewport emulation with iPhone native behavior.

For feature queries prefer: (1) Apple Safari release note for exact versions, (2) WebKit release note, (3) MDN BCD data/Browser Compatibility tables updated recently, (4) local `CSS.supports`/`'feature' in object` tests, and (5) actual device results. Can I Use for quick signal only; validate nuances. Flag-gated ≠ supported by all users. Build flag ≠ OS/API entitlement. Hardware-dependent codecs/GPU require real hardware.

## Current target risk register

| Area | State / caveat |
|---|---|
| Native CSS Grid/Flex, responsive `srcset`, pointer events | Modern Safari supports them; focus on actual edge cases rather than shimming whole platform |
| `100dvh` + safe area | Valid modern approach, still affected by toolbars/keyboard and layout design; test orientation |
| Advanced `appearance:base-select` | Safari 27; fallback for older browser versions and other engines |
| CSS Grid Lanes `fit-tolerance` | Safari 27.2 name; avoid relying on experimental cross-engine semantics until confirmed |
| WebGPU/WebGL/HTML model | Version/OS/hardware dependent; feature detect and provide fallback |
| Device posture/viewport segments | iPhone Duo Safari 27.1 **feature flag** preview |
| Adaptive Dark Mode | **27.3 beta**, only when enabled and applicable |
| LCP / Event Timing / INP observation | Safari 26.2 added relevant Performance API support; for older targets use partial evidence / RUM fallback as available |
| Safari MCP | Safari 27 on compatible macOS; does not replace testing iPhone hardware |

## Verify on update

Log: query timestamp; Apple version/build; WebKit feature page; supported device/OS mapping; MDN BCD version and flags; test browser build. Stop claiming a specific release is latest when verification is stale. Supported features and newly reported regressions can change even within point releases.
