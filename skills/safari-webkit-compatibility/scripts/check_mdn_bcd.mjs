#!/usr/bin/env node
/** Offline Safari/WebKit feature compatibility lookup (v2.0).
 *
 * Uses @mdn/browser-compat-data when installed locally (`npm install --no-save @mdn/browser-compat-data`).
 * When @mdn/browser-compat-data is not installed, supports an offline curated fallback register
 * for high-risk Safari 15-27 features (--builtin or automatic fallback with clear source label).
 * Performs zero automatic network requests.
 *
 * Usage:
 *   node scripts/check_mdn_bcd.mjs css.properties.backdrop-filter api.VisualViewport
 *   node scripts/check_mdn_bcd.mjs --target 18.6 --format table css.properties.appearance.base-select api.VisualViewport
 *   node scripts/check_mdn_bcd.mjs --search backdrop
 *   node scripts/check_mdn_bcd.mjs --target 26.6 --strict css.properties.fit-tolerance
 */
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);

// Curated offline baseline aligned with references/01-versions-and-support.md & 19-compatibility-feature-register.md
// Verified against Apple Safari / WebKit release notes as of 2026-11-16.
const BUILTIN_SAFARI_DB = {
  'css.properties.backdrop-filter': {
    safari: [{ version_added: '9', prefix: '-webkit-', notes: 'Unprefixed supported in Safari 18+; keep -webkit-backdrop-filter for Safari <18.' }],
    safari_ios: [{ version_added: '9', prefix: '-webkit-', notes: 'Unprefixed supported in Safari iOS 18+; profile GPU cost on iPhone.' }],
    status: { standard_track: true, experimental: false, deprecated: false },
  },
  'css.types.length.dvh': {
    safari: [{ version_added: '15.4' }],
    safari_ios: [{ version_added: '15.4', notes: 'Tracks dynamic browser chrome; pair with 100vh fallback for Safari <15.4.' }],
    status: { standard_track: true, experimental: false, deprecated: false },
  },
  'css.types.length.svh': {
    safari: [{ version_added: '15.4' }],
    safari_ios: [{ version_added: '15.4', notes: 'Small viewport height with visible chrome; avoids vertical jump on scroll.' }],
    status: { standard_track: true, experimental: false, deprecated: false },
  },
  'css.properties.overflow.clip': {
    safari: [{ version_added: '16' }],
    safari_ios: [{ version_added: '16', notes: 'Preserves position: sticky descendants unlike overflow: hidden.' }],
    status: { standard_track: true, experimental: false, deprecated: false },
  },
  'css.selectors.has': {
    safari: [{ version_added: '15.4' }],
    safari_ios: [{ version_added: '15.4' }],
    status: { standard_track: true, experimental: false, deprecated: false },
  },
  'css.at-rules.container': {
    safari: [{ version_added: '16' }],
    safari_ios: [{ version_added: '16' }],
    status: { standard_track: true, experimental: false, deprecated: false },
  },
  'css.properties.color-mix': {
    safari: [{ version_added: '16.2' }],
    safari_ios: [{ version_added: '16.2' }],
    status: { standard_track: true, experimental: false, deprecated: false },
  },
  'css.properties.appearance.base-select': {
    safari: [{ version_added: '27.0', notes: 'Safari 27+ customizable native <select>; ::field-content added in 27.2. Provide @supports fallback.' }],
    safari_ios: [{ version_added: '27.0', notes: 'Provide standard native <select> fallback for Safari <=26.' }],
    status: { standard_track: true, experimental: true, deprecated: false },
  },
  'css.properties.width.stretch': {
    safari: [{ version_added: '27.0', notes: 'Unprefixed CSS stretch sizing landed in Safari 27.0.' }],
    safari_ios: [{ version_added: '27.0' }],
    status: { standard_track: true, experimental: false, deprecated: false },
  },
  'css.properties.fit-tolerance': {
    safari: [{ version_added: '27.2', notes: 'Renamed from flow-tolerance in Safari 27.2; provide Grid/Flex fallback.' }],
    safari_ios: [{ version_added: '27.2' }],
    status: { standard_track: true, experimental: true, deprecated: false },
  },
  'css.properties.flow-tolerance': {
    safari: [{ version_added: '27.0', version_removed: null, notes: 'Deprecated alias in Safari 27.2; migrate to fit-tolerance.' }],
    safari_ios: [{ version_added: '27.0', version_removed: null, notes: 'Deprecated alias in Safari 27.2; migrate to fit-tolerance.' }],
    status: { standard_track: false, experimental: true, deprecated: true },
  },
  'css.properties.anchor-name': {
    safari: [{ version_added: '26.0', notes: 'Verify exact anchor positioning subset on target Safari version.' }],
    safari_ios: [{ version_added: '26.0' }],
    status: { standard_track: true, experimental: false, deprecated: false },
  },
  'html.elements.model': {
    safari: [{ version_added: '27.0', notes: 'Native 3D <model> element in Safari 27+; provide poster/fallback for non-WebKit and older Safari.' }],
    safari_ios: [{ version_added: '27.0' }],
    status: { standard_track: true, experimental: true, deprecated: false },
  },
  'api.VisualViewport': {
    safari: [{ version_added: '13' }],
    safari_ios: [{ version_added: '13', notes: 'Listen to both resize and scroll, throttle with rAF, and guard null.' }],
    status: { standard_track: true, experimental: false, deprecated: false },
  },
  'api.LargestContentfulPaint': {
    safari: [{ version_added: '26.2', notes: 'Check PerformanceObserver.supportedEntryTypes before observing on Safari <26.2.' }],
    safari_ios: [{ version_added: '26.2' }],
    status: { standard_track: true, experimental: false, deprecated: false },
  },
  'api.PerformanceEventTiming': {
    safari: [{ version_added: '26.2', notes: 'Enables INP measurement in Safari 26.2+.' }],
    safari_ios: [{ version_added: '26.2' }],
    status: { standard_track: true, experimental: false, deprecated: false },
  },
  'api.Navigator.gpu': {
    safari: [{ version_added: '26.0', notes: 'Hardware and OS dependent; always feature-detect and requestAdapter() with WebGL2/2D fallback.' }],
    safari_ios: [{ version_added: '26.0' }],
    status: { standard_track: true, experimental: false, deprecated: false },
  },
  'api.DevicePosture': {
    safari: [{ version_added: false, flags: [{ name: 'Device Posture API', type: 'preference' }], notes: 'Flagged preview in Safari 27.1; do not rely on it in production.' }],
    safari_ios: [{ version_added: false, flags: [{ name: 'Device Posture API', type: 'preference' }], notes: 'Flagged preview for iPhone Duo in Safari 27.1.' }],
    status: { standard_track: true, experimental: true, deprecated: false },
  },
  'api.BeforeInstallPromptEvent': {
    safari: [{ version_added: false, notes: 'Not supported in Safari/WebKit.' }],
    safari_ios: [{ version_added: false, notes: 'Not supported on iOS Safari; use optional Share -> Add to Home Screen instructions.' }],
    status: { standard_track: false, experimental: true, deprecated: false },
  },
  'api.InstallEvent.addRoutes': {
    safari: [{ version_added: '27.0', notes: 'Service Worker static routing API; progressive enhancement only.' }],
    safari_ios: [{ version_added: '27.0' }],
    status: { standard_track: true, experimental: false, deprecated: false },
  },
  'api.PushManager': {
    safari: [{ version_added: '16', notes: 'Requires user gesture and visible notification on push receipt.' }],
    safari_ios: [{ version_added: '16.4', notes: 'Requires installed Home Screen web app on iOS/iPadOS; unavailable in ordinary Safari tab.' }],
    status: { standard_track: true, experimental: false, deprecated: false },
  },
  'api.Document.hasStorageAccess': {
    safari: [{ version_added: '11.1', notes: 'Storage Access API for cross-site embeds under ITP.' }],
    safari_ios: [{ version_added: '11.3' }],
    status: { standard_track: true, experimental: false, deprecated: false },
  },
};

