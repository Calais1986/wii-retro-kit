import io, tempfile, unittest, zipfile
from pathlib import Path
from build_sd import unpack

def archive(items):
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w') as z:
        for p,v in items.items(): z.writestr(p,v)
    return b.getvalue()

class TestUnpack(unittest.TestCase):
    def test_valid(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            self.assertEqual(unpack(archive({'apps/test/boot.dol':b'fake'}),p),['apps/test/boot.dol'])
            self.assertEqual((p/'apps/test/boot.dol').read_bytes(),b'fake')
    def test_traversal(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): unpack(archive({'../escape':b'x','apps/test/boot.dol':b'x'}),Path(d))
    def test_no_boot(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): unpack(archive({'readme.txt':b'x'}),Path(d))
    def test_conflict(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); unpack(archive({'apps/test/boot.dol':b'a'}),p)
            with self.assertRaises(ValueError): unpack(archive({'apps/test/boot.dol':b'b'}),p)

class TestDualShock3(unittest.TestCase):
    def test_separate_profiles(self):
        from build_sd import stage_dualshock3
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            report = [{'id':'Nintendont', 'status':'included'}, {'id':'WiiStation', 'status':'included'}]
            stage_dualshock3(root, report)
            gc = root / 'controllers/054C_0268.ini'
            ps = root / 'wiisxrx/controllers/054C_0268.ini'
            self.assertIn('A=3,20\n', gc.read_text())
            self.assertIn('KeyA=3,80\n', ps.read_text())
            self.assertNotIn('KeyA', gc.read_text())
            self.assertNotEqual(gc.read_bytes(), ps.read_bytes())
            self.assertTrue(all(x['controller_profile']['status']=='generated_reference' for x in report))
            self.assertTrue((root/'WII-RETRO-DUALSHOCK3.txt').is_file())

    def test_preserve_existing_case_insensitive(self):
        from build_sd import stage_dualshock3
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            existing = root/'Controllers'/'054c_0268.ini'
            existing.parent.mkdir()
            existing.write_text('custom mapping')
            report = [{'id':'Nintendont', 'status':'included'}, {'id':'WiiStation', 'status':'skipped'}]
            stage_dualshock3(root, report)
            self.assertEqual(existing.read_text(), 'custom mapping')
            self.assertEqual(report[0]['controller_profile']['status'], 'preserved_existing')
            self.assertNotIn('controller_profile', report[1])
            self.assertFalse((root/'wiisxrx').exists())
            self.assertEqual(len(list(root.rglob('*.ini'))), 1)

if __name__ == '__main__':
    unittest.main()
