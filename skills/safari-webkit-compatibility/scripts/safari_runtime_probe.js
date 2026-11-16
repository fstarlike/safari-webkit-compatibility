/* Safari runtime probe v1 — paste into Web Inspector Console on a page you own.
 * Read-only, no network, storage mutation or private content extraction.
 * Collects browser/page dimensions, feature presence, media capability, timing and DOM overflow hints.
 * No cookies, content, querystrings, form values or secrets are collected.
 * Outputs a structured object to console, and window.__safariProbeResult for manual inspection.
 * DO NOT treat runtime feature detection as rendering / UX test proof. */
(() => {
  'use strict';
  const safe = (fn, fallback = null) => { try { return fn(); } catch { return fallback; } };
  const supportsCSS = (prop, value) => safe(() => typeof CSS !== 'undefined' && CSS.supports(prop, value), false);
  const match = (q) => safe(() => matchMedia(q).matches, null);
  const vv = safe(() => window.visualViewport, null);
  const doc = document.documentElement;
  const rects = [];
  const width = doc.clientWidth;
  const all = document.body?.querySelectorAll('*') || [];
  let sampled = 0;
  // Limit DOM reads on large pages to reduce probe overhead.
  for (const el of all) {
    if (sampled++ >= 3000 || rects.length >= 15) break;
    const r = safe(() => el.getBoundingClientRect());
    if (r && r.width > 0 && (r.right > width + 2 || r.left < -2)) {
      rects.push({tag:el.tagName.toLowerCase(), id:el.id?.slice(0,50) || null,
        class:typeof el.className === 'string' ? el.className.split(' ').slice(0,2).join(' ').slice(0,80):null,
        left:Math.round(r.left), right:Math.round(r.right), width:Math.round(r.width)});
    }
  }
  const video = document.createElement('video');
  const types = safe(() => PerformanceObserver.supportedEntryTypes, []) || [];
  const nav = safe(() => performance.getEntriesByType('navigation')[0]);
  const result = {
    asOf: new Date().toISOString(),
    caution: 'Presence is not proof of correct behavior. Real Safari on real Apple device still required.',
    environment: {
      userAgent: navigator.userAgent,
      secureContext: window.isSecureContext,
      standaloneDisplay: match('(display-mode: standalone)'),
      colorSchemeDark: match('(prefers-color-scheme: dark)'),
      reducedMotion: match('(prefers-reduced-motion: reduce)'),
      hoverFine: match('(hover: hover) and (pointer: fine)'),
      coarsePointer: match('(pointer: coarse)'),
      dpr: window.devicePixelRatio,
    },
    viewport: {
      innerWidth: window.innerWidth, innerHeight: window.innerHeight,
      htmlClientWidth: doc.clientWidth, htmlClientHeight: doc.clientHeight,
      htmlScrollWidth: doc.scrollWidth, htmlScrollHeight: doc.scrollHeight,
      visual: vv && {width:vv.width, height:vv.height, offsetTop:vv.offsetTop,
        offsetLeft:vv.offsetLeft, scale:vv.scale},
    },
    cssSupport: {
      dynamicViewport: supportsCSS('height','100dvh'),
      smallViewport: supportsCSS('height','100svh'),
      flex: supportsCSS('display','flex'),
      grid: supportsCSS('display','grid'),
      container: supportsCSS('container-type','inline-size'),
      selectorHas: safe(() => CSS.supports('selector(:has(> span))'),false),
      baseSelect: supportsCSS('appearance','base-select'),
      backdropFilter: supportsCSS('backdrop-filter','blur(10px)'),
      webkitBackdropFilter: supportsCSS('-webkit-backdrop-filter','blur(10px)'),
      anchorName: supportsCSS('anchor-name','--my-anchor'),
      viewTimeline: supportsCSS('animation-timeline','view()'),
      p3: supportsCSS('color','color(display-p3 1 0 0)'),
      gridLanesFitTolerance: supportsCSS('fit-tolerance','2em'),
      safeAreaCSS: supportsCSS('padding-bottom','env(safe-area-inset-bottom)'),
    },
    jsApis: {
      visualViewport: Boolean(vv),
      intersectionObserver: typeof IntersectionObserver !== 'undefined',
      resizeObserver: typeof ResizeObserver !== 'undefined',
      clipboard: Boolean(navigator.clipboard?.writeText),
      share: typeof navigator.share === 'function',
      webauthn: typeof PublicKeyCredential !== 'undefined',
      serviceWorker: 'serviceWorker' in navigator,
      webGPU: Boolean(navigator.gpu),
      webGL2: Boolean(safe(() => document.createElement('canvas').getContext('webgl2'), null)),
      indexedDB: typeof indexedDB !== 'undefined',
      storageAccessAPI: typeof document.hasStorageAccess === 'function',
      performanceObserverTypes: types,
    },
    media: {
      mp4H264Baseline: safe(() => video.canPlayType('video/mp4; codecs="avc1.42E01E"'), ''),
      webmVp9: safe(() => video.canPlayType('video/webm; codecs="vp9"'), ''),
      hls: safe(() => video.canPlayType('application/vnd.apple.mpegurl'), ''),
      av1: safe(() => video.canPlayType('video/mp4; codecs="av01.0.05M.08"'), ''),
    },
    document: {
      missingImageLoads: safe(() => [...document.images].filter(i => i.complete && i.naturalWidth === 0).length, null),
      hasViewportMeta: Boolean(document.querySelector('meta[name="viewport"]')),
      hasLang: Boolean(doc.getAttribute('lang')),
      dir: doc.getAttribute('dir') || 'unspecified',
      overflowCandidates: rects,
      sampleLimit:Math.min(sampled,3000),
    },
    timings: nav ? {type:nav.type, domContentLoadedMs:Math.round(nav.domContentLoadedEventEnd),
      loadEventEndMs:Math.round(nav.loadEventEnd), transferBytes:nav.transferSize} : null,
  };
  window.__safariProbeResult = result;
  console.info('[Safari compatibility probe] result (no form/cookie content collected):', result);
  console.table(rects);
  return result;
})();
