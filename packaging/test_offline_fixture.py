"""Synthetic ZIPs for the offline installer smoke test, never distributed."""
import json
import sys
import zipfile
from pathlib import Path

root = Path(sys.argv[1])
root.mkdir()
apps = json.loads((Path(__file__).resolve().parents[1] / 'apps.json').read_text())
for app in apps:
    with zipfile.ZipFile(root / (app['id'] + '.zip'), 'w') as archive:
        archive.writestr('apps/' + app['id'] + '/boot.dol', b'synthetic fixture')
