"""Build the standalone Windows installer; no Wii binaries are downloaded."""
import hashlib
import importlib.metadata as md
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
NOTICES = DIST / 'runtime-notices'


def main():
    if sys.platform != 'win32':
        raise SystemExit('Run this build on Windows x64.')
    NOTICES.mkdir(parents=True, exist_ok=True)
    for name in ('LICENSE', 'DISCLAIMER.md', 'THIRD_PARTY_NOTICES.md'):
        shutil.copy2(ROOT / name, NOTICES / name)
    base = Path(sys.base_prefix)
    python_license = base / 'LICENSE.txt'
    if not python_license.is_file():
        raise SystemExit('Python runtime license not found')
    shutil.copy2(python_license, NOTICES / 'Python-LICENSE.txt')
    for p in (base / 'tcl').rglob('*'):
        if p.is_file() and p.name.lower().startswith(('license', 'licence', 'copying')):
            dest = NOTICES / 'tcl-tk' / p.relative_to(base / 'tcl')
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dest)
    for name in ('pyinstaller', 'pyinstaller-hooks-contrib', 'altgraph', 'packaging', 'pefile', 'pywin32-ctypes', 'setuptools'):
        try:
            d = md.distribution(name)
        except md.PackageNotFoundError:
            continue
        for f in d.files or []:
            if not any(x.lower().startswith(('license', 'licence', 'copying', 'notice')) for x in f.parts):
                continue
            p = Path(d.locate_file(f))
            if p.is_file():
                dest = NOTICES / name / Path(*f.parts)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dest)
    subprocess.run([sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean',
                    '--onefile', '--console', '--noupx', '--name', 'Wii-Retro-Kit',
                    '--add-data', 'apps.json:.',
                    '--add-data', 'dist/runtime-notices:runtime-notices',
                    'installer.py'], cwd=ROOT, check=True)
    exe = DIST / 'Wii-Retro-Kit.exe'
    if exe.open('rb').read(2) != b'MZ':
        raise SystemExit('Not a Windows executable')
    digest = hashlib.sha256(exe.read_bytes()).hexdigest()
    (DIST / 'Wii-Retro-Kit.exe.sha256').write_text(digest + '  ' + exe.name + '\n', encoding='ascii')


if __name__ == '__main__':
    main()
