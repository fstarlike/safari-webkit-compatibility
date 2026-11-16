# Authoritative source register — verified 2026-11-16

Use the URLs to verify version-sensitive claims before *future* work; this source register intentionally links rather than reproducing third-party documentation. App/WebKit release notes supersede old blog advice when conflicting. Sources are not a substitute for testing.

## Official Apple/WebKit release and tooling

1. Apple Safari Release Notes (27.2 stable and 27.3 beta as of date): https://developer.apple.com/documentation/safari-release-notes/
2. Safari 27.0 features including Safari MCP, new ESM loader, CSS, HTML `<model>`: https://webkit.org/blog/18325/webkit-features-for-safari-27-0/
3. Safari 27.1 iPhone Duo, viewport widths, flagged posture API: https://webkit.org/blog/18486/webkit-features-for-safari-27-1/
4. Safari 27.2 enhancements/fixes, `::field-content`, `fit-tolerance`: https://webkit.org/blog/18515/webkit-features-for-safari-27-2/
5. Safari 27.3 beta Adaptive Dark Mode: https://webkit.org/blog/18541/introducing-adaptive-dark-mode/
6. Safari Technology Preview 256 (2026-11-04): https://webkit.org/blog/18602/release-notes-for-safari-technology-preview-256/
7. Apple Safari Resources and downloads: https://developer.apple.com/safari/resources/
8. Safari MCP setup and tool inventory: https://webkit.org/blog/18136/introducing-the-safari-mcp-server-for-web-developers/
9. Safari 26.2 LCP and Event Timing performance APIs: https://webkit.org/blog/17640/webkit-features-for-safari-26-2/
10. Safari 26.0 WebGPU, UI and API changes: https://webkit.org/blog/17333/webkit-features-in-safari-26-0/
11. Safari Technology Preview release feed: https://webkit.org/blog/

## Browser behavior and platform APIs

12. Apple web push restrictions: https://developer.apple.com/documentation/usernotifications/sending-web-push-notifications-in-web-apps-and-browsers
13. WebKit tracking prevention official: https://webkit.org/tracking-prevention/
14. WebKit ITP third-party cookies and storage: https://webkit.org/blog/10218/full-third-party-cookie-blocking-and-more/
15. WebKit iOS video autoplay and playsinline policy: https://webkit.org/blog/6784/new-video-policies-for-ios/
16. MDN CSS environment safe-area variables: https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/env
17. MDN VisualViewport: https://developer.mozilla.org/en-US/docs/Web/API/VisualViewport
18. MDN `@supports`: https://developer.mozilla.org/en-US/docs/Web/CSS/@supports
19. MDN browser compatibility data: https://github.com/mdn/browser-compat-data
20. WebKit known `viewport-fit=cover` iOS 26 bug report (issue report, **not a universal fact**): https://bugs.webkit.org/show_bug.cgi?id=301108

## Validation and performance

21. Playwright WebKit vs branded Safari, platform codec note: https://playwright.dev/docs/browsers
22. Playwright mobile emulation and limitations: https://playwright.dev/docs/emulation
23. Web Vitals definitions and thresholds: https://web.dev/articles/vitals/
24. INP optimization & p75 goal: https://web.dev/articles/optimize-inp
25. W3C WCAG 2.2: https://www.w3.org/TR/WCAG22/
26. W3C HTML spec: https://html.spec.whatwg.org/
27. Agent Skills format: https://agentskills.io/specification

## Verification standard

Record `date`, `release channel`, `exact version`, `OS/platform`, `source URL`, `summary`, and `confidence`. For any claim not confirmed in official release notes, mark hypothesis and run feature detect / actual Safari repro. Apple hardware/platform capabilities can diverge even on same WebKit version; no link is sufficient for guaranteed functionality.
