#!/usr/bin/env python3
"""Offline Safari & WebKit static compatibility and build-config audit (v2.0).

Heuristic code & configuration scanner. Hints only — never confirmation of a
browser bug. Uses Python 3.10+ standard library only; performs no network
requests, no code execution, and no project file mutations.

Usage:
  python3 safari_static_audit.py /path/to/site --json /tmp/safari.json
  python3 safari_static_audit.py . --format markdown --out /tmp/safari.md
  python3 safari_static_audit.py . --format sarif --out /tmp/safari.sarif
  python3 safari_static_audit.py . --target-safari 18.6 --fail-on high
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

SKILL_VERSION = '2.0.0'
SKILL_REVISION = '2026-12-03'

SOURCE_EXTS = {
    '.html', '.htm', '.css', '.scss', '.sass', '.less',
    '.js', '.jsx', '.mjs', '.cjs', '.ts', '.tsx',
    '.vue', '.svelte', '.astro', '.php',
}
CONFIG_FILES = {
    'package.json', '.browserslistrc', 'browserslist',
    'tsconfig.json', 'vite.config.ts', 'vite.config.js', 'vite.config.mjs',
    'postcss.config.js', 'postcss.config.cjs', 'postcss.config.mjs',
    'next.config.js', 'next.config.mjs', 'next.config.ts',
    'manifest.json', 'manifest.webmanifest', 'site.webmanifest',
}
IGNORE_DIRS = {
    '.git', '.next', 'node_modules', 'dist', 'build', '.nuxt', '.svelte-kit',
    'coverage', 'vendor', 'venv', '.venv', '.turbo', '.cache', '.output',
    '.gitlab', 'target', 'storage', '__pycache__', '.playwright-cli',
    'playwright-report', 'playwright-report-safari',
}

HTML_MARKUP = {'.html', '.htm', '.php', '.astro', '.vue', '.svelte', '.jsx', '.tsx'}
CSS_EXT = {'.css', '.scss', '.sass', '.less', '.vue', '.svelte', '.astro', '.html', '.htm', '.php', '.jsx', '.tsx'}
JS_EXT = {'.js', '.jsx', '.mjs', '.cjs', '.ts', '.tsx', '.vue', '.svelte', '.astro', '.html', '.htm', '.php'}
MARKUP_CLASS_EXT = {'.html', '.htm', '.php', '.astro', '.vue', '.svelte', '.jsx', '.tsx'}

SEVERITY_ORDER = {'high': 0, 'medium': 1, 'low': 2}
PRIORITY_TO_P = {'high': 'P1', 'medium': 'P2', 'low': 'P3'}

# Line-based rules: (code, severity, lang_group, regex, description, recommendation, reference)
LINE_RULES: list[tuple[str, str, str, str, str, str, str]] = [
    (
        'S001', 'high', 'html',
        r'(?i)\b(?:user-scalable\s*=\s*["\']?(?:no|0)|maximum-scale\s*=\s*["\']?1(?:\.0)?\b)',
        'Mobile pinch-zoom appears restricted in viewport meta',
        'Remove user-scalable=no and restrictive maximum-scale; verify 200% zoom and legible form inputs.',
        'references/04-viewport-scroll-and-keyboard.md',
    ),
    (
        'S002', 'medium', 'css',
        r'(?i)(?<![-\w])(?:height|min-height|max-height)\s*:\s*100vh\b',
        '100vh height without adjacent svh/dvh progressive fallback',
        'Pair 100vh fallback with 100svh (static hero) or 100dvh (dynamic chrome) and test toolbar + keyboard.',
        'references/04-viewport-scroll-and-keyboard.md',
    ),
    (
        'S003', 'medium', 'css',
        r'(?i)(?<![-\w])(?:width|min-width|max-width)\s*:\s*100vw\b',
        '100vw can cause horizontal overflow on Safari',
        'Check horizontal scroll on 320-390px and macOS scrollbars; prefer width: 100% for content containers.',
        'references/03-css-and-rendering.md',
    ),
    (
        'S004', 'medium', 'css',
        r'(?i)(?<![-\w])overflow(?:-x|-y)?\s*:\s*hidden\b',
        'overflow: hidden may break position: sticky or clip focus rings',
        'Prefer overflow: clip (when supported with fallback) or fix flex/grid child min-width: 0.',
        'references/03-css-and-rendering.md',
    ),
    (
        'S005', 'low', 'css',
        r'(?i)-webkit-overflow-scrolling\s*:\s*touch',
        'Legacy -webkit-overflow-scrolling: touch property',
        'Redundant in modern Safari; verify native momentum scrolling before keeping or removing.',
        'references/04-viewport-scroll-and-keyboard.md',
    ),
    (
        'S006', 'medium', 'js',
        r'(?:navigator\.userAgent|navigator\.vendor|navigator\.platform|/Safari/)',
        'Browser detection via userAgent/vendor/platform',
        'Replace UA branching with CSS.supports / JS feature detection and handled Promise results.',
        'references/05-javascript-and-apis.md',
    ),
    (
        'S007', 'medium', 'js',
        r'addEventListener\s*\(\s*["\'](?:touchmove|touchstart)["\']',
        'Touch event listener requires passive/scroll-blocking review',
        'Pass { passive: true } unless preventDefault() is strictly required; consider Pointer Events.',
        'references/06-input-forms-and-interaction.md',
    ),
    (
        'S008', 'medium', 'js',
        r'(?:window\.)?on(?:before)?unload\b|addEventListener\s*\(\s*["\'](?:beforeunload|unload)["\']',
        'Reliance on unload/beforeunload hurts Safari bfcache and iOS app suspension',
        'Persist state incrementally and use pagehide, pageshow (event.persisted), and visibilitychange.',
        'references/05-javascript-and-apis.md',
    ),
    (
        'S009', 'medium', 'js',
        r'\b(?:localStorage|sessionStorage)\.(?:setItem|getItem|removeItem|clear)\s*\(',
        'Synchronous Web Storage call needs exception and eviction handling',
        'Wrap in try/catch for quota/Private Browsing errors; server-persist critical user data.',
        'references/09-pwa-storage-and-lifecycle.md',
    ),
    (
        'S011', 'low', 'css',
        r'(?i)(?<![-\w])backdrop-filter\s*:',
        'backdrop-filter can be GPU-heavy and may need -webkit-backdrop-filter for older Safari',
        'Provide opaque fallback before @supports, include -webkit-backdrop-filter if legacy targets apply, and profile iPhone scroll.',
        'references/03-css-and-rendering.md',
    ),
    (
        'S012', 'low', 'css',
        r'(?i)(?<![-\w])filter\s*:\s*blur\s*\(\s*(?:[2-9]\d|\d{3,})px\s*\)',
        'Large CSS blur radius (>=20px) can cause high GPU/battery cost on iPhone',
        'Profile with Web Inspector Timelines; limit blurred area or use pre-blurred static assets.',
        'references/12-performance.md',
    ),
    (
        'S013', 'medium', 'js',
        r'\b(?:window\.)?visualViewport\b',
        'visualViewport usage requires null-guard, resize+scroll sync, rAF throttle and cleanup',
        'Guard null, listen to resize and scroll, throttle with rAF, and remove listeners on unmount.',
        'references/04-viewport-scroll-and-keyboard.md',
    ),
    (
        'S014', 'low', 'css',
        r'(?i)(?<![-\w])(?:-webkit-mask(?:-image)?|mask-image|clip-path)\s*:',
        'CSS mask/clip-path requires real Safari visual and prefix verification',
        'Keep -webkit-mask-image alongside mask-image if older targets apply; verify stacking and contrast.',
        'references/03-css-and-rendering.md',
    ),
    (
        'S017', 'medium', 'css',
        r'(?i)\bfont-size\s*:\s*(?:[1-9]|1[0-5])(?:\.\d+)?px\b',
        'Small font-size (<16px) can trigger iOS Safari auto-zoom when applied to form inputs',
        'Ensure input/select/textarea controls use >=16px CSS font-size on mobile rather than disabling zoom.',
        'references/06-input-forms-and-interaction.md',
    ),
    (
        'S018', 'low', 'css',
        r'(?i)(?<![-\w])will-change\s*:\s*(?:transform|opacity|filter|contents|all)\b',
        'Broad will-change may inflate WebKit compositor layer memory',
        'Apply will-change only to proven hot animations and remove once idle; avoid global translateZ(0).',
        'references/12-performance.md',
    ),
    (
        'S019', 'medium', 'js',
        r'\b(?:document\.write\s*\(|eval\s*\()',
        'Blocking document.write() or dynamic eval() risks CSP failure and slow Safari parsing',
        'Replace with standard DOM APIs and verify Content-Security-Policy compatibility.',
        'references/08-privacy-auth-and-security.md',
    ),
    (
        'S021', 'medium', 'css',
        r'(?i)(?<![-\w])color-scheme\s*:\s*light\s+dark\b',
        'color-scheme: light dark declared — ensure full dark theme exists',
        'Verify form controls, logos, and text contrast in dark mode; false declaration also suppresses Safari 27.3 beta Adaptive Dark Mode.',
        'references/03-css-and-rendering.md',
    ),
    (
        'S022', 'low', 'css',
        r'(?i)(?<![-\w])appearance\s*:\s*base-select\b',
        'Customizable select (appearance: base-select) requires Safari 27+ fallback',
        'Gate inside @supports (appearance: base-select) and verify native <select> usability on Safari <=26.',
        'references/01-versions-and-support.md',
    ),
    (
        'S023', 'low', 'css',
        r'(?i)(?<![-\w])flow-tolerance\s*:',
        'Deprecated Grid Lanes property flow-tolerance',
        'Safari 27.2 renamed flow-tolerance to fit-tolerance; update property and supply Grid/Flex fallback.',
        'references/01-versions-and-support.md',
    ),
    (
        'S025', 'low', 'js',
        r'\b(?:webkitRequestFullscreen|webkitEnterFullscreen)\s*\(',
        'Legacy WebKit fullscreen API detected',
        'Feature-detect standard requestFullscreen() first with fallback and respect transient user activation.',
        'references/07-media-and-graphics.md',
    ),
    (
        'S027', 'high', 'js',
        r'new\s+Date\s*\(\s*["\']\d{4}[-/]\d{1,2}[-/]\d{1,2}\s+\d{1,2}:\d{2}',
        'Non-ISO space-separated date string produces Invalid Date in Safari/WebKit',
        'Use strict ISO 8601 format with "T" separator (e.g. "2026-12-03T12:00:00Z") or numeric Date constructor.',
        'references/06-input-forms-and-interaction.md',
    ),
    (
        'S029', 'medium', 'class',
        r'\b(?:min-h-screen|h-screen|max-h-screen)\b',
        'Tailwind *-screen height utility compiles to 100vh on iOS Safari',
        'Use min-h-dvh / h-dvh or min-h-svh / h-svh (with 100vh fallback if Safari <15.4 is targeted).',
        'references/04-viewport-scroll-and-keyboard.md',
    ),
    (
        'S031', 'medium', 'css',
        r'(?i)(?<![-\w])background-attachment\s*:\s*fixed\b',
        'background-attachment: fixed is ignored or janky on iOS Safari',
        'Use a fixed pseudo-element/layer or scroll background fallback for touch viewports.',
        'references/03-css-and-rendering.md',
    ),
    (
        'S032', 'high', 'css',
        r'(?i)-webkit-text-size-adjust\s*:\s*none\b',
        '-webkit-text-size-adjust: none prevents accessible text scaling in Safari',
        'Use -webkit-text-size-adjust: 100% (or omit) so users can scale text cleanly.',
        'references/10-accessibility-and-internationalization.md',
    ),
    (
        'S033', 'medium', 'js',
        r'\bbeforeinstallprompt\b',
        'Reliance on beforeinstallprompt (unsupported in Safari/WebKit)',
        'Do not gate PWA usage on beforeinstallprompt; provide optional Safari Share -> Add to Home Screen guidance.',
        'references/09-pwa-storage-and-lifecycle.md',
    ),
    (
        'S034', 'high', 'js',
        r'(?i)SameSite\s*=\s*None(?![^"\'\n;]*Secure)',
        'SameSite=None cookie without Secure attribute is rejected by Safari',
        'Always include Secure with SameSite=None over HTTPS and verify first-party flows under ITP.',
        'references/08-privacy-auth-and-security.md',
    ),
    (
        'S035', 'medium', 'js',
        r'\bnew\s+(?:window\.)?AudioContext\s*\(',
        'AudioContext requires user activation unlock and resume() handling on iOS Safari',
        'Create or resume() AudioContext synchronously inside a user tap/click handler and handle suspended state.',
        'references/07-media-and-graphics.md',
    ),
    (
        'S036', 'medium', 'css',
        r'(?i)(?<![-\w])-webkit-transform\s*:\s*translateZ\s*\(\s*0\s*\)',
        'Forced GPU layer via -webkit-transform: translateZ(0)',
        'Remove blanket GPU promotion hacks; they increase iPhone memory pressure and can blur text.',
        'references/03-css-and-rendering.md',
    ),
    (
        'S037', 'low', 'js',
        r'\bnavigator\.clipboard\.(?:writeText|write|readText|read)\s*\(',
        'Clipboard API requires HTTPS, transient user activation, and Promise rejection handling in Safari',
        'Invoke directly inside click handler (before async fetch), check isSecureContext, and provide manual copy fallback.',
        'references/05-javascript-and-apis.md',
    ),
    (
        'S038', 'low', 'js',
        r'\.showPicker\s*\(',
        'HTMLInputElement.showPicker() needs feature detection and Safari user-activation fallback',
        'Guard typeof input.showPicker === "function" inside try/catch and preserve native input focus.',
        'references/06-input-forms-and-interaction.md',
    ),
]

COMPILED_LINE_RULES = [
    (code, sev, lang, re.compile(pattern), desc, fix, ref)
    for code, sev, lang, pattern, desc, fix, ref in LINE_RULES
]

IGNORE_DIRECTIVE_RE = re.compile(r'safari-audit-ignore(?:\s*:\s*([A-Za-z0-9_,\s-]+))?')

# Multiline tag patterns for HTML/JSX/Vue/Svelte/Astro
TAG_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ('video', re.compile(r'(?is)<video\b[^>]*>')),
    ('input', re.compile(r'(?is)<input\b[^>]*>')),
    ('iframe', re.compile(r'(?is)<iframe\b[^>]*>')),
    ('script', re.compile(r'(?is)<script\b[^>]*>')),
    ('lazy_media', re.compile(r'(?is)<(?:img|iframe)\b[^>]*\bloading\s*=\s*["\'{]?\s*lazy\b[^>]*>')),
    ('meta_viewport', re.compile(r'(?is)<meta\b[^>]*\bname\s*=\s*["\']?viewport["\']?[^>]*>')),
]

LEGACY_VH_OVERRIDE_RE = re.compile(r'(?i)(?:height|min-height|max-height)\s*:\s*100(?:svh|dvh|lvh)\b')
SAFE_AREA_USAGE_RE = re.compile(r'(?i)env\(\s*safe-area-inset-(?:top|right|bottom|left)')
TAILWIND_DVH_RE = re.compile(r'\b(?:min-h-(?:dvh|svh|lvh)|h-(?:dvh|svh|lvh)|max-h-(?:dvh|svh|lvh))\b')
SMALL_INPUT_TW_RE = re.compile(r'\btext-(?:xs|sm|\[(?:1[0-5]|[1-9])px\])\b')


def parse_safari_version(version_str: str) -> float:
    m = re.search(r'(\d+(?:\.\d+)?)', version_str)
    return float(m.group(1)) if m else 27.2


def collect_files(
    root: Path,
    max_files: int,
    max_bytes: int,
    extra_excludes: set[str] | None = None,
) -> tuple[list[Path], list[Path], Counter[str]]:
    source_files: list[Path] = []
    config_files: list[Path] = []
    skipped: Counter[str] = Counter()
    excludes = IGNORE_DIRS | (extra_excludes or set())

    if root.is_file():
        if root.name in CONFIG_FILES:
            return [], [root], skipped
        return ([root] if root.suffix.lower() in SOURCE_EXTS else []), [], skipped

    for p in sorted(root.rglob('*')):
        rel_parts = p.relative_to(root).parts
        parent_parts = rel_parts[:-1]
        if any(
            part in excludes or (part.startswith('.') and part not in {'.well-known'})
            for part in parent_parts
        ):
            continue
        if not p.is_file():
            continue

        is_config = p.name in CONFIG_FILES and len(rel_parts) <= 3
        is_source = p.suffix.lower() in SOURCE_EXTS

        if not (is_config or is_source):
            continue

        try:
            size = p.stat().st_size
            if size > max_bytes:
                skipped['large'] += 1
                continue
        except OSError:
            skipped['error'] += 1
            continue

        if is_config:
            config_files.append(p)
        if is_source:
            if len(source_files) >= max_files:
                skipped['limit_reached'] += 1
                continue
            source_files.append(p)

    return source_files, config_files, skipped


def line_number_at(content: str, offset: int) -> int:
    return content.count('\n', 0, offset) + 1


def extract_ignored_codes(line: str, prev_line: str = '') -> set[str] | None:
    """Return None if no ignore directive, empty set for wildcard ignore, or set of rule codes."""
    codes: set[str] = set()
    found = False
    for text in (line, prev_line):
        m = IGNORE_DIRECTIVE_RE.search(text)
        if m:
            found = True
            raw = m.group(1)
            if not raw or not raw.strip():
                return set()  # ignore all rules on this line
            for token in re.split(r'[,\s]+', raw.strip()):
                if token:
                    codes.add(token.upper())
    return codes if found else None


def is_suppressed(code: str, ignored: set[str] | None) -> bool:
    if ignored is None:
        return False
    return len(ignored) == 0 or code.upper() in ignored


def make_finding(
    code: str,
    priority: str,
    rel: str,
    line: int,
    finding: str,
    recommendation: str,
    reference: str,
    snippet: str | None = None,
) -> dict[str, Any]:
    hit: dict[str, Any] = {
        'code': code,
        'priority': priority,
        'p_level': PRIORITY_TO_P[priority],
        'confidence': 'RISK (heuristic, requires review)',
        'file': rel,
        'line': line,
        'finding': finding,
        'recommendation': recommendation,
        'reference': reference,
    }
    if snippet is not None:
        hit['snippet'] = snippet.strip()[:240]
    return hit


def audit_multiline_tags(
    content: str,
    lines: list[str],
    rel: str,
    show_snippets: bool,
    project_has_safe_area: bool,
) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []

    for kind, pattern in TAG_PATTERNS:
        for match in pattern.finditer(content):
            tag_text = match.group(0)
            line_no = line_number_at(content, match.start())
            prev_line = lines[line_no - 2] if line_no >= 2 else ''
            cur_line = lines[line_no - 1] if 0 < line_no <= len(lines) else ''
            ignored = extract_ignored_codes(cur_line, prev_line)
            snippet = ' '.join(tag_text.split()) if show_snippets else None

            if kind == 'video':
                has_autoplay = bool(re.search(r'(?i)\bautoplay\b', tag_text))
                if not has_autoplay:
                    continue
                has_muted = bool(re.search(r'(?i)\bmuted\b', tag_text))
                has_playsinline = bool(re.search(r'(?i)\bplaysinline\b', tag_text))
                if has_muted and has_playsinline:
                    continue
                if is_suppressed('S010', ignored):
                    continue
                missing = []
                if not has_muted:
                    missing.append('muted')
                if not has_playsinline:
                    missing.append('playsinline')
                hits.append(make_finding(
                    'S010', 'medium', rel, line_no,
                    f'Autoplay <video> missing {", ".join(missing)} for iOS Safari policy',
                    'Add muted and playsinline plus poster fallback for decorative autoplay, or require user tap and handle .play().catch().',
                    'references/07-media-and-graphics.md',
                    snippet,
                ))

            elif kind == 'lazy_media':
                if is_suppressed('S015', ignored):
                    continue
                hits.append(make_finding(
                    'S015', 'medium', rel, line_no,
                    'Lazy-loaded image/iframe requires LCP and dimension verification',
                    'Do not lazy-load above-the-fold LCP hero media; set explicit width/height or aspect-ratio.',
                    'references/07-media-and-graphics.md',
                    snippet,
                ))

            elif kind == 'input':
                if re.search(r'(?i)\btype\s*=\s*["\']number["\']', tag_text) and not is_suppressed('S016', ignored):
                    hits.append(make_finding(
                        'S016', 'medium', rel, line_no,
                        'Numeric <input type="number"> semantics and keypad review',
                        'For OTP, phone, postal code, or IDs with leading zeros, use type="text" inputmode="numeric" autocomplete="..." instead.',
                        'references/06-input-forms-and-interaction.md',
                        snippet,
                    ))
                if SMALL_INPUT_TW_RE.search(tag_text) and not is_suppressed('S017', ignored):
                    hits.append(make_finding(
                        'S017', 'medium', rel, line_no,
                        'Form <input> uses Tailwind small text class (<16px) — iOS Safari focus-zoom risk',
                        'Use text-base (16px) on mobile inputs (e.g. text-base md:text-sm) instead of disabling pinch zoom.',
                        'references/06-input-forms-and-interaction.md',
                        snippet,
                    ))

            elif kind == 'iframe':
                if is_suppressed('S020', ignored):
                    continue
                hits.append(make_finding(
                    'S020', 'medium', rel, line_no,
                    'Embedded <iframe> needs Safari ITP, sandbox, and sizing review',
                    'Verify cross-site cookies under ITP, Storage Access API if needed, explicit sandbox/allow, and secure postMessage.',
                    'references/08-privacy-auth-and-security.md',
                    snippet,
                ))

            elif kind == 'script':
                if re.search(r'(?i)\bsrc\s*=\s*["\']http://', tag_text) and not is_suppressed('S024', ignored):
                    hits.append(make_finding(
                        'S024', 'high', rel, line_no,
                        'Insecure http:// script dependency (mixed content blocked in Safari)',
                        'Serve script over HTTPS and verify CSP.',
                        'references/08-privacy-auth-and-security.md',
                        snippet,
                    ))

            elif kind == 'meta_viewport':
                if (
                    re.search(r'(?i)viewport-fit\s*=\s*cover', tag_text)
                    and not project_has_safe_area
                    and not is_suppressed('S028', ignored)
                ):
                    hits.append(make_finding(
                        'S028', 'medium', rel, line_no,
                        'viewport-fit=cover enabled without env(safe-area-inset-*) found in project stylesheets',
                        'Protect fixed/edge UI on all four sides using env(safe-area-inset-top/right/bottom/left) or remove viewport-fit=cover.',
                        'references/04-viewport-scroll-and-keyboard.md',
                        snippet,
                    ))

    return hits


def audit_configs(
    root: Path,
    config_files: list[Path],
    target_safari: float,
    show_snippets: bool,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    meta: dict[str, Any] = {
        'detected_frameworks': [],
        'browserslist_found': False,
        'tsconfig_target': None,
        'vite_config_found': False,
        'manifest_found': False,
    }

    has_package_json = False
    browserslist_values: list[str] = []

    for cfg in config_files:
        rel = str(cfg.relative_to(root)) if root.is_dir() else cfg.name
        try:
            raw = cfg.read_text(encoding='utf-8', errors='replace')
        except OSError:
            continue

        if cfg.name == 'package.json':
            has_package_json = True
            try:
                pkg = json.loads(raw)
            except json.JSONDecodeError:
                findings.append(make_finding(
                    'S040', 'medium', rel, 1,
                    'Invalid JSON in package.json prevents build-target verification',
                    'Fix package.json syntax and verify browserslist / build target configuration.',
                    'references/16-frameworks-and-build.md',
                ))
                continue

            deps = {**(pkg.get('dependencies') or {}), **(pkg.get('devDependencies') or {})}
            for fw in ('react', 'next', 'vue', 'nuxt', 'svelte', '@sveltejs/kit', '@angular/core', 'astro', 'vite', 'tailwindcss'):
                if fw in deps:
                    meta['detected_frameworks'].append(fw)

            bl = pkg.get('browserslist')
            if bl:
                meta['browserslist_found'] = True
                if isinstance(bl, list):
                    browserslist_values.extend(str(x) for x in bl)
                elif isinstance(bl, dict):
                    for v in bl.values():
                        if isinstance(v, list):
                            browserslist_values.extend(str(x) for x in v)
                        else:
                            browserslist_values.append(str(v))

        elif cfg.name in {'.browserslistrc', 'browserslist'}:
            meta['browserslist_found'] = True
            for line in raw.splitlines():
                stripped = line.strip()
                if stripped and not stripped.startswith('#'):
                    browserslist_values.append(stripped)

        elif cfg.name == 'tsconfig.json':
            m = re.search(r'"target"\s*:\s*"([^"]+)"', raw, re.IGNORECASE)
            if m:
                ts_target = m.group(1)
                meta['tsconfig_target'] = ts_target
                if ts_target.lower() in {'esnext'} and target_safari < 26.0:
                    line_no = line_number_at(raw, m.start())
                    findings.append(make_finding(
                        'S041', 'medium', rel, line_no,
                        f'TypeScript target "{ts_target}" may emit syntax too new for Safari {target_safari}',
                        'Verify bundler transpilation (Vite/SWC/Babel) down-levels syntax to match your Safari policy.',
                        'references/16-frameworks-and-build.md',
                        m.group(0) if show_snippets else None,
                    ))

        elif cfg.name.startswith('vite.config.'):
            meta['vite_config_found'] = True
            m = re.search(r'\btarget\s*:\s*["\'](esnext)["\']', raw, re.IGNORECASE)
            if m and target_safari < 26.0:
                line_no = line_number_at(raw, m.start())
                findings.append(make_finding(
                    'S042', 'medium', rel, line_no,
                    f'Vite build.target is "esnext" while targeting Safari {target_safari}',
                    'Pin Vite build.target / cssTarget (e.g. ["es2020", "safari16"]) to avoid parse errors on older Safari.',
                    'references/16-frameworks-and-build.md',
                    m.group(0) if show_snippets else None,
                ))

        elif cfg.name in {'manifest.json', 'manifest.webmanifest', 'site.webmanifest'}:
            meta['manifest_found'] = True
            try:
                manifest = json.loads(raw)
                if isinstance(manifest, dict):
                    missing_keys = [k for k in ('name', 'start_url', 'display', 'icons') if k not in manifest]
                    if missing_keys:
                        findings.append(make_finding(
                            'S043', 'low', rel, 1,
                            f'Web App Manifest missing recommended Safari PWA fields: {", ".join(missing_keys)}',
                            'Include name, short_name, start_url, scope, display, and icons; test Home Screen install on iOS.',
                            'references/09-pwa-storage-and-lifecycle.md',
                        ))
            except json.JSONDecodeError:
                findings.append(make_finding(
                    'S043', 'medium', rel, 1,
                    'Invalid JSON in Web App Manifest',
                    'Fix manifest JSON syntax so iOS/macOS Safari can parse PWA metadata.',
                    'references/09-pwa-storage-and-lifecycle.md',
                ))

    if has_package_json and not meta['browserslist_found']:
        findings.append(make_finding(
            'S040', 'low', 'package.json', 1,
            'No browserslist config found to pin Safari / iOS Safari build targets',
            'Define browserslist in package.json or .browserslistrc aligned with templates/browser-targets.json.',
            'references/16-frameworks-and-build.md',
        ))
    elif browserslist_values:
        joined = ' '.join(browserslist_values).lower()
        if 'not ios_saf' in joined or 'not safari' in joined:
            findings.append(make_finding(
                'S040', 'high', '.browserslistrc', 1,
                'Browserslist explicitly excludes Safari or iOS Safari',
                'Include explicit safari and ios_saf versions matching your support policy.',
                'references/16-frameworks-and-build.md',
            ))

    meta['detected_frameworks'] = sorted(set(meta['detected_frameworks']))
    return findings, meta


def audit(
    root: Path,
    files: list[Path],
    show_snippets: bool,
    config_files: list[Path] | None = None,
    target_safari: float = 27.2,
    include_rules: set[str] | None = None,
    check_configs: bool = True,
) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    file_contents: list[tuple[Path, str, str]] = []
    project_has_safe_area = False

    for file in files:
        try:
            content = file.read_text(encoding='utf-8', errors='replace')
        except OSError:
            continue
        rel = str(file.relative_to(root)) if root.is_dir() else file.name
        file_contents.append((file, rel, content))
        if SAFE_AREA_USAGE_RE.search(content):
            project_has_safe_area = True

    for file, rel, content in file_contents:
        suffix = file.suffix.lower()
        lang_groups: set[str] = set()
        if suffix in HTML_MARKUP:
            lang_groups.add('html')
        if suffix in CSS_EXT:
            lang_groups.add('css')
        if suffix in JS_EXT:
            lang_groups.add('js')
        if suffix in MARKUP_CLASS_EXT:
            lang_groups.add('class')

        lines = content.splitlines()
        in_block_comment = False
        in_html_comment = False

        for idx, raw_line in enumerate(lines):
            number = idx + 1
            line = raw_line[:10000]
            stripped = line.lstrip()

            # Track multiline /* ... */ and <!-- ... --> comments conservatively
            if in_block_comment:
                if '*/' in stripped:
                    in_block_comment = False
                continue
            if in_html_comment:
                if '-->' in stripped:
                    in_html_comment = False
                continue
            if stripped.startswith('/*') and '*/' not in stripped:
                in_block_comment = True
                continue
            if stripped.startswith('<!--') and '-->' not in stripped:
                in_html_comment = True
                continue
            if stripped.startswith(('//', '*', '/*', '<!--')):
                continue

            prev_line = lines[idx - 1] if idx > 0 else ''
            next_line = lines[idx + 1] if idx + 1 < len(lines) else ''
            ignored = extract_ignored_codes(line, prev_line)

            for code, severity, lang, pattern, description, fix, ref in COMPILED_LINE_RULES:
                if lang not in lang_groups:
                    continue
                if include_rules and code not in include_rules:
                    continue
                if is_suppressed(code, ignored):
                    continue
                if not pattern.search(line):
                    continue

                # Smart false-positive reductions:
                # S002: skip if 100svh/100dvh/100lvh progressive override exists on same or next line
                if code == 'S002':
                    if LEGACY_VH_OVERRIDE_RE.search(line) or LEGACY_VH_OVERRIDE_RE.search(next_line):
                        continue

                # S029: skip if Tailwind dvh/svh override is also on the same line
                if code == 'S029' and TAILWIND_DVH_RE.search(line):
                    continue

                # S011: if backdrop-filter is paired with -webkit-backdrop-filter on same/adjacent line, still low risk only if target < 18 or unguarded; skip prefix warning when inside @supports with -webkit-
                if code == 'S011' and '@supports' in line.lower():
                    continue

                # S009: skip if storage access is immediately inside a try { ... } on the same line
                if code == 'S009' and re.search(r'\btry\s*\{', line):
                    continue

                findings.append(make_finding(
                    code, severity, rel, number, description, fix, ref,
                    line if show_snippets else None,
                ))

        # Multiline HTML / JSX tag audit
        if 'html' in lang_groups:
            tag_hits = audit_multiline_tags(
                content, lines, rel, show_snippets, project_has_safe_area
            )
            for hit in tag_hits:
                if not include_rules or hit['code'] in include_rules:
                    findings.append(hit)

        # Check full HTML document missing viewport meta
        if suffix in {'.html', '.htm'} and re.search(r'(?i)<!doctype\s+html|<html\b', content):
            if not re.search(r'(?i)<meta\b[^>]*name\s*=\s*["\']?viewport', content):
                if not include_rules or 'S026' in include_rules:
                    findings.append(make_finding(
                        'S026', 'medium', rel, 1,
                        'Full HTML document missing viewport meta tag',
                        'Add <meta name="viewport" content="width=device-width, initial-scale=1">; add viewport-fit=cover only with safe-area insets.',
                        'references/04-viewport-scroll-and-keyboard.md',
                    ))

        # File-level check: dual touchend + click listeners in same JS/TS file
        if 'js' in lang_groups and (not include_rules or 'S039' in include_rules):
            touchend_m = re.search(r'(?:\bonTouchEnd\b|["\']touchend["\'])', content)
            click_m = re.search(r'(?:\bonClick\b|["\']click["\'])', content)
            if touchend_m and click_m:
                ln = line_number_at(content, touchend_m.start())
                cur_l = lines[ln - 1] if 0 < ln <= len(lines) else ''
                prev_l = lines[ln - 2] if ln >= 2 else ''
                if not is_suppressed('S039', extract_ignored_codes(cur_l, prev_l)):
                    findings.append(make_finding(
                        'S039', 'medium', rel, ln,
                        'File binds both touchend and click handlers — double-activation risk on iOS',
                        'Use semantic <button> click for activation or Pointer Events with clear gesture ownership.',
                        'references/06-input-forms-and-interaction.md',
                        cur_l if show_snippets else None,
                    ))

        # File-level check: -webkit-line-clamp without -webkit-box-orient: vertical
        if 'css' in lang_groups and (not include_rules or 'S030' in include_rules):
            m = re.search(r'(?i)-webkit-line-clamp\s*:', content)
            if m and not re.search(r'(?i)-webkit-box-orient\s*:\s*vertical', content):
                ln = line_number_at(content, m.start())
                cur_l = lines[ln - 1] if 0 < ln <= len(lines) else ''
                prev_l = lines[ln - 2] if ln >= 2 else ''
                if not is_suppressed('S030', extract_ignored_codes(cur_l, prev_l)):
                    findings.append(make_finding(
                        'S030', 'medium', rel, ln,
                        '-webkit-line-clamp used without -webkit-box-orient: vertical in file',
                        'Pair display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: N; overflow: hidden.',
                        'references/03-css-and-rendering.md',
                        cur_l if show_snippets else None,
                    ))

    if check_configs and config_files:
        cfg_findings, _ = audit_configs(root, config_files, target_safari, show_snippets)
        for hit in cfg_findings:
            if not include_rules or hit['code'] in include_rules:
                findings.append(hit)

    findings.sort(key=lambda x: (SEVERITY_ORDER.get(x['priority'], 9), x['file'], x['line'], x['code']))
    return findings


def render_markdown(result: dict[str, Any]) -> str:
    counts = result['severity_counts']
    lines = [
        '# Safari Static Audit Report (RISK Signals Only)',
        '',
        f"- **Date:** {result['created']}",
        f"- **Project:** `{result['project']}`",
        f"- **Target Safari:** {result['target_safari']}",
        f"- **Scanned source files:** {result['scanned_files']} | **Configs:** {result['scanned_configs']}",
        f"- **Findings:** {result['findings_total']} (high: {counts.get('high', 0)}, medium: {counts.get('medium', 0)}, low: {counts.get('low', 0)})",
        '',
        '> **Notice:** Static audit hits are `RISK` heuristics, not confirmed Safari bugs. Real iPhone + Mac Safari verification is still required.',
        '',
    ]
    if not result['findings']:
        lines.append('No static heuristic risks matched.')
        return '\n'.join(lines) + '\n'

    lines.extend([
        '| Priority | Code | Location | Finding | Recommended Action | Reference |',
        '|---|---|---|---|---|---|',
    ])
    for item in result['findings']:
        loc = f"`{item['file']}:{item['line']}`"
        finding = item['finding'].replace('|', '\\|')
        rec = item['recommendation'].replace('|', '\\|')
        ref = f"`{item['reference']}`"
        lines.append(f"| {item['p_level']} ({item['priority']}) | {item['code']} | {loc} | {finding} | {rec} | {ref} |")
    return '\n'.join(lines) + '\n'


def render_sarif(result: dict[str, Any]) -> str:
    level_map = {'high': 'error', 'medium': 'warning', 'low': 'note'}
    rules_seen: dict[str, dict[str, Any]] = {}
    sarif_results = []
    for item in result['findings']:
        code = item['code']
        if code not in rules_seen:
            rules_seen[code] = {
                'id': code,
                'shortDescription': {'text': item['finding']},
                'help': {'text': f"{item['recommendation']} See {item['reference']}."},
            }
        sarif_results.append({
            'ruleId': code,
            'level': level_map.get(item['priority'], 'warning'),
            'message': {'text': f"{item['finding']}. {item['recommendation']}"},
            'locations': [{
                'physicalLocation': {
                    'artifactLocation': {'uri': item['file']},
                    'region': {'startLine': max(1, int(item['line']))},
                }
            }],
        })

    sarif = {
        '$schema': 'https://json.schemastore.org/sarif-2.1.0.json',
        'version': '2.1.0',
        'runs': [{
            'tool': {
                'driver': {
                    'name': 'safari-webkit-compatibility-static-audit',
                    'version': SKILL_VERSION,
                    'rules': list(rules_seen.values()),
                }
            },
            'results': sarif_results,
        }],
    }
    return json.dumps(sarif, ensure_ascii=False, indent=2) + '\n'


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', nargs='?', default='.', help='Web project directory or file')
    parser.add_argument('--json', dest='json_path', help='Write JSON report to path')
    parser.add_argument('--out', dest='out_path', help='Write formatted report (--format) to path')
    parser.add_argument('--format', choices=('text', 'json', 'markdown', 'sarif'), default='text', help='Output format')
    parser.add_argument('--show-snippets', action='store_true', help='Include matched source snippets; may disclose sensitive code')
    parser.add_argument('--max-files', type=int, default=5000)
    parser.add_argument('--max-bytes', type=int, default=2_000_000, help='Max bytes per source file')
    parser.add_argument('--target-safari', default='27.2', help='Minimum target Safari version (e.g. 27.2, 26.6, 18.6)')
    parser.add_argument('--exclude', action='append', default=[], help='Additional directory name to exclude (repeatable)')
    parser.add_argument('--rule', action='append', default=[], help='Only run specified rule code(s), e.g. --rule S001 --rule S027')
    parser.add_argument('--no-config-audit', action='store_true', help='Skip package.json/browserslist/tsconfig/vite/manifest checks')
    parser.add_argument('--fail-on', choices=('high', 'medium', 'low'), help='Exit with code 1 if findings at or above severity exist')
    args = parser.parse_args()

    root = Path(args.path).expanduser().resolve()
    if not root.exists():
        parser.error('Path does not exist')
    if args.max_files < 1 or args.max_bytes < 1:
        parser.error('max-files and max-bytes must be positive')

    target_safari_num = parse_safari_version(args.target_safari)
    include_rules = {r.upper() for r in args.rule} if args.rule else None
    files, config_files, skipped = collect_files(root, args.max_files, args.max_bytes, set(args.exclude))

    config_meta: dict[str, Any] = {}
    if not args.no_config_audit and config_files:
        _, config_meta = audit_configs(root, config_files, target_safari_num, args.show_snippets)

    findings = audit(
        root,
        files,
        args.show_snippets,
        config_files=config_files,
        target_safari=target_safari_num,
        include_rules=include_rules,
        check_configs=not args.no_config_audit,
    )
    counts = Counter(f['priority'] for f in findings)

    result: dict[str, Any] = {
        'tool': 'Safari & WebKit static compatibility audit',
        'version': SKILL_VERSION,
        'created': str(date.today()),
        'skill_revision': SKILL_REVISION,
        'target_safari': args.target_safari,
        'project': str(root),
        'scanned_files': len(files),
        'scanned_configs': len(config_files),
        'config_summary': config_meta,
        'skipped': dict(skipped),
        'findings_total': len(findings),
        'severity_counts': {k: counts.get(k, 0) for k in ('high', 'medium', 'low')},
        'limitations': [
            'Findings are RISK signals, not confirmed Safari defects.',
            'Regex + tag scanning is not full AST/CSSOM evaluation; dynamic runtime styles and third-party scripts are not executed.',
            'Cannot verify Safari rendering, keyboard behavior, codecs, ITP cookies, or real-device performance.',
            'Only actual Safari on relevant Apple devices can confirm release compatibility.',
        ],
        'findings': findings,
    }

    if args.json_path:
        out = Path(args.json_path).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    formatted_output = ''
    if args.format == 'json':
        formatted_output = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
    elif args.format == 'markdown':
        formatted_output = render_markdown(result)
    elif args.format == 'sarif':
        formatted_output = render_sarif(result)

    if args.out_path and formatted_output:
        out = Path(args.out_path).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(formatted_output, encoding='utf-8')

    if args.format == 'text':
        print(
            f"Safari static audit v{SKILL_VERSION} (RISK only, target Safari {args.target_safari}) • "
            f"scanned {len(files)} source files, {len(config_files)} configs • {len(findings)} findings"
        )
        for p in ('high', 'medium', 'low'):
            print(f'  {p}: {counts.get(p, 0)}')
        print('  WARNING: no actual Safari tests performed; do not claim compatibility based on this report.')
        if findings:
            print('  Top 25 findings (severity-sorted):')
            for item in findings[:25]:
                print(f"  {item['file']}:{item['line']} {item['code']} [{item['priority']}] {item['finding']}")
            if len(findings) > 25:
                print(f'  ... +{len(findings) - 25} findings (use --json or --format markdown)')
        if args.json_path:
            print(f'  JSON: {args.json_path}')
    elif not args.out_path:
        sys.stdout.write(formatted_output)
    else:
        print(f'Wrote {args.format} report to {args.out_path} ({len(findings)} findings)')

    if args.fail_on:
        threshold = SEVERITY_ORDER[args.fail_on]
        if any(SEVERITY_ORDER.get(f['priority'], 9) <= threshold for f in findings):
            return 1

    return 0


if __name__ == '__main__':
    sys.exit(main())
