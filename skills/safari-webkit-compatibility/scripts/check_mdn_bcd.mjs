/** Offline feature metadata lookup (optional dependency).
 * npm install --no-save @mdn/browser-compat-data
 * node scripts/check_mdn_bcd.mjs css.properties.backdrop-filter api.VisualViewport
 * This is NOT a real-browser test, nor guaranteed to have the latest BCD until npm updated. */
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
let bcd;
try { bcd = require('@mdn/browser-compat-data'); }
catch { console.error('Install npm package @mdn/browser-compat-data (no automatic network requests are made).'); process.exit(2); }
const requested = process.argv.slice(2);
if (!requested.length) {
  console.log('Usage: node scripts/check_mdn_bcd.mjs api.VisualViewport css.properties.backdrop-filter');
  process.exit(1);
}
for (const key of requested) {
  let node = bcd;
  for (const part of key.split('.')) node = node?.[part];
  const compat = node?.__compat;
  if (!compat) { console.log(JSON.stringify({feature:key, error:'No BCD match; inspect key path or data version'})); continue; }
  const simplify = (support) => {
    const entries=Array.isArray(support)?support:[support];
    return entries.map(e=>({version_added:e.version_added??null,version_removed:e.version_removed??null,
      partial_implementation:e.partial_implementation??false,flags:e.flags??[],notes:e.notes??null}));
  };
  console.log(JSON.stringify({feature:key, status:compat.status,
    safari:simplify(compat.support?.safari), ios_saf:simplify(compat.support?.safari_ios)},null,2));
}