function parseVersion(v) {
  if (v === true) return 0;
  if (v === false || v == null) return null;
  const cleaned = String(v).replace(/^[≤<=]+/, '');
  const num = Number.parseFloat(cleaned);
  return Number.isFinite(num) ? num : null;
}

function simplifySupport(support) {
  if (!support) return [{ version_added: null, version_removed: null, partial_implementation: false, flags: [], prefix: null, notes: null }];
  const entries = Array.isArray(support) ? support : [support];
  return entries.map((e) => ({
    version_added: e?.version_added ?? null,
    version_removed: e?.version_removed ?? null,
    partial_implementation: Boolean(e?.partial_implementation),
    flags: e?.flags ?? [],
    prefix: e?.prefix ?? null,
    notes: e?.notes ?? null,
  }));
}

function evaluateTarget(entries, targetVer) {
  if (targetVer === null) return null;
  let best = 'UNSUPPORTED';
  for (const e of entries) {
    const added = parseVersion(e.version_added);
    const removed = parseVersion(e.version_removed);
    if (added === null) {
      if (e.flags && e.flags.length > 0 && best === 'UNSUPPORTED') best = 'FLAG_ONLY';
      continue;
    }
    if (removed !== null && targetVer >= removed) continue;
    if (targetVer >= added) {
      if (e.flags && e.flags.length > 0) {
        if (best === 'UNSUPPORTED') best = 'FLAG_ONLY';
      } else if (e.partial_implementation || e.prefix) {
        if (best !== 'SUPPORTED') best = 'PARTIAL_OR_PREFIXED';
      } else {
        best = 'SUPPORTED';
      }
    }
  }
  return best;
}

