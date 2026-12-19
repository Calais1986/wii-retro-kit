import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import installer
from test_build_sd import archive


class TestInstaller(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        upstream = patch.object(installer, 'UPSTREAM', self.root / 'downloads')
        upstream.start()
        self.addCleanup(upstream.stop)
        self.data = archive({'apps/test/boot.dol': b'example'})
        self.app = {'id': 'test', 'name': 'Test', 'url': 'https://hbb1.oscwii.org/test.zip'}
        self.asset = {'url': self.app['url'], 'hash': hashlib.md5(self.data).hexdigest(),
                      'size': len(self.data)}

    def fake_download(self, url, limit, target):
        self.assertTrue(target.is_relative_to(installer.UPSTREAM))
        target.write_bytes(self.data)
        return target

    def fake_official(self, app_id, target):
        return self.fake_download('', 0, target)

    def test_download_cleanup_preserves_user_zip(self):
        installer.UPSTREAM.mkdir()
        original = installer.UPSTREAM / 'test.zip'
        original.write_bytes(b'user archive')
        index = {'test': {'assets': {'archive': self.asset}}}
        with patch.object(installer, 'APPS', [self.app]), patch.object(installer, 'catalog', return_value=index), patch.object(installer, 'download', side_effect=self.fake_download):
            installer.prepare(self.root / 'out.zip', 'zip')
        self.assertEqual(original.read_bytes(), b'user archive')
        self.assertEqual(list(installer.UPSTREAM.iterdir()), [original])

    def test_online_zip(self):
        index = {'test': {'assets': {'archive': self.asset}}}
        dest = self.root / 'out.zip'
        with patch.object(installer, 'APPS', [self.app]), patch.object(installer, 'catalog', return_value=index), patch.object(installer, 'download', side_effect=self.fake_download):
            installer.prepare(dest, 'zip')
        with ZipFile(dest) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(z.read('apps/test/boot.dol'), b'example')

    def test_missing_assets(self):
        with self.assertRaisesRegex(ValueError, 'no complete archive metadata'):
            installer.archive_asset({'test': {'slug': 'test'}}, self.app)

    def test_catalog_v4(self):
        self.assertIn('/api/v4/contents', installer.CATALOG)

    def test_local_zip_without_network(self):
        folder = self.root / 'upstream'
        folder.mkdir()
        (folder / 'test (1).zip').write_bytes(self.data)
        dest = self.root / 'out.zip'
        with patch.object(installer, 'APPS', [self.app]), patch.object(installer, 'catalog', side_effect=AssertionError('network forbidden')):
            installer.prepare(dest, 'zip', folder)
        with ZipFile(dest) as z:
            self.assertEqual(z.read('apps/test/boot.dol'), b'example')
            self.assertIn(b'test (1).zip', z.read('wii-retro-manifest.json'))

    def test_missing_local_zip(self):
        with patch.object(installer, 'APPS', [self.app]):
            with self.assertRaisesRegex(ValueError, 'missing'):
                installer.local_archives(self.root)

    def test_ambiguous_local_zip(self):
        for suffix in (' (1)', ' (2)'):
            (self.root / ('test' + suffix + '.zip')).write_bytes(self.data)
        with patch.object(installer, 'APPS', [self.app]):
            with self.assertRaisesRegex(ValueError, 'ambiguous'):
                installer.local_archives(self.root)

    def test_usb_gx_uses_pinned_official_release(self):
        app = {**self.app, 'id': 'usbloader_gx'}
        dest = self.root / 'out.zip'
        with patch.object(installer, 'APPS', [app]), patch.object(installer, 'catalog', return_value={}), patch.object(installer, 'official_release', side_effect=self.fake_official), patch.object(installer, 'download', side_effect=AssertionError('OSC archive not allowed')):
            installer.prepare(dest, 'zip')
        import json
        with ZipFile(dest) as z:
            report = json.loads(z.read('wii-retro-manifest.json'))[0]
            self.assertTrue(report['upstream_checksum_verified'])
            self.assertFalse(report['osc_checksum_verified'])
            self.assertEqual(report['url'], installer.USB_GX_URL)

    def test_official_release_redirect_policy(self):
        self.assertTrue(installer.github_release_target(installer.USB_GX_URL))
        self.assertTrue(installer.github_release_target('https://release-assets.githubusercontent.com/example'))
        self.assertFalse(installer.github_release_target('https://example.com/archive.zip'))
        self.assertFalse(installer.github_release_target('http://release-assets.githubusercontent.com/example'))

    def test_refresh_after_checksum_mismatch(self):
        stale = {'test': {'assets': {'archive': {**self.asset, 'hash': '0' * 32}}}}
        fresh = {'test': {'assets': {'archive': self.asset}}}
        dest = self.root / 'out.zip'
        with patch.object(installer, 'APPS', [self.app]), patch.object(installer, 'catalog', side_effect=[stale, fresh]) as cat, patch.object(installer, 'download', side_effect=self.fake_download) as dl, patch.object(installer.time, 'sleep'):
            installer.prepare(dest, 'zip')
        self.assertEqual(cat.call_count, 2)
        self.assertEqual(dl.call_count, 2)
        self.assertTrue(dest.exists())

    def test_bad_checksum_no_output(self):
        self.asset['hash'] = '0' * 32
        index = {'test': {'assets': {'archive': self.asset}}}
        dest = self.root / 'out.zip'
        with patch.object(installer, 'APPS', [self.app]), patch.object(installer, 'catalog', return_value=index), patch.object(installer, 'download', side_effect=self.fake_download), patch.object(installer.time, 'sleep'):
            with self.assertRaises(RuntimeError):
                installer.prepare(dest, 'zip')
        self.assertFalse(dest.exists())
        self.assertEqual(list(installer.UPSTREAM.iterdir()), [])

    def test_skip_failed_app_and_finish(self):
        import json
        other = {**self.app, 'id': 'other', 'name': 'Other'}
        good = {'other': {'assets': {'archive': self.asset}}}
        dest = self.root / 'out.zip'
        with patch.object(installer, 'APPS', [self.app, other]), patch.object(installer, 'catalog', return_value=good), patch.object(installer, 'download', side_effect=self.fake_download):
            skipped, manual = installer.prepare(dest, 'zip', recover=lambda app, error: ('skip', None))
        self.assertEqual(skipped, ['Test'])
        with ZipFile(dest) as z:
            self.assertIsNone(z.testzip())
            m = json.loads(z.read('wii-retro-manifest.json'))
            self.assertEqual([x['status'] for x in m], ['skipped', 'included'])

    def test_manual_replacement(self):
        import json
        path = self.root / 'original.zip'
        path.write_bytes(self.data)
        dest = self.root / 'out.zip'
        with patch.object(installer, 'APPS', [self.app]), patch.object(installer, 'catalog', side_effect=OSError('offline')):
            skipped, manual = installer.prepare(dest, 'zip', recover=lambda app, error: ('local', path))
        self.assertEqual(manual, ['Test'])
        with ZipFile(dest) as z:
            m = json.loads(z.read('wii-retro-manifest.json'))[0]
            self.assertFalse(m['upstream_checksum_verified'])
            self.assertEqual(m['input'], path.name)

    def test_invalid_manual_zip_can_be_replaced(self):
        path = self.root / 'bad.zip'
        path.write_bytes(b'not a zip')
        good = self.root / 'good.zip'
        good.write_bytes(self.data)
        answers = iter([('local', path), ('local', good)])
        dest = self.root / 'out.zip'
        with patch.object(installer, 'APPS', [self.app]), patch.object(installer, 'catalog', return_value={}):
            installer.prepare(dest, 'zip', recover=lambda app, error: next(answers))
        self.assertTrue(dest.exists())

    def test_all_skipped_no_output(self):
        dest = self.root / 'out.zip'
        with patch.object(installer, 'APPS', [self.app]), patch.object(installer, 'catalog', return_value={}):
            with self.assertRaisesRegex(RuntimeError, 'No applications included'):
                installer.prepare(dest, 'zip', recover=lambda app, error: ('skip', None))
        self.assertFalse(dest.exists())

    def test_cancel_no_output(self):
        dest = self.root / 'out.zip'
        with patch.object(installer, 'APPS', [self.app]), patch.object(installer, 'catalog', return_value={}):
            with self.assertRaisesRegex(RuntimeError, 'Cancelled'):
                installer.prepare(dest, 'zip', recover=lambda app, error: ('cancel', None))
        self.assertFalse(dest.exists())

    def test_nonempty_sd_rejected(self):
        (self.root / 'existing.txt').write_text('keep')
        with self.assertRaises(ValueError):
            installer.prepare(self.root, 'sd')
        self.assertEqual((self.root / 'existing.txt').read_text(), 'keep')

    def test_fat_alias_rejected(self):
        with self.assertRaises(ValueError):
            installer.validate_paths(archive({'apps/test/boot.dol': b'x', 'apps/test/boot.dol.': b'y'}), self.root)

    def test_case_collision_rejected(self):
        with self.assertRaises(ValueError):
            installer.validate_paths(archive({'apps/Test/boot.dol': b'x', 'apps/test/icon.png': b'y'}), self.root)



class TestDualShock3Integration(unittest.TestCase):
    def test_offline_zip_includes_both_controller_profiles(self):
        import json
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root/'local'; folder.mkdir()
            apps = [{'id':name, 'name':name, 'url':'https://example.invalid'} for name in ('Nintendont','WiiStation')]
            for app in apps:
                (folder/(app['id']+'.zip')).write_bytes(archive({f"apps/{app['id']}/boot.dol": b'fixture'}))
            with patch.object(installer, 'APPS', apps), patch.object(installer, 'catalog', side_effect=AssertionError('no network')):
                installer.prepare(root/'sd.zip','zip',folder)
            with ZipFile(root/'sd.zip') as z:
                self.assertIsNone(z.testzip())
                self.assertIn('controllers/054C_0268.ini', z.namelist())
                self.assertIn('wiisxrx/controllers/054C_0268.ini', z.namelist())
                self.assertIn('WII-RETRO-DUALSHOCK3.txt', z.namelist())
                report = json.loads(z.read('wii-retro-manifest.json'))
                self.assertEqual([x['controller_profile']['status'] for x in report],
                                 ['generated_reference','generated_reference'])

if __name__ == '__main__':
    unittest.main()
