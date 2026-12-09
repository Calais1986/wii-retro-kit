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
if __name__=='__main__': unittest.main()