function loadBcd(forceBuiltin) {
  if (forceBuiltin) return { bcd: null, source: 'builtin-curated-2026-11-16' };
  try {
    const bcd = require('@mdn/browser-compat-data');
    const ver = bcd?.__meta?.version || 'unknown';
    return { bcd, source: `@mdn/browser-compat-data@${ver}` };
  } catch {
    return { bcd: null, source: 'builtin-curated-fallback (install @mdn/browser-compat-data for full MDN BCD)' };
  }
}

function searchBcd(bcd, query, limit = 30) {
  const q = query.toLowerCase();
  const matches = [];
  if (!bcd) {
    for (const key of Object.keys(BUILTIN_SAFARI_DB)) {
      if (key.toLowerCase().includes(q)) matches.push(key);
    }
    return matches.slice(0, limit);
  }
  const walk = (node, prefix) => {
    if (!node || typeof node !== 'object' || matches.length >= limit) return;
    for (const [k, v] of Object.entries(node)) {
      if (k === '__compat' || k === '__meta') continue;
      const next = prefix ? `${prefix}.${k}` : k;
      if (v && typeof v === 'object') {
        if (v.__compat && next.toLowerCase().includes(q)) {
          matches.push(next);
          if (matches.length >= limit) return;
        }
        walk(v, next);
      }
    }
  };
  walk(bcd, '');
  return matches;
}

function lookupFeature(bcd, key) {
  if (bcd) {
    let node = bcd;
    for (const part of key.split('.')) node = node?.[part];
    if (node?.__compat) {
      return {
        matched: true,
        source: 'mdn-bcd',
        status: node.__compat.status || null,
        safari: simplifySupport(node.__compat.support?.safari),
        ios_saf: simplifySupport(node.__compat.support?.safari_ios),
      };
    }
  }
  if (BUILTIN_SAFARI_DB[key]) {
    const entry = BUILTIN_SAFARI_DB[key];
    return {
      matched: true,
      source: 'builtin-curated',
      status: entry.status,
      safari: simplifySupport(entry.safari),
      ios_saf: simplifySupport(entry.safari_ios),
    };
  }
  return { matched: false };
}

