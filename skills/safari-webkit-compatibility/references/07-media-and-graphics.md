# Safari image, video, audio, codecs, canvas, SVG, WebGL/WebGPU

## Video playback and autoplay

- For **silent decorative** video, begin with `<video autoplay muted playsinline loop preload="metadata" poster="poster.jpg">` and appropriate `<source>` and fallback. Muted or no-audio media can generally autoplay per WebKit policy, subject to visibility and user settings; **not guaranteed** in every context. iPhone inline playback needs `playsinline`.
- For video with sound, initiate `.play()` immediately inside a user gesture, catch Promise rejection. Do not start Web Audio through an auto-run effect and expect sound. Offer explicit accessible Play/Pause; show error and poster when blocked.
- Do not put essential instructions only in autoplay video; controls, captions/subtitles `<track kind="captions">` for speech, transcript, reduced-motion alternative and keyboard control.
- `preload=auto` is a hint, not a guarantee. Large hero video harms LCP and battery; poster first, lazy-init out-of-view playback, pause offscreen via IntersectionObserver; however don't auto-pause user-initiated content inappropriately.
- H.264 MP4 + AAC is often a pragmatic cross-platform baseline but **codec support depends on device, OS, Safari and licensing/encoding profiles**; WebM/AV1/HEVC/HLS need explicit support negotiation and device testing. Choose `type='video/mp4; codecs="avc1.42E01E, mp4a.40.2"'` only if actual file matches; verify `canPlayType` and network MIME / Range requests. Multi-source fallback and poster matter.
- HLS and MSE/EME support varies by context; verify stream, encrypted media, DRM licenses, seek, backgrounding, quality selection, AirPlay and PiP on actual hardware. For HLS, ensure proper content types and correct manifest/media URLs; cannot promise all WKWebViews behave identically.
- iPhone camera and mic permission flows/WebRTC are distinct from standard video playback. Test HTTPS, device permissions, `getUserMedia` on real hardware, track changes/rotations, lifecycle and failure handling. Releasing tracks when leaving view prevents unintended use.
- Source: https://webkit.org/blog/6784/new-video-policies-for-ios/ ; https://webkit.org/blog/18325/webkit-features-for-safari-27-0/

## Audio

- Web Audio AudioContext may start suspended until trusted user gesture; resume in click handler, observe `statechange`, provide fallbacks. Avoid silent autoplay hack to circumvent consent. Test volume, system mute policies, interruption by calls, AirPods route, microphone permissions, background/foreground.
- Safari tab throttling pauses Web Audio/rAF when backgrounded; on `visibilitychange` resync UI from actual current media state/time. Dispose nodes/streams after use.

## Images and color

- SVG/PNG/JPEG/WebP/AVIF/HEIC compatibility varies with Safari target and use; MIME, color profiles, transparency, canvas export and browser decode must be verified. For content use `<picture><source ...><img ...></picture>` with broadly supported fallback and correctly generated assets.
- Keep `width`, `height` or `aspect-ratio`; test CSS `object-fit`, `object-position`, background positioning, responsive layout, lazy load and alt. Use efficient resized images and srcset to avoid decoding huge mobile images.
- High-DPI: rendered CSS pixels != source pixel dimensions. Oversized retina assets cost decoding memory and bandwidth; account for actual display sizes, density and page scale.
- Canvas: cap backing resolution reasonably (`canvas.width = cssWidth * DPR` with max bound based on measured device budget); release unnecessary textures/resources, handle `webglcontextlost` and recovery. Color spaces / HDR features may differ across devices. Avoid CSS 3D scenes with dozens of full-screen GPU layers.
- Animated GIF may be bandwidth/energy intensive; choose video/web animations with reduced-motion fallback, but respect autoplay policies.
- On photo upload, test HEIC orientation/EXIF/mime, large files, compressed thumbnails, client-side canvas encoding, iOS memory and server MIME validation.

## SVG, CSS masks, icons

- Prefer inline SVG with `viewBox`, accessible text/ARIA or hidden decoration. Check `<use href>` external origin, fragment references and Safari 27 SVG improvements. Safari 27 fixed numerous SVG rendering issues; if legacy release in scope reproduce there rather than adding hacks to current Safari.
- CSS masks and mixed `clip-path`, `filter`, `backdrop-filter` can render differently; test WebKit-prefixed mask only when necessary. Where rendering fails, use simpler fallback SVG/solid icon without sacrificing semantics.
- Use `currentColor` so icons inherit theme and maintain contrast; Safari 27.3 beta Adaptive Dark Mode may transform SVG/icon colors but not canvas contents.

## Graphics / WebGPU / 3D

- WebGPU introduced in Safari 26.0; real hardware/OS capability remains variable. Check `navigator.gpu`, request adapter/device safely, catch failures, measure GPU budget. Provide meaningful WebGL/Canvas/DOM fallback. Avoid essential UI hidden behind an unavailable renderer.
- WebGL canvas context loss needs recovery. Avoid assuming WebGL floating point texture, compressed format, HDR support. Detect extensions and cap memory.
- HTML `<model>` is Safari 27.0 feature on iOS/iPadOS/macOS; experimental portability across browsers requires fallback `<img>` and feature check. Check model file type/encoding and performance on hardware. Prefer a poster image when 3D is decorative.
- CSS backdrop blur, fixed heavy shadows and large overlays can be among heaviest mobile compositing operations. Measure scroll FPS, GPU memory pressure, page thermal behavior.

## Media QA

Verify play/pause/scrub/replay, blocked autoplay, muted toggle, captions, rotation, background/foreground, low power mode where relevant, cellular slow network, file failures, poster, external media controls/AirPlay if used, full-screen exit, memory leaks, canvas loss and export, all supported codecs.
