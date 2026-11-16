# Different Apple web runtime contexts — what to test where

| Runtime | Rendering engine | Important differences |
|---|---|---|
| macOS Safari stable | WebKit | desktop pointer/hover, trackpad scrolling, keyboard/VoiceOver, Safari extensions, private windows, desktop codecs |
| iPhone Safari stable | WebKit | tab bars, dynamic viewport, safe areas, touch, virtual keyboard, media/autoplay, app suspension, low memory |
| iPadOS Safari | WebKit | split view/multitasking, pointer+touch, keyboard, desktop-like layout, varied sizes |
| iPhone Duo Safari 27.1 | WebKit | folding outer/inner/split viewports, control positions; posture APIs still flag previews |
| Home Screen PWA | WebKit app context | standalone screen, scope, SW/cache, launch/deep links, notifications, permission/storage differences |
| WKWebView in native app | WebKit with app config | host app controls navigation, privacy, cookie store, media policy, JS bridges, file open/permissions |
| Third-party in-app browser | varies / host-specific | login redirect, UA override, embedded cookie policy, share/clipboard/file pickers, external links |
| Playwright WebKit | patched WebKit build | controlled automation, **not branded Safari**, especially differs in mobile browser chrome, codecs, iOS OS integration |
| Xcode iPhone simulator | Apple-platform runtime | useful OS layout/keyboard test, but no physical performance/thermal/camera parity |
| Safari Technology Preview | preview WebKit | feature/prototype signal, never stable-shipping proof |

Important nuance: iOS browser engine policy and third-party browser app implementation may vary by region and regulation. Avoid categorical claim that all iOS browsers use one exact engine in all markets/versions. Identify actual runtime.

## Required coverage when user asks “iPhone and Mac compatible”

1. On **Mac Safari 27.2**, compare at narrow/desktop sizes, mouse, touchpad, keyboard, VoiceOver, zoom, normal/private windows, light/dark.
2. On **real iPhone Safari 27.2**, portrait+landscape, visible/collapsed toolbar, bottom safe area, virtual keyboard, hardware different size if available, slow network, reduced motion, VoiceOver, media unlock, app switching.
3. If client supports older OS: test specific older Safari branch per browser-support policy; not only current 27.2.
4. If PWA/WKWebView/in-app matters, add dedicated runs and label results; do not conflate.
5. For iPhone Duo / split view test multi-pane widths; feature-flag APIs are *not* production prerequisites.

## Native app concerns

- WKWebView feature availability is tied to OS/WebKit/runtime and app configuration, not assumed identical to Safari version label. Navigation policy and externally opened links can differ.
- WKWebView has app-owned website data store, cookie interactions, process pools and permission behaviors; the host controls access. Check app `WKWebViewConfiguration`, `WKNavigationDelegate`, message handlers and CSP. Don't tell web developer that changing CSS fixes a missing app entitlement.
- Communication with native bridge: validate message origin/data; prevent duplicate handler registration, avoid exposing native capabilities to arbitrary iframes; coordinate with app team.
- Safari 27 added new WKWebView APIs (`WKJSHandle`, `WKContentWorldConfiguration` etc). Only recommend based on actual app OS deployment/SDK availability.

## OS & version records

Document: device name, OS build, Safari About version/build, standalone vs browser, default font size/zoom, accessibility/display settings, language/region, content blockers, private browsing, network, time/locale, power settings, WebKit experimental flags, simulator vs physical device. Do not claim cross-device parity based only on viewport dimensions.
