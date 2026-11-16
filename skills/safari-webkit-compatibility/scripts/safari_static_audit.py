#!/usr/bin/env python3
"""Offline Safari code smell audit. Hints only, never confirmation of a browser bug.
No external packages; no file uploads or network access. Tested with Python 3.10+.

Usage:
  python3 safari_static_audit.py /path/to/site --json /tmp/safari.json
  python3 safari_static_audit.py . --show-snippets --max-files 3000
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

EXTS={'.html','.htm','.css','.scss','.sass','.less','.js','.jsx','.mjs','.cjs','.ts','.tsx','.vue','.svelte','.astro','.php'}
IGNORE={'.git','.next','node_modules','dist','build','.nuxt','.svelte-kit','coverage','vendor','venv','.venv','.turbo','.cache','.output','.gitlab','target','storage'}
RULES = [
 # key, severity, lang, regex, description, recommendation
 ('S001','high','html',r'(?i)\b(?:user-scalable\s*=\s*["\']?no|maximum-scale\s*=\s*["\']?1(?:\.0)?\b)', 'Mobile zoom appears restricted', 'Avoid disabling pinch zoom; test at enlarged text and pinch zoom.'),
 ('S002','medium','css',r'(?i)(?<![-\w])(?:height|min-height|max-height)\s*:\s*100vh\b', '100vh height requires mobile Safari review', 'Check safe-area/toolbar/keyboard; consider tested svh/dvh progressive enhancement.'),
 ('S003','medium','css',r'(?i)(?<![-\w])(?:width|min-width|max-width)\s*:\s*100vw\b', '100vw can produce overflow', 'Check actual horizontal scroll; width:100% may be safer for content containers.'),
 ('S004','medium','css',r'(?i)overflow(?:-x|-y)?\s*:\s*hidden\b', 'Overflow hidden may affect sticky/scroll', 'Verify overflow chain, keyboard reachability and sticky positioning.'),
 ('S005','low','css',r'(?i)-webkit-overflow-scrolling\s*:\s*touch', 'Legacy scrolling property', 'Review necessity for current Safari; test native scroll behavior before removal.'),
 ('S006','medium','js',r'(?:navigator\.userAgent|navigator\.vendor|navigator\.platform|/Safari/)', 'Browser identification by user agent/platform', 'Use feature detection and operation results instead of Safari UA forks.'),
 ('S007','medium','js',r'addEventListener\s*\(\s*["\'](?:touchmove|touchstart)["\']', 'Touch event handler needs passive/gesture review', 'Confirm passive behavior and no scroll blocking; use Pointer Events when appropriate.'),
 ('S008','medium','js',r'(?:window\.)?onbeforeunload|addEventListener\s*\(\s*["\'](?:beforeunload|unload)["\']', 'Unload lifecycle reliance', 'Check bfcache/background and preserve drafts incrementally; pageshow/visibilitychange.'),
 ('S009','medium','js',r'\b(?:localStorage|sessionStorage)\.(?:setItem|getItem|removeItem)\s*\(', 'Synchronous browser storage access', 'Guard quota/private/eviction exceptions; server-persist critical data.'),
 ('S010','medium','html',r'(?i)<video\b[^>]*\bautoplay\b[^>]*>', 'Autoplay video requires iOS policy check', 'If silent decorative: muted + playsinline + poster/fallback; else user gesture; verify .play().'),
 ('S011','low','css',r'(?i)(?:backdrop-filter|-webkit-backdrop-filter)\s*:', 'Backdrop blur can be GPU-heavy', 'Measure real iPhone scroll/battery; fallback opaque panel; scope large areas.'),
 ('S012','low','css',r'(?i)filter\s*:\s*blur\s*\(\s*(?:[2-9]\d|\d{3,})px\s*\)', 'Large CSS blur may be expensive', 'Review blurred pixel area and WebKit profiler before optimization.'),
 ('S013','medium','js',r'\b(?:window\.)?visualViewport\b', 'visualViewport handling requires lifecycle QA', 'Check null guard, resize+scroll events, rAF throttling, teardown and keyboard.'),
 ('S014','low','css',r'(?i)(?:-webkit-mask|mask-image|clip-path)\s*:', 'Mask/clip needs actual Safari render check', 'Check fallbacks, complex effects, stacking, accessibility.'),
 ('S015','medium','html',r'(?i)<(?:img|iframe)\b[^>]*\bloading\s*=\s*["\']?lazy', 'Lazy loading use needs priority validation', 'Do not lazy-load actual LCP hero; ensure image fallback and dimensions.'),
 ('S016','medium','html',r'(?i)<input\b[^>]*\btype\s*=\s*["\']?number', 'Numeric input semantics review', 'For phone/OTP/ID with leading zeros prefer type=text + inputmode.'),
 ('S017','medium','css',r'(?i)\b(?:font-size)\s*:\s*(?:1[012345])px\b', 'Small font may zoom on mobile focus and harm legibility', 'If form control, consider ≥16px and verify iPhone focus; allow zoom.'),
 ('S018','low','css',r'(?i)will-change\s*:\s*(?:transform|opacity|filter|contents|all)', 'Potential unnecessary compositing budget', 'Scope will-change to proven hot paths and remove afterward.'),
 ('S019','medium','js',r'\b(?:document\.write\s*\(|eval\s*\()', 'Blocking or dynamic code execution', 'Review CSP, parse/initialization and security; avoid risky patterns.'),
 ('S020','medium','html',r'(?i)<iframe\b', 'Third-party embed or iframe needs cross-site review', 'Check sandbox/allow, content sizing, ITP cookies, secure postMessage.'),
 ('S021','medium','css',r'(?i)color-scheme\s*:\s*light\s+dark\b', 'Light+dark advertised: verify true dark theme', 'Ensure explicit dark CSS + controls actually work; relevant for 27.3 beta Adaptive Dark Mode.'),
 ('S022','low','css',r'(?i)appearance\s*:\s*base-select\b', 'Customizable select needs version fallback', 'Safari 27+; test older versions/native select and cross-browser.'),
 ('S023','low','css',r'(?i)flow-tolerance\s*:', 'Deprecated Grid Lanes property name', 'Safari 27.2 renamed flow-tolerance to fit-tolerance; check compatibility targets.'),
 ('S024','medium','html',r'(?i)<script\b[^>]*\bsrc\s*=\s*["\']http://', 'Insecure script dependency', 'HTTPS only; verify CSP and no mixed content.'),
 ('S025','low','js',r'\b(?:webkitRequestFullscreen|webkitEnterFullscreen)\s*\(', 'Legacy WebKit fullscreen method', 'Feature-detect modern fullscreen, respect user activation; real iOS behavior differs.'),
]
HTML_MARKUP={'.html','.htm','.php','.astro','.vue','.svelte'}
CSS_EXT={'.css','.scss','.sass','.less','.vue','.svelte','.astro','.html','.htm','.php','.jsx','.tsx'}
JS_EXT={'.js','.jsx','.mjs','.cjs','.ts','.tsx','.vue','.svelte','.astro','.html','.htm','.php'}
RULE_COMPILED=[(*entry[:3], re.compile(entry[3]), *entry[4:]) for entry in RULES]

def collect_files(root:Path, max_files:int, max_bytes:int):
    files=[]; skipped=Counter()
    if root.is_file():
        return ([root] if root.suffix.lower() in EXTS else []), skipped
    for p in root.rglob('*'):
        if any(component in IGNORE or component.startswith('.') and component not in {'.well-known'} for component in p.relative_to(root).parts[:-1]):
            continue
        if p.is_file() and p.suffix.lower() in EXTS:
            try:
                if p.stat().st_size>max_bytes:
                    skipped['large']+=1; continue
            except OSError:
                skipped['error']+=1; continue
            files.append(p)
            if len(files)>=max_files:
                skipped['limit_reached']+=1;break
    return files,skipped

def audit(root:Path, files, show_snippets:bool):
    findings=[]; html_missing=[]
    for file in files:
        try: content=file.read_text(encoding='utf-8',errors='replace')
        except OSError: continue
        suffix=file.suffix.lower()
        rel=str(file.relative_to(root)) if root.is_dir() else file.name
        lang_groups=set()
        if suffix in HTML_MARKUP:lang_groups.add('html')
        if suffix in CSS_EXT:lang_groups.add('css')
        if suffix in JS_EXT:lang_groups.add('js')
        lines=content.splitlines()
        for number,line in enumerate(lines,1):
            if len(line)>10000: line=line[:10000]
            if line.lstrip().startswith(('//','*','<!--')): continue
            for code,severity,lang,pattern,description,fix in RULE_COMPILED:
                if lang not in lang_groups: continue
                if pattern.search(line):
                    # Recheck autoplay markup attributes on same line; multiline HTML is not fully parsed.
                    if code=='S010' and re.search(r'(?i)\bmuted\b',line) and re.search(r'(?i)\bplaysinline\b',line):
                        continue
                    hit={'code':code,'priority':severity,'confidence':'RISK (heuristic, requires review)',
                         'file':rel,'line':number,'finding':description,'recommendation':fix}
                    if show_snippets: hit['snippet']=line.strip()[:240]
                    findings.append(hit)
        # Avoid false positive on HTML partials. Only full HTML documents with doctype/html tags.
        if suffix in ('.html','.htm') and re.search(r'(?i)<!doctype\s+html|<html\b',content):
            if not re.search(r'(?i)<meta\b[^>]*name\s*=\s*["\']?viewport',content):
                html_missing.append({'code':'S026','priority':'medium','confidence':'RISK (heuristic, requires review)',
                 'file':rel,'line':1,'finding':'Full HTML document missing viewport meta',
                 'recommendation':'For mobile use width=device-width, initial-scale=1; add viewport-fit=cover only if intended.'})
    findings+=html_missing
    findings.sort(key=lambda x:(x['file'],x['line'],x['code']))
    return findings

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path',nargs='?',default='.',help='Web project directory or file')
    parser.add_argument('--json',dest='json_path',help='Write JSON report to path')
    parser.add_argument('--show-snippets',action='store_true',help='Include matched source snippets; may disclose sensitive code')
    parser.add_argument('--max-files',type=int,default=5000)
    parser.add_argument('--max-bytes',type=int,default=2_000_000,help='Max bytes per source file')
    args=parser.parse_args()
    root=Path(args.path).expanduser().resolve()
    if not root.exists(): parser.error('Path does not exist')
    if args.max_files<1 or args.max_bytes<1: parser.error('max-files and max-bytes must be positive')
    files,skipped=collect_files(root,args.max_files,args.max_bytes)
    findings=audit(root,files,args.show_snippets)
    counts=Counter(f['priority'] for f in findings)
    result={'tool':'Safari heuristic static audit','created':str(date.today()),'skill_revision':'2026-11-16',
       'project':str(root),'scanned_files':len(files),'skipped':dict(skipped),'findings_total':len(findings),
       'severity_counts':dict(counts),'limitations':[
        'Findings are RISK signals, not confirmed Safari defects.',
        'Line-oriented regex is not AST parsing; misses multiline syntax, dynamic code and CSS-in-JS.',
        'Cannot verify Safari versions, rendering, functionality, performance or privacy conditions.',
        'Only actual Safari on relevant Apple devices can confirm release compatibility.'
       ],'findings':findings}
    if args.json_path:
        out=Path(args.json_path).expanduser(); out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'Safari static audit (RISK only) • scanned {len(files)} files • {len(findings)} findings')
    for p in ('high','medium','low'):print(f'  {p}: {counts[p]}')
    print('  WARNING: no actual Safari tests performed; do not claim compatibility based on this report.')
    print('  Top 25 findings:')
    for item in findings[:25]:print(f"  {item['file']}:{item['line']} {item['code']} [{item['priority']}] {item['finding']}")
    if len(findings)>25:print(f'  ... +{len(findings)-25} findings (use --json)')
    if args.json_path:print(f'  JSON: {args.json_path}')
    return 0
if __name__=='__main__':sys.exit(main())
