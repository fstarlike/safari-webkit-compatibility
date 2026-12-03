/* Safari runtime probe v2.0 — paste into Web Inspector Console (or evaluate in Safari MCP)
 * on a page you own.
 * Read-only, zero network requests, no storage mutation, and no PII/cookie/form value collection.
 * Collects viewport & safe-area metrics, overflow candidates, broken sticky ancestors,
 * iOS focus-zoom inputs (<16px), autoplay video flags, small touch targets, LCP lazy-load hints,
 * modern Safari 26-27 CSS/JS capabilities, media MIME support, and navigation timings.
 * Stores structured result on window.__safariProbeResult.
 * DO NOT treat runtime feature presence as visual or real-device QA proof. */
(() => {
  'use strict';
  const safe = (fn, fallback = null) => { try { return fn(); } catch { return fallback; } };
  const supportsCSS = (prop, value) => safe(() => typeof CSS !== 'undefined' && CSS.supports(prop, value), false);
  const match = (q) => safe(() => window.matchMedia(q).matches, null);
  // safari-audit-ignore: S013
  const vv = safe(() => window.visualViewport, null);
  const doc = document.documentElement;
  const body = document.body;

  const describeEl = (el) => ({
    tag: el.tagName.toLowerCase(),
    id: el.id ? el.id.slice(0, 50) : null,
    class: typeof el.className === 'string' && el.className.trim()
      ? el.className.trim().split(/\s+/).slice(0, 3).join(' ').slice(0, 80)
      : null,
  });

  // 1. Measure computed safe-area insets via a temporary hidden offscreen probe element
  const safeAreaInsets = safe(() => {
    if (!body) return null;
    const probe = document.createElement('div');
    probe.setAttribute('aria-hidden', 'true');
    probe.style.cssText = [
      'position:fixed', 'visibility:hidden', 'pointer-events:none', 'z-index:-1',
      'padding-top:env(safe-area-inset-top,0px)',
      'padding-right:env(safe-area-inset-right,0px)',
      'padding-bottom:env(safe-area-inset-bottom,0px)',
      'padding-left:env(safe-area-inset-left,0px)',
    ].join(';');
    body.appendChild(probe);
    try {
      const cs = getComputedStyle(probe);
      return {
        top: Math.round(parseFloat(cs.paddingTop) || 0),
        right: Math.round(parseFloat(cs.paddingRight) || 0),
        bottom: Math.round(parseFloat(cs.paddingBottom) || 0),
        left: Math.round(parseFloat(cs.paddingLeft) || 0),
      };
    } finally {
      probe.remove();
    }
  }, null);

  // 2. Parse viewport meta tag
  const viewportMetaEl = document.querySelector('meta[name="viewport"]');
  const viewportContent = viewportMetaEl?.getAttribute('content') || '';
  const viewportZoomRestricted = /user-scalable\s*=\s*(?:no|0)|maximum-scale\s*=\s*1(?:\.0)?(?:\b|$)/i.test(viewportContent);
  const viewportFitCover = /viewport-fit\s*=\s*cover/i.test(viewportContent);

  // 3. Bounded DOM diagnostics (overflow, sticky blockers, <16px inputs, small touch targets)
  const overflowCandidates = [];
  const stickyBlockers = [];
  const smallInputs = [];
  const smallTouchTargets = [];
  const viewportWidth = doc.clientWidth;
  const viewportHeight = doc.clientHeight;
  const all = body ? body.querySelectorAll('*') : [];
  let sampled = 0;

  for (const el of all) {
    if (sampled++ >= 3000) break;
    const r = safe(() => el.getBoundingClientRect());
    if (!r || (r.width === 0 && r.height === 0)) continue;

    if (overflowCandidates.length < 15 && r.width > 0 && (r.right > viewportWidth + 2 || r.left < -2)) {
      overflowCandidates.push({
        ...describeEl(el),
        left: Math.round(r.left),
        right: Math.round(r.right),
        width: Math.round(r.width),
      });
    }

    const tag = el.tagName;
    const cs = safe(() => getComputedStyle(el));
    if (!cs) continue;

    // Check position: sticky blocked by ancestor overflow
    if (stickyBlockers.length < 10 && cs.position === 'sticky') {
      let ancestor = el.parentElement;
      while (ancestor && ancestor !== doc) {
        const acs = safe(() => getComputedStyle(ancestor));
        const ov = acs ? `${acs.overflowX}/${acs.overflowY}` : '';
        if (acs && /(?:hidden|clip|auto|scroll)/.test(ov)) {
          stickyBlockers.push({
            sticky: describeEl(el),
            blockingAncestor: { ...describeEl(ancestor), overflow: ov },
          });
          break;
        }
        ancestor = ancestor.parentElement;
      }
    }

    // Check inputs/selects/textareas with computed font-size < 16px (iOS Safari focus-zoom risk)
    if (
      smallInputs.length < 15 &&
      (tag === 'INPUT' || tag === 'SELECT' || tag === 'TEXTAREA') &&
      el.type !== 'hidden' && el.type !== 'checkbox' && el.type !== 'radio'
    ) {
      const fontSize = parseFloat(cs.fontSize);
      if (Number.isFinite(fontSize) && fontSize < 16) {
        smallInputs.push({
          ...describeEl(el),
          type: el.getAttribute('type') || tag.toLowerCase(),
          fontSizePx: Number(fontSize.toFixed(1)),
        });
      }
    }

    // Check undersized touch targets (<44x44 CSS px) for primary interactive controls
    if (
      smallTouchTargets.length < 15 &&
      (tag === 'BUTTON' || (tag === 'A' && el.hasAttribute('href')) || tag === 'INPUT' || tag === 'SELECT') &&
      el.type !== 'hidden' &&
      r.top >= 0 && r.top <= viewportHeight * 2
    ) {
      if (r.width > 0 && r.height > 0 && (r.width < 44 || r.height < 44)) {
        smallTouchTargets.push({
          ...describeEl(el),
          width: Math.round(r.width),
          height: Math.round(r.height),
        });
      }
    }
  }

  // 4. Media & image diagnostics
  const autoplayVideosMissingAttrs = safe(() =>
    [...document.querySelectorAll('video')].filter((v) =>
      v.hasAttribute('autoplay') && (!v.muted || !v.hasAttribute('playsinline'))
    ).map((v) => ({
      ...describeEl(v),
      muted: v.muted,
      playsInline: v.hasAttribute('playsinline'),
      paused: v.paused,
      readyState: v.readyState,
    })), []
  );

  const imageAudit = safe(() => {
    const imgs = [...document.images];
    let broken = 0;
    let lazyAboveFold = 0;
    let missingDimensions = 0;
    for (const img of imgs) {
      if (img.complete && img.naturalWidth === 0) broken++;
      const r = img.getBoundingClientRect();
      if (img.loading === 'lazy' && r.width > 0 && r.top >= 0 && r.top < viewportHeight) {
        lazyAboveFold++;
      }
      if (!img.hasAttribute('width') && !img.hasAttribute('height') && r.width > 40 && r.height > 40) {
        missingDimensions++;
      }
    }
    return { total: imgs.length, broken, lazyAboveFold, missingDimensions };
  }, null);

  // 5. Color-scheme & Adaptive Dark Mode check
  const colorSchemeMeta = document.querySelector('meta[name="color-scheme"]')?.getAttribute('content') || null;
  const rootColorScheme = safe(() => getComputedStyle(doc).colorScheme, null);

  // 6. Media MIME capabilities & performance timings
  const video = document.createElement('video');
  const observerTypes = safe(() => PerformanceObserver.supportedEntryTypes, []) || [];
  const nav = safe(() => performance.getEntriesByType('navigation')[0], null);

  // 7. Synthesize high-signal warnings
  const warnings = [];
  if (!viewportMetaEl) warnings.push('Missing <meta name="viewport"> tag.');
  if (viewportZoomRestricted) warnings.push('Viewport meta restricts user zoom (user-scalable=no or maximum-scale=1).');
  if (overflowCandidates.length > 0 || doc.scrollWidth > doc.clientWidth + 2) {
    warnings.push(`Horizontal overflow detected (scrollWidth ${doc.scrollWidth}px > clientWidth ${doc.clientWidth}px; ${overflowCandidates.length} candidate elements).`);
  }
  if (stickyBlockers.length > 0) warnings.push(`${stickyBlockers.length} position:sticky element(s) have an overflow-clipping/scrolling ancestor.`);
  if (smallInputs.length > 0) warnings.push(`${smallInputs.length} form control(s) have computed font-size < 16px (iOS Safari focus-zoom risk).`);
  if (autoplayVideosMissingAttrs.length > 0) warnings.push(`${autoplayVideosMissingAttrs.length} autoplay <video> element(s) missing muted or playsinline.`);
  if (imageAudit?.broken) warnings.push(`${imageAudit.broken} broken image(s) (naturalWidth === 0).`);
  if (imageAudit?.lazyAboveFold) warnings.push(`${imageAudit.lazyAboveFold} above-the-fold image(s) use loading="lazy" (LCP risk).`);

  const result = {
    probeVersion: '2.0.0',
    asOf: new Date().toISOString(),
    caution: 'Runtime diagnostics only; feature presence does not replace real iPhone and macOS Safari verification.',
    warnings,
    environment: {
      // safari-audit-ignore: S006
      userAgent: navigator.userAgent,
      secureContext: window.isSecureContext,
      standaloneDisplay: match('(display-mode: standalone)'),
      colorSchemeDark: match('(prefers-color-scheme: dark)'),
      reducedMotion: match('(prefers-reduced-motion: reduce)'),
      moreContrast: match('(prefers-contrast: more)'),
      hoverFine: match('(hover: hover) and (pointer: fine)'),
      coarsePointer: match('(pointer: coarse)'),
      dpr: window.devicePixelRatio,
    },
    viewport: {
      metaContent: viewportContent || null,
      zoomRestricted: viewportZoomRestricted,
      viewportFitCover,
      safeAreaInsets,
      innerWidth: window.innerWidth,
      innerHeight: window.innerHeight,
      htmlClientWidth: doc.clientWidth,
      htmlClientHeight: doc.clientHeight,
      htmlScrollWidth: doc.scrollWidth,
      htmlScrollHeight: doc.scrollHeight,
      // safari-audit-ignore: S013
      visual: vv && {
        width: Math.round(vv.width),
        height: Math.round(vv.height),
        offsetTop: Math.round(vv.offsetTop),
        offsetLeft: Math.round(vv.offsetLeft),
        scale: Number(vv.scale.toFixed(3)),
      },
    },
    colorScheme: {
      meta: colorSchemeMeta,
      computedRoot: rootColorScheme,
    },
    cssSupport: {
      dynamicViewport: supportsCSS('height', '100dvh'),
      smallViewport: supportsCSS('height', '100svh'),
      largeViewport: supportsCSS('height', '100lvh'),
      flex: supportsCSS('display', 'flex'),
      grid: supportsCSS('display', 'grid'),
      subgrid: supportsCSS('grid-template-columns', 'subgrid'),
      container: supportsCSS('container-type', 'inline-size'),
      selectorHas: safe(() => CSS.supports('selector(:has(> span))'), false),
      atScope: safe(() => CSS.supports('selector(:scope)'), false),
      widthStretch: supportsCSS('width', 'stretch'),
      baseSelect: supportsCSS('appearance', 'base-select'),
      backdropFilter: supportsCSS('backdrop-filter', 'blur(10px)'),
      webkitBackdropFilter: supportsCSS('-webkit-backdrop-filter', 'blur(10px)'),
      anchorName: supportsCSS('anchor-name', '--my-anchor'),
      viewTimeline: supportsCSS('animation-timeline', 'view()'),
      colorMix: supportsCSS('color', 'color-mix(in srgb, red 50%, blue)'),
      p3: supportsCSS('color', 'color(display-p3 1 0 0)'),
      gridLanesFitTolerance: supportsCSS('fit-tolerance', '2em'),
      safeAreaCSS: supportsCSS('padding-bottom', 'env(safe-area-inset-bottom)'),
      overflowClip: supportsCSS('overflow', 'clip'),
    },
    jsApis: {
      // safari-audit-ignore: S013
      visualViewport: Boolean(vv),
      intersectionObserver: typeof IntersectionObserver !== 'undefined',
      resizeObserver: typeof ResizeObserver !== 'undefined',
      clipboard: Boolean(navigator.clipboard?.writeText),
      share: typeof navigator.share === 'function',
      webauthn: typeof PublicKeyCredential !== 'undefined',
      serviceWorker: 'serviceWorker' in navigator,
      webGPU: Boolean(navigator.gpu),
      webGL2: Boolean(safe(() => document.createElement('canvas').getContext('webgl2'), null)),
      htmlModelElement: typeof window.HTMLModelElement !== 'undefined',
      indexedDB: typeof indexedDB !== 'undefined',
      storageAccessAPI: typeof document.hasStorageAccess === 'function',
      lcpObserver: observerTypes.includes('largest-contentful-paint'),
      eventTimingObserver: observerTypes.includes('event'),
      performanceObserverTypes: observerTypes,
    },
    media: {
      mp4H264Baseline: safe(() => video.canPlayType('video/mp4; codecs="avc1.42E01E"'), ''),
      mp4Hevc: safe(() => video.canPlayType('video/mp4; codecs="hvc1.1.6.L93.B0"'), ''),
      webmVp9: safe(() => video.canPlayType('video/webm; codecs="vp9"'), ''),
      hls: safe(() => video.canPlayType('application/vnd.apple.mpegurl'), ''),
      av1: safe(() => video.canPlayType('video/mp4; codecs="av01.0.05M.08"'), ''),
    },
    document: {
      hasViewportMeta: Boolean(viewportMetaEl),
      hasLang: Boolean(doc.getAttribute('lang')),
      dir: doc.getAttribute('dir') || 'unspecified',
      images: imageAudit,
      overflowCandidates,
      stickyBlockers,
      smallInputs,
      smallTouchTargets,
      autoplayVideosMissingAttrs,
      sampledElements: Math.min(sampled, 3000),
    },
    timings: nav ? {
      type: nav.type,
      domContentLoadedMs: Math.round(nav.domContentLoadedEventEnd),
      loadEventEndMs: Math.round(nav.loadEventEnd),
      transferBytes: nav.transferSize,
    } : null,
  };

  window.__safariProbeResult = result;
  console.info('[Safari compatibility probe v2.0] result (no form/cookie/PII collected):', result);
  if (warnings.length) {
    console.warn('[Safari probe warnings]', warnings);
  }
  if (overflowCandidates.length) console.table(overflowCandidates);
  if (smallInputs.length) console.table(smallInputs);
  if (stickyBlockers.length) console.table(stickyBlockers);
  return result;
})();