function printUsage() {
  console.log([
    'Usage:',
    '  node scripts/check_mdn_bcd.mjs [--target 27.2] [--format json|table] [--strict] [--builtin] <feature.key ...>',
    '  node scripts/check_mdn_bcd.mjs --search <keyword>',
    '',
    'Examples:',
    '  node scripts/check_mdn_bcd.mjs --target 18.6 --format table css.properties.appearance.base-select api.VisualViewport',
    '  node scripts/check_mdn_bcd.mjs --search tolerance',
  ].join('\n'));
}

const args = process.argv.slice(2);
let targetStr = null;
let format = 'json';
let strict = false;
let forceBuiltin = false;
let searchTerm = null;
const keys = [];

for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === '--help' || a === '-h') {
    printUsage();
    process.exit(0);
  } else if (a === '--target' && args[i + 1]) {
    targetStr = args[++i];
  } else if (a === '--format' && args[i + 1]) {
    format = args[++i];
  } else if (a === '--strict') {
    strict = true;
  } else if (a === '--builtin') {
    forceBuiltin = true;
  } else if (a === '--search' && args[i + 1]) {
    searchTerm = args[++i];
  } else if (!a.startsWith('-')) {
    keys.push(a);
  }
}

const { bcd, source } = loadBcd(forceBuiltin);

if (searchTerm) {
  const found = searchBcd(bcd, searchTerm);
  console.log(JSON.stringify({ source, query: searchTerm, count: found.length, matches: found }, null, 2));
  process.exit(0);
}

if (!keys.length) {
  printUsage();
  process.exit(1);
}

const targetVer = targetStr ? parseVersion(targetStr) : null;
const rows = [];
let hasStrictFailure = false;

for (const key of keys) {
  const res = lookupFeature(bcd, key);
  if (!res.matched) {
    rows.push({
      feature: key,
      source,
      error: bcd
        ? 'No BCD match; try --search <keyword>'
        : 'Not in built-in register; install @mdn/browser-compat-data or try --search <keyword>',
    });
    if (strict) hasStrictFailure = true;
    continue;
  }
  const safariVerdict = evaluateTarget(res.safari, targetVer);
  const iosVerdict = evaluateTarget(res.ios_saf, targetVer);
  if (strict && targetVer !== null) {
    if (safariVerdict === 'UNSUPPORTED' || safariVerdict === 'FLAG_ONLY' || iosVerdict === 'UNSUPPORTED' || iosVerdict === 'FLAG_ONLY') {
      hasStrictFailure = true;
    }
  }
  rows.push({
    feature: key,
    source: res.source === 'mdn-bcd' ? source : `${res.source} (2026-11-16)`,
    target: targetStr,
    verdict: targetVer !== null ? { safari: safariVerdict, ios_saf: iosVerdict } : undefined,
    status: res.status,
    safari: res.safari,
    ios_saf: res.ios_saf,
  });
}

if (format === 'table') {
  console.log(`Source: ${source}${targetStr ? ` | Target Safari: ${targetStr}` : ''}`);
  console.log('Feature | Safari | iOS Safari | Target Verdict');
  console.log('---|---|---|---');
  for (const r of rows) {
    if (r.error) {
      console.log(`${r.feature} | ERROR | ERROR | ${r.error}`);
      continue;
    }
    const sAdd = r.safari.map((e) => (e.flags?.length ? 'flag' : String(e.version_added))).join(', ');
    const iAdd = r.ios_saf.map((e) => (e.flags?.length ? 'flag' : String(e.version_added))).join(', ');
    const verdict = r.verdict ? `mac:${r.verdict.safari} / ios:${r.verdict.ios_saf}` : '-';
    console.log(`${r.feature} | ${sAdd} | ${iAdd} | ${verdict}`);
  }
} else {
  console.log(JSON.stringify(rows.length === 1 ? rows[0] : { source, target: targetStr, results: rows }, null, 2));
}

process.exit(hasStrictFailure ? 1 : 0);
