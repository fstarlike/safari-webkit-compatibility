import importlib.util
import tempfile
import unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('audit',Path(__file__).parents[1]/'scripts'/'safari_static_audit.py')
audit=importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

class SafariAuditTest(unittest.TestCase):
    def test_hints_not_confirmations(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            (root/'index.html').write_text('<!doctype html><html><head></head><body><video autoplay src="a.mp4"></video></body></html>')
            (root/'layout.css').write_text('main {height:100vh; width:100vw; overflow:hidden;}')
            (root/'app.js').write_text('console.log(navigator.userAgent);')
            files, skipped=audit.collect_files(root,100,100000)
            findings=audit.audit(root,files,False)
            codes={f['code'] for f in findings}
            self.assertTrue({'S002','S003','S004','S006','S010','S026'} <= codes)
            self.assertTrue(all('RISK' in f['confidence'] for f in findings))
    def test_detects_good_autoplay_when_same_line(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            (root/'index.html').write_text('<video muted autoplay playsinline src="a.mp4"></video>')
            files,_=audit.collect_files(root,100,100000)
            self.assertFalse(any(f['code']=='S010' for f in audit.audit(root,files,False)))
    def test_ignores_generated(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'node_modules').mkdir()
            (root/'node_modules'/'x.js').write_text('navigator.userAgent')
            files,_=audit.collect_files(root,100,100000)
            self.assertEqual(files,[])

if __name__=='__main__':unittest.main()
