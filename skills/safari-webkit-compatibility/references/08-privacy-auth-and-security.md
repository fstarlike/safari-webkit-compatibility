# Safari privacy, auth, cookies, tracking protection, security

## Intelligent Tracking Prevention (ITP) is a core compatibility concern

- Safari/WebKit blocks **third-party cookies by default**. Never design authentication, embedded widgets, checkout, SSO or analytics that *only* work with unpartitioned cross-site cookies. Test Chrome vs Safari in clean first-party and third-party contexts, normal/private mode, redirect and embedded navigation.
- Prefer **first-party sessions** with server-managed `Secure; HttpOnly; SameSite=Lax/Strict` cookie chosen for actual flow, CSRF defense, and OAuth 2.0 Authorization Code + PKCE and/or backend-for-frontend rather than JS-written long-lived auth tokens. Some cross-site flows require `SameSite=None; Secure` but ITP can still block cookie in third-party context.
- For a truly embedded authenticated third-party domain, investigate **Storage Access API** with user interaction/permissions and supported flows, never third-party cookie hacks; a browser grant is not automatic. Source: https://webkit.org/blog/10218/full-third-party-cookie-blocking-and-more/ and https://webkit.org/tracking-prevention/
- Safari may clear some script-writeable storage after seven days of Safari use without site interaction under ITP policies; actual eviction and home-screen PWA differ. Do not store irreplaceable user data or vital session state solely in localStorage/IndexedDB; persist to server and handle unavailable storage/quota/storage-eviction.
- Private Browsing and content blockers are separate scenarios. Expect storage/session isolation, stricter restrictions and blocked analytics/external services. Core checkout/login functionality must have humane fallback when embed blocked.
- URL parameters/links used for attribution can be truncated/stripped by privacy protections; never put auth tokens, PII or credentials in URL query/fragment or rely on tracking link decoration.

## Login + SSO reliability

1. Test clean first visit (no cookies), stale expired session, app back-forward cache, multiple tabs, OAuth popups blocked, redirects back from IDP, subdomains, and private browsing.
2. Prefer full-page redirect when popup is blocked or origin activation not reliable. CSRF state and PKCE verifier must survive expected redirect context securely; don't assume isolated iframe storage access.
3. Diagnose `Set-Cookie` rejected attributes, redirect chain, response CORS/credentials mismatch, cookie SameSite, hostname/CNAME and TTL. Safari 27.2 has a specific CNAME-related cookie lifetime fix; avoid assuming it applies to older builds.
4. Handle session expiration with form preservation and nonlooping return URL. Provide accessible reauthentication UI.
5. Passkeys and WebAuthn: secure context, correct RP ID/origin, user gesture, error cancellation, fallback sign-in, device availability; test Safari on macOS and iPhone separately.

## CORS, CSP and iframe security

- Use explicit allowed origins, only necessary `Access-Control-Allow-Credentials`, correct preflight/headers/status, HTTPS certificates. CORS `*` must not be used with credentialed requests.
- `Content-Security-Policy` with nonces/hashes for scripts; check CSS inline styles and hydration, third-party widgets and `frame-ancestors`. Avoid turning CSP off to “fix Safari”.
- `Cross-Origin-Opener-Policy` / `Cross-Origin-Embedder-Policy` / `Cross-Origin-Resource-Policy` may be necessary for powerful features but can break OAuth popup/embedded media. Document security tradeoff and use appropriate flow.
- Set Permissions-Policy/iframe `allow` for explicit capabilities (camera, microphone, fullscreen, payment) only when needed; sandbox permissions and parent origin apply.
- All `postMessage` handlers validate `event.origin` and message schema; use targetOrigin rather than `*` for secrets. Do not trust messages from unvalidated third-party frames.
- Service workers only on secure origins; validate cache not storing sensitive authenticated response unsafely.
- Content types and download handling: proper `Content-Type`, `Content-Disposition`, MIME sniffing prevention. Test Safari file naming, image decode and attachment flows; never infer extension from untrusted upload alone.

## Common Safari symptom / cause

- Embed shows logged-out state → third-party cookie blocked, use user-mediated storage access or first-party design.
- SSO returns to login repeatedly → SameSite/path/domain, ITP, state storage, popup/redirect and bfcache interactions.
- Payment/camera/clipboard not available → secure context/permissions/activation/sandbox, not “Safari bug” by default.
- Working on developer laptop but fails on customer iPhone → cached state, tracking prevention, content blocker, third-party in-app browser and platform permissions.

## Documentation note

ITP rules evolve. On each deployment verify current WebKit Tracking Prevention documentation and precise target version. Do not invent a fixed universal lifetime for *all* cookies. WebKit's seven-day statement applies to specific script-writeable storage under stated conditions, not all server-set cookies or all PWA scenarios.
