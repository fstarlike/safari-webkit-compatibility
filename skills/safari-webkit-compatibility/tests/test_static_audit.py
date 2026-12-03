import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).parents[1] / 'scripts' / 'safari_static_audit.py'
spec = importlib.util.spec_from_file_location('audit', SCRIPT_PATH)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class SafariAuditTest(unittest.TestCase):
    def test_hints_not_confirmations(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'index.html').write_text(
                '<!doctype html><html><head></head><body><video autoplay src="a.mp4"></video></body></html>'
            )
            (root / 'layout.css').write_text('main {height:100vh; width:100vw; overflow:hidden;}')
            (root / 'app.js').write_text('console.log(navigator.userAgent);')
            files, configs, _ = audit.collect_files(root, 100, 100000)
            findings = audit.audit(root, files, False, config_files=configs)
            codes = {f['code'] for f in findings}
            self.assertTrue({'S002', 'S003', 'S004', 'S006', 'S010', 'S026'} <= codes)
            self.assertTrue(all('RISK' in f['confidence'] for f in findings))

    def test_progressive_100vh_with_svh_or_dvh_not_flagged(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'safe.css').write_text(
                'body { min-height: 100vh; min-height: 100svh; }\n'
                '.hero {\n  min-height: 100vh;\n  min-height: 100dvh;\n}\n'
            )
            files, configs, _ = audit.collect_files(root, 100, 100000)
            findings = audit.audit(root, files, False, config_files=configs)
            self.assertFalse(any(f['code'] == 'S002' for f in findings))

    def test_multiline_video_and_jsx_scanning(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'Good.tsx').write_text(
                'export function Good() {\n'
                '  return (\n'
                '    <video\n'
                '      autoPlay\n'
                '      muted\n'
                '      playsInline\n'
                '      src="hero.mp4"\n'
                '    />\n'
                '  );\n'
                '}\n'
            )
            (root / 'Bad.tsx').write_text(
                'export function Bad() {\n'
                '  const dt = new Date("2026-12-03 14:30");\n'
                '  return (\n'
                '    <div className="min-h-screen">\n'
                '      <video\n'
                '        autoPlay\n'
                '        src="hero.mp4"\n'
                '      />\n'
                '      <input type="text" className="text-xs border" />\n'
                '    </div>\n'
                '  );\n'
                '}\n'
            )
            files, configs, _ = audit.collect_files(root, 100, 100000)
            findings = audit.audit(root, files, True, config_files=configs)
            good_hits = [f for f in findings if f['file'] == 'Good.tsx']
            bad_codes = {f['code'] for f in findings if f['file'] == 'Bad.tsx'}
            self.assertEqual(good_hits, [])
            self.assertTrue({'S010', 'S017', 'S027', 'S029'} <= bad_codes)

    def test_safari_specific_css_and_js_rules(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'index.html').write_text(
                '<!doctype html><html><head>'
                '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
                '</head><body></body></html>'
            )
            (root / 'styles.css').write_text(
                '.bg { background-attachment: fixed; }\n'
                'html { -webkit-text-size-adjust: none; }\n'
                '.clamp { -webkit-line-clamp: 3; }\n'
                '.hack { -webkit-transform: translateZ(0); }\n'
            )
            (root / 'main.js').write_text(
                'window.addEventListener("beforeinstallprompt", () => {});\n'
                'document.cookie = "sid=1; SameSite=None";\n'
                'const ctx = new AudioContext();\n'
                'el.addEventListener("touchend", fn);\n'
                'el.addEventListener("click", fn);\n'
            )
            files, configs, _ = audit.collect_files(root, 100, 100000)
            findings = audit.audit(root, files, False, config_files=configs)
            codes = {f['code'] for f in findings}
            self.assertTrue({'S028', 'S030', 'S031', 'S032', 'S033', 'S034', 'S035', 'S036', 'S039'} <= codes)

    def test_inline_ignore_and_block_comments(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'app.css').write_text(
                '/*\n  height: 100vh;\n  width: 100vw;\n*/\n'
                '.ok { width: 100vw; } /* safari-audit-ignore: S003 */\n'
            )
            files, configs, _ = audit.collect_files(root, 100, 100000)
            findings = audit.audit(root, files, False, config_files=configs)
            self.assertEqual(findings, [])

    def test_config_pipeline_audit(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'package.json').write_text(json.dumps({
                'name': 'demo',
                'dependencies': {'react': '^19.0.0'},
                'browserslist': ['last 2 chrome versions', 'not ios_saf > 0'],
            }))
            (root / 'tsconfig.json').write_text('{"compilerOptions": {"target": "ESNext"}}')
            (root / 'vite.config.ts').write_text('export default { build: { target: "esnext" } };')
            (root / 'manifest.webmanifest').write_text('{"name": "Demo"}')
            files, configs, _ = audit.collect_files(root, 100, 100000)
            findings = audit.audit(root, files, False, config_files=configs, target_safari=18.6)
            codes = {f['code'] for f in findings}
            self.assertTrue({'S040', 'S041', 'S042', 'S043'} <= codes)

    def test_ignores_generated(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'node_modules').mkdir()
            (root / 'node_modules' / 'x.js').write_text('navigator.userAgent')
            files, configs, _ = audit.collect_files(root, 100, 100000)
            self.assertEqual(files, [])
            self.assertEqual(configs, [])

    def test_cli_markdown_sarif_and_fail_on(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'index.html').write_text(
                '<!doctype html><html><head>'
                '<meta name="viewport" content="width=device-width, user-scalable=no">'
                '</head><body></body></html>'
            )
            md_run = subprocess.run(
                [sys.executable, '-I', str(SCRIPT_PATH), str(root), '--format', 'markdown'],
                capture_output=True, text=True, check=True,
            )
            self.assertIn('# Safari Static Audit Report', md_run.stdout)
            self.assertIn('S001', md_run.stdout)

            sarif_run = subprocess.run(
                [sys.executable, '-I', str(SCRIPT_PATH), str(root), '--format', 'sarif', '--fail-on', 'high'],
                capture_output=True, text=True,
            )
            self.assertEqual(sarif_run.returncode, 1)
            sarif = json.loads(sarif_run.stdout)
            self.assertEqual(sarif['version'], '2.1.0')
            self.assertEqual(sarif['runs'][0]['results'][0]['ruleId'], 'S001')


if __name__ == '__main__':
    unittest.main()
