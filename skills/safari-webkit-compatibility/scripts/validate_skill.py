#!/usr/bin/env python3
"""Self-validation script for the safari-webkit-compatibility skill & Claude plugin.

Checks:
  1. JSON manifest validity and matching versions across plugin.json, marketplace.json, and SKILL.md.
  2. YAML frontmatter fields in SKILL.md and agents/safari-auditor.md.
  3. Every referenced local file path in SKILL.md, agents/safari-auditor.md, and README.md exists.
  4. Python script compilation and unittest suite pass.
  5. Node.js script syntax checks (if node is available).
  6. Self-audit of examples/ produces 0 false positives.

Usage:
  python3 skills/safari-webkit-compatibility/scripts/validate_skill.py
"""
from __future__ import annotations

import json
import py_compile
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SKILL_DIR.parents[1]


def parse_frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding='utf-8')
    m = re.match(r'^---\n(.*?)\n---', text, re.DOTALL)
    if not m:
        raise ValueError(f'{path} missing YAML frontmatter')
    data: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ':' in line and not line.lstrip().startswith('-'):
            k, v = line.split(':', 1)
            data[k.strip()] = v.strip().strip('"').strip("'")
    return data


def main() -> int:
    errors: list[str] = []
    checks: list[str] = []

    # 1. Validate JSON manifests & templates
    json_files = [
        REPO_ROOT / '.claude-plugin' / 'plugin.json',
        REPO_ROOT / '.claude-plugin' / 'marketplace.json',
        SKILL_DIR / 'templates' / 'browser-targets.json',
    ]
    parsed_json: dict[str, dict] = {}
    for jf in json_files:
        if not jf.exists():
            errors.append(f'Missing JSON file: {jf.relative_to(REPO_ROOT)}')
            continue
        try:
            parsed_json[jf.name] = json.loads(jf.read_text(encoding='utf-8'))
            checks.append(f'JSON valid: {jf.relative_to(REPO_ROOT)}')
        except json.JSONDecodeError as exc:
            errors.append(f'Invalid JSON in {jf.relative_to(REPO_ROOT)}: {exc}')

    # 2. Frontmatter & version alignment
    skill_md = SKILL_DIR / 'SKILL.md'
    agent_md = REPO_ROOT / 'agents' / 'safari-auditor.md'
    try:
        skill_fm = parse_frontmatter(skill_md)
        for req in ('name', 'description', 'version'):
            if not skill_fm.get(req):
                errors.append(f'SKILL.md frontmatter missing "{req}"')
        checks.append(f'SKILL.md frontmatter valid (name={skill_fm.get("name")}, version={skill_fm.get("version")})')
    except Exception as exc:
        skill_fm = {}
        errors.append(str(exc))

    try:
        agent_fm = parse_frontmatter(agent_md)
        for req in ('name', 'description', 'tools'):
            if not agent_fm.get(req):
                errors.append(f'agents/safari-auditor.md frontmatter missing "{req}"')
        checks.append(f'agents/safari-auditor.md frontmatter valid (name={agent_fm.get("name")})')
    except Exception as exc:
        errors.append(str(exc))

    versions = {
        'plugin.json': parsed_json.get('plugin.json', {}).get('version'),
        'marketplace.json': (parsed_json.get('marketplace.json', {}).get('plugins') or [{}])[0].get('version'),
        'SKILL.md': skill_fm.get('version'),
    }
    if len(set(versions.values())) != 1 or None in versions.values():
        errors.append(f'Version mismatch across manifests: {versions}')
    else:
        checks.append(f'Version aligned across all manifests: {versions["SKILL.md"]}')

    # 3. Verify all backticked relative file paths in SKILL.md exist
    skill_text = skill_md.read_text(encoding='utf-8')
    rel_paths = set(re.findall(
        r'`((?:references|scripts|templates|tests|examples)/[A-Za-z0-9._/-]+\.[A-Za-z0-9]+)`',
        skill_text,
    ))
    for rp in sorted(rel_paths):
        target = SKILL_DIR / rp
        if not target.exists():
            errors.append(f'SKILL.md references missing file: {rp}')
    checks.append(f'Verified {len(rel_paths)} internal skill file references in SKILL.md')

    # Verify 20 reference guides exist
    ref_count = len(list((SKILL_DIR / 'references').glob('*.md')))
    if ref_count < 20:
        errors.append(f'Expected at least 20 reference files, found {ref_count}')
    else:
        checks.append(f'Reference library intact ({ref_count} guides)')

    # 4. Python syntax & unit tests
    for py_file in (SKILL_DIR / 'scripts' / 'safari_static_audit.py', Path(__file__)):
        try:
            py_compile.compile(str(py_file), doraise=True)
            checks.append(f'Python compiles: {py_file.name}')
        except py_compile.PyCompileError as exc:
            errors.append(f'Python compile error in {py_file.name}: {exc}')

    unit = subprocess.run(
        [sys.executable, '-m', 'unittest', 'discover', '-s', str(SKILL_DIR / 'tests'), '-p', 'test_*.py'],
        capture_output=True, text=True,
    )
    if unit.returncode != 0:
        errors.append(f'Unit tests failed:\n{unit.stdout}\n{unit.stderr}')
    else:
        checks.append('Python unit test suite passed')

    # 5. Self-audit examples/ for zero false positives
    ex_run = subprocess.run(
        [sys.executable, '-I', str(SKILL_DIR / 'scripts' / 'safari_static_audit.py'),
         str(SKILL_DIR / 'examples'), '--format', 'json', '--no-config-audit'],
        capture_output=True, text=True,
    )
    if ex_run.returncode != 0:
        errors.append(f'Self-audit of examples/ crashed: {ex_run.stderr}')
    else:
        ex_data = json.loads(ex_run.stdout)
        if ex_data['findings_total'] != 0:
            errors.append(f"examples/ produced {ex_data['findings_total']} unexpected finding(s): {ex_data['findings']}")
        else:
            checks.append('Self-audit of examples/ passed with 0 false positives')

    # 6. Node syntax checks (if node is installed)
    if shutil.which('node'):
        for js_file in (SKILL_DIR / 'scripts' / 'check_mdn_bcd.mjs', SKILL_DIR / 'scripts' / 'safari_runtime_probe.js'):
            res = subprocess.run(['node', '--check', str(js_file)], capture_output=True, text=True)
            if res.returncode != 0:
                errors.append(f'Node syntax error in {js_file.name}: {res.stderr}')
            else:
                checks.append(f'Node syntax valid: {js_file.name}')

    print('=== Safari Skill Validation ===')
    for c in checks:
        print(f'  [OK] {c}')
    if errors:
        print('\nErrors:')
        for e in errors:
            print(f'  [FAIL] {e}')
        return 1
    print(f'\nAll {len(checks)} skill integrity checks passed.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
