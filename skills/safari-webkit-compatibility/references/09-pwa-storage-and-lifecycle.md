# Apple Safari PWAs, service workers, storage, Home Screen and lifecycle

## Safari browser vs standalone web app

- iOS/iPadOS Safari webpage and an **installed Home Screen web app** have different launch chrome, permissions, app lifecycle, storage/notification behavior and display mode. A native app's WKWebView is another case. Do not claim generic Safari success proves installed PWA behavior.
- Use valid Web App Manifest: `name`, `short_name`, `start_url`, `scope`, `display` (`standalone` when appropriate), colors and adequate icons. Check all manifest paths, MIME, scope boundaries, icon masks and launch URL.
- Detect current display mode through `matchMedia('(display-mode: standalone)').matches` for standards-aware behavior and consider legacy Apple properties only if old targets require them. Avoid device UA branches. Do not force users to install to use essential web content.
- Navigation/history/outbound OAuth: opening tabs or external browsers from installed PWA may break session continuity. Verify sign-in, payment, deep links, callback and back behavior in actual standalone context.

## Offline and service workers

- Service worker registration needs HTTPS or eligible development origin; check scope and served JS MIME. Keep navigational offline fallback accessible and informative; don't indiscriminately cache authenticated/private resources.
- Implement explicit update strategy; do not force `skipWaiting` during a sensitive checkout without guarding client state. Handle mixed old/new asset versions and stale CDN caches.
- For runtime caching, use time/size limits; avoid unlimited Cache Storage on iPhone. Budget for storage eviction, unavailable IndexedDB and quota failures. Use `navigator.storage.estimate()` when available as heuristic, not promise.
- Handle `navigator.onLine` as a weak signal; fetch with error/timeouts, retry policies, and user-visible offline state. Queue writes safely/idempotently; synchronize only on supported lifecycle; assume background execution may be limited.
- Safari 27 supports Service Worker static routing API; progressive enhancement only, fallback to ordinary SW fetch handling on prior versions.

## Notifications and badges

- Apple documents web push for **Home Screen web apps on iOS 16.4+**, and for webpages in **macOS Safari 16+**. Do not promise ordinary iPhone Safari tabs are identical to installed Home Screen apps. User permission must follow direct user gesture. Apple says Safari does **not** support invisible push: show a notification on receipt when using web push.
- Test notification permission, denied/revoked states, focus modes, click actions/deep links, auth state, subscriptions after reinstall, background/foreground, and user preference controls. Do not auto-prompt on page load.
- Source: https://developer.apple.com/documentation/usernotifications/sending-web-push-notifications-in-web-apps-and-browsers

## Storage and data integrity

- IndexedDB: transactions may abort, fail on version upgrade, get blocked by tabs or storage pressure; wrap in error/retry and maintain migrations. Do not assume `localStorage.setItem` always succeeds; catch exceptions.
- Avoid local-only critical notes, drafts, payments or user-upload metadata; persist to first-party backend, explain offline limits and allow export.
- Test bfcache, memory pressure/tab reload, Safari app force-quit, OS suspend, reconnect, install/uninstall. `beforeunload` is unreliable, so use frequent deliberate save and server sync instead.
- Safari ITP may delete script-writeable storage after seven days of Safari use without site interaction in affected cases; WebKit notes standalone Home Screen apps have their own use counter. Do not generalize to every type of storage or every context.

## Install usability

- Provide an installation help flow where appropriate; do not assume `beforeinstallprompt` is universal on Safari. App icon/splash/orientation/fullscreen rendering should be tested per OS.
- For standalone full-bleed layout and status bar, apply actual safe-area variables and verify all orientations; Home Screen may differ from Safari tab bar layout.
- Ensure web pages remain crawlable/accessibile outside installed mode.
