# Real Safari manual certification protocol — iPhone + Mac

Purpose: close the gap between fast automated WebKit tests and Apple's real Safari/OS behavior. This is an **execution procedure**, not a promise that the tests have been run.

## Before testing

- Document target version(s) from `browser-targets.json`, actual Safari build and iOS/macOS version. Use a throwaway test account, staging server with HTTPS and representative content (including Persian/RTL, long labels, large media) if possible.
- Capture source commit/build ID and server environment. Avoid using production credentials or personal data in screenshots or console output.
- Make a reproducible script of critical flows: visit home, explore nav, login, search/form, media, checkout/upload, logout. Annotate expected behavior for every step.
- On device, note zoom/text size, color scheme, content blockers, low power mode, date/time zone, private vs normal; do not assume those defaults are uniform.

## iPhone physical test (Safari 27.2 stable)

1. Launch fresh Safari tab at staging URL; inspect first fold while browser controls visible, then scroll until chrome collapses, then return to top. Screenshot both states.
2. Rotate to landscape, navigate through tabs and open menu, tap controls at corners. Verify **all four safe-area edges**; landscape cutout changes the left/right insets.
3. Enter form data, focus first+last input, show iOS software keyboard, switch input types (email/number/textarea) and use keyboard next/done. Fixed CTA must be visible/reachable, scroll position recover after dismissal.
4. Scroll a nested drawer/modal to its bottom without scrolling background incorrectly; dismiss via button, Escape if physical keyboard, outside click if intended. Check focus/VoiceOver return.
5. Pinch zoom and/or system enlarged text, inspect 320/375/390 effective widths and layout. Test long Persian text and English IDs; search for overflow.
6. Tap quick repeated buttons and swipe a carousel; network should not show duplicate checkout/submission. Run with slow network/offline as representative; error state must recover.
7. Video: poster, silent auto play fallback, explicit sound play, controls, captions, scroll in/out; app switching and orientation must not lose critical UI.
8. Background Safari, return, then navigate back/forward; auth state, drafts, media and async observers must resync without duplicate listeners. If PWA is used, repeat in installed Home Screen app.
9. Enable VoiceOver: traverse headings, landmarks, buttons, form labels/errors, dialogs, focus and live announcements. Record failures and steps.
10. Inspect device via macOS Safari Web Inspector if available; capture console/network failures and actual viewport metrics. Gather performance under representative scroll sessions, repeat cold/warm.

## macOS real Safari 27.2

1. Open page in real Safari, console/network/timelines; check initial layout, caching and script errors.
2. Resize window desktop→tablet/narrow→desktop; check sticky and flex/grid reflow. macOS menu/sidebar/form controls may differ visually.
3. Test mouse and trackpad wheel, keyboard focus with Tab/Shift+Tab/Enter/Escape, hover/focus states, browser back and restore, pinch/zoom.
4. Test Safari Private Browsing for session and third-party embed; if app has auth, do complete redirect/login/logout/relogin.
5. Test macOS VoiceOver and reduced motion/high contrast, system dark and custom dark theme.
6. Use Web Inspector Timelines for JS/layout/repaint; compare against Chromium only to isolate implementation differences, not to classify everything as Safari's fault.

## Optional/conditional

- iPad: split-screen, hardware keyboard + trackpad, landscape safe areas.
- iPhone Duo (Safari 27.1+): inner/outer portrait/landscape, two narrow windows, folding transitions. Device posture APIs only test behind developer flags and cannot be production dependency.
- iPhone Safari legacy 26.6/18.6: test only if target policy requires; record exact OS/build.
- Installed Home Screen app: install/update/offline/deeplinks/push/permission/auth/storage.
- WKWebView: native app specific webview, JS bridge, files, media, back and session store.
- Safari 27.3 beta: opt-in Adaptive Dark Mode, inspect logos, custom palettes, canvas unchanged, contrast.

## Evidence + sign off

Capture PASS/FAIL/NOT RUN/WAIVER per test flow, screenshot or issue/video URL, browser build, exact path, code commit, bug priority and owner. Block release on unresolved P0/P1. If no physical iPhone/macOS Safari available, status must be **NOT FULLY VERIFIED**, even if Playwright WebKit passes all cases.
