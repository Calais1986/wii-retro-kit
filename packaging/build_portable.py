"""Assemble the x64 Windows portable test ZIP from official Python binaries."""
import hashlib
import json
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path
import tempfile

VERSION = "3.13.17"
EXPECTED = "9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38"
URL = f"https://www.python.org/ftp/python/{VERSION}/python-{VERSION}-embed-amd64.zip"
ROOT = Path(__file__).resolve().parents[1]
FULL = Path(sys.base_prefix)
OUT = ROOT / "dist" / "portable"

def main():
    if sys.platform != "win32" or sys.version.split()[0] != VERSION or sys.maxsize < 2**32:
        raise RuntimeError("Run using matching Windows x64 CPython " + VERSION)
    OUT.mkdir(parents=True, exist_ok=False)
    for name in ("Start-Wii-Retro-Kit.bat", "installer.py", "build_sd.py", "apps.json",
                 "LICENSE", "DISCLAIMER.md", "THIRD_PARTY_NOTICES.md"):
        shutil.copy2(ROOT / name, OUT / name)
    for name in ("docs", "licenses", "upstream"):
        shutil.copytree(ROOT / name, OUT / name, ignore=shutil.ignore_patterns("*.zip", "__pycache__"))
    shutil.copy2(ROOT / "packaging" / "PORTABLE.md", OUT / "README.md")
    runtime = OUT / "runtime"
    runtime.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / "python.zip"
        urllib.request.urlretrieve(URL, archive)
        if hashlib.sha256(archive.read_bytes()).hexdigest() != EXPECTED:
            raise RuntimeError("Official embeddable Python SHA-256 mismatch")
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None:
                raise RuntimeError("Invalid Python ZIP")
            z.extractall(runtime)
    # Copy the matching official full installation's GUI components only.
    (runtime / "Lib").mkdir()
    shutil.copytree(FULL / "Lib" / "tkinter", runtime / "Lib" / "tkinter",
                    ignore=shutil.ignore_patterns("__pycache__", "test", "tests"))
    for name in ("_tkinter.pyd", "tcl86t.dll", "tk86t.dll"):
        shutil.copy2(FULL / "DLLs" / name, runtime / name)
    # Tcl/Tk can depend on additional native DLLs in the full CPython distribution.
    # Preserve the embedded files; supplement only missing DLLs of the same version/arch.
    for folder in (FULL / "DLLs", FULL):
        for dll in folder.glob("*.dll"):
            if not (runtime / dll.name).exists():
                shutil.copy2(dll, runtime / dll.name)
                print("Additional native dependency:", dll.name)
    shutil.copytree(FULL / "tcl", runtime / "tcl")
    shutil.copy2(FULL / "LICENSE.txt", runtime / "LICENSE-full.txt")
    # Keep isolated mode: no global site-packages, PATH/registry Python discovery or pip.
    (runtime / "python313._pth").write_text("python313.zip\n.\nLib\n..\n", encoding="ascii")
    (runtime / "PROVENANCE.json").write_text(json.dumps({
        "version": VERSION, "architecture": "x64", "embedded_url": URL,
        "embedded_sha256": EXPECTED,
        "gui_components": "Matching Windows x64 CPython installation provided by actions/setup-python",
        "gui_version": sys.version.split()[0]
    }, indent=2), encoding="utf-8")
    print("Portable package staged at", OUT)

if __name__ == "__main__":
    main()
