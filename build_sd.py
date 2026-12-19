#!/usr/bin/env python3
"""Wii Retro Kit — MIT. Builds a personal SD archive from upstream packages."""
import argparse, hashlib, io, json, os, stat, tempfile, urllib.request, zipfile, shutil
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
APPS = json.loads((ROOT / 'apps.json').read_text(encoding='utf-8'))
LIMIT = 256 * 1024 * 1024
DIRS = ('wbfs','games','snes9xgx/roms','snes9xgx/saves','fceugx/roms','fceugx/saves','vbagx/roms','vbagx/saves','genplus/roms','not64/roms','wiisxrx/isos','wiisxrx/bios')

# Functional USB HID mappings for genuine Sony DualShock 3 (054C:0268).
# The emulators use different key names and button assignments.
# Reference sources:
# https://github.com/FIX94/Nintendont/blob/master/controllerconfigs/controller_ps3.ini
# Reviewed blob: 1e2ee0c4c73dcf89e12328a7fe3ecaddf7605aa5
# https://github.com/xjsxjs197/WiiSXRX_2022/blob/main/Gamecube/release/controllers/054C_0268.ini
# Reviewed blob: 939849b567216251005f3b9b51662cb8125d3dde
_DS3_COMMON = {"VID": "054C", "PID": "0268", "Polltype": "0", "DPAD": "0", "DigitalLR": "2"}
_DS3_GAMECUBE = {
    "Power": "2,01", "A": "3,20", "B": "3,40", "X": "3,10", "Y": "3,80",
    "Z": "3,08", "L": "12,F0", "R": "13,F0", "S": "2,08",
    "Left": "2,80", "Down": "2,40", "Right": "2,20", "Up": "2,10",
    "StickX": "6", "StickY": "7", "CStickX": "8", "CStickY": "9",
    "LAnalog": "12", "RAnalog": "13",
}
_DS3_PLAYSTATION = {
    "Rumble": "1", "KeyA": "3,80", "KeyB": "3,40", "KeyX": "3,20", "KeyY": "3,10",
    "KeyL1": "3,04", "KeyR1": "3,08", "KeyL2": "3,01", "KeyR2": "3,02",
    "KeyStart": "2,08", "KeySelect": "2,01", "KeyLeft": "2,80", "KeyDown": "2,40",
    "KeyRight": "2,20", "KeyUp": "2,10", "StickX": "6,0,0", "StickY": "7,0,0",
    "CStickX": "8,0,0", "CStickY": "9,0,0", "LAnalog": "12", "RAnalog": "13",
}
_DS3_PROFILES = {
    "nintendont": ("controllers/054C_0268.ini", _DS3_GAMECUBE, "DualShock 3"),
    "wiistation": ("wiisxrx/controllers/054C_0268.ini", _DS3_PLAYSTATION, "DualShock 3 For WiiStation"),
}
_DS3_README = """DualShock 3 (PS3) USB controller - Wii Retro Kit
Genuine Sony USB VID:PID 054C:0268. Use a Mini-USB DATA cable, not charge-only.
Launch Homebrew Channel with a Wii Remote.

GameCube / Nintendont: use Native Control OFF and connect the DS3.
The mapping on SD is controllers/054C_0268.ini.
PlayStation / WiiStation: select the HID controller for player 1 in the input settings.
WiiStation reads wiisxrx/controllers/054C_0268.ini. Its mapping is NOT interchangeable
with the Nintendont one. Test buttons, sticks and rumble in each app.
If an upstream/user archive already provided a mapping, it was preserved.
Check the manifest for the status and exact filename.
Clones and other VID/PID devices may need a different mapping.

Wii native games (e.g. Mario Kart Wii): copying these INIs is not enough.
A separately installed compatible FAKEMOTE cIOS is required for emulated Wiimote input.
This kit does NOT install or bundle cIOS, patch NAND, or alter any loader IOS settings.
Read the official project instructions and verify the existing console IOS layout first:
https://github.com/xerpi/fakemote
Use a real Wii Remote for menus where the DS3 is not recognized.
Not64 and other emulators are application/version dependent; no universal support promised.
No physical-console acceptance test has been performed for this kit.
"""

def _fat_child(parent, name):
    """Reuse a single existing FAT-equivalent name; reject ambiguous entries."""
    matches = [p for p in parent.iterdir() if p.name.casefold() == name.casefold()]
    if len(matches) > 1:
        raise ValueError("Ambiguous controller path: " + str(parent / name))
    return matches[0] if matches else parent / name

def _profile_path(stage, relative):
    parent = stage
    parts = PurePosixPath(relative).parts
    for name in parts[:-1]:
        parent = _fat_child(parent, name)
        if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
            raise ValueError("Unsafe controller directory: " + str(parent))
        parent.mkdir(exist_ok=True)
    target = _fat_child(parent, parts[-1])
    if target.is_symlink() or (target.exists() and not target.is_file()):
        raise ValueError("Unsafe controller file: " + str(target))
    return target

def stage_dualshock3(stage, report):
    """Stage per-app DS3 maps without network, cIOS changes or overwrites."""
    for entry in report:
        profile = _DS3_PROFILES.get(entry["id"].casefold())
        if not profile or entry.get("status", "included") != "included":
            continue
        relative, buttons, title = profile
        target = _profile_path(stage, relative)
        data = ("[" + title + "]\n" + "".join(
            f"{k}={v}\n" for k, v in {**_DS3_COMMON, **buttons}.items()
        )).encode("ascii")
        if target.exists():
            status = "preserved_existing"
        else:
            with target.open("xb") as file:
                file.write(data)
            status = "generated_reference"
        entry["controller_profile"] = {
            "device": "Sony DualShock 3 USB 054C:0268",
            "path": target.relative_to(stage).as_posix(),
            "status": status,
            "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
            "hardware_verified": False,
        }
    guide = _profile_path(stage, "WII-RETRO-DUALSHOCK3.txt")
    if guide.exists():
        # A conflicting reserved output filename must not be silently accepted.
        if guide.read_bytes() != _DS3_README.encode("utf-8"):
            raise ValueError("Conflicting DualShock 3 guide: " + str(guide))
    else:
        with guide.open("xb") as file:
            file.write(_DS3_README.encode("utf-8"))

def fetch(app, local):
    if local:
        return (local / (app['id'] + '.zip')).read_bytes()
    req = urllib.request.Request(app['url'], headers={'User-Agent':'WiiRetroKit/0.1'})
    with urllib.request.urlopen(req, timeout=60) as response:
        data = response.read(LIMIT+1)
    if len(data)>LIMIT: raise ValueError('Arquivo demasiado grande')
    return data

def unpack(data, out):
    with zipfile.ZipFile(data if isinstance(data, Path) else io.BytesIO(data)) as z:
        entries=z.infolist()
        if sum(i.file_size for i in entries)>LIMIT: raise ValueError('ZIP demasiado grande')
        files=[]; seen=set()
        for i in entries:
            name=i.filename.replace('\\','/')
            p=PurePosixPath(name)
            if p.is_absolute() or '..' in p.parts or any(':' in s for s in p.parts) or stat.S_ISLNK(i.external_attr>>16):
                raise ValueError('Caminho inseguro: '+name)
            if not p.parts or p.parts[0]=='__MACOSX': continue
            if i.is_dir(): continue
            key=str(p).casefold()
            if key in seen: raise ValueError('Ficheiro duplicado: '+name)
            seen.add(key); files.append((i,p))
        boots=[p for _,p in files if len(p.parts)==3 and p.parts[0].lower()=='apps' and p.name.lower() in ('boot.dol','boot.elf')]
        if not boots: raise ValueError('Pacote sem apps/<nome>/boot.dol ou boot.elf; requer inspeção manual')
        for i,p in files:
            target=out.joinpath(*p.parts)
            if target.exists():
                with target.open('rb') as a, z.open(i) as b:
                    while True:
                        x, y = a.read(1024 * 1024), b.read(1024 * 1024)
                        if x != y: raise ValueError('Conflito: '+str(p))
                        if not x: break
        for i,p in files:
            target=out.joinpath(*p.parts); target.parent.mkdir(parents=True,exist_ok=True)
            with z.open(i) as src, target.open('wb') as dst:
                shutil.copyfileobj(src, dst, 1024 * 1024)
        return [str(p) for p in boots]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'Wii-Retro-SD.zip')
    parser.add_argument('--local',type=Path,help='Pasta com ZIPs originais, nomeados pelo ID do manifesto')
    parser.add_argument('--only',nargs='+',choices=[a['id'] for a in APPS])
    args=parser.parse_args()
    if args.output.exists(): parser.error('O ZIP de destino já existe. Escolhe outro nome ou remove-o manualmente.')
    selected=[a for a in APPS if not args.only or a['id'] in args.only]
    with tempfile.TemporaryDirectory() as tmp:
        sd=Path(tmp)/'sd'; sd.mkdir()
        report=[]
        for a in selected:
            print('A preparar '+a['name']+' ...',flush=True)
            try:
                data=fetch(a,args.local)
                boots=unpack(data,sd)
                report.append({'id':a['id'],'url':a['url'],'sha256':hashlib.sha256(data).hexdigest(),'boot_files':boots})
            except Exception as e:
                raise SystemExit(f"Falha em {a['name']}: {e}\nNenhum ZIP final foi criado.")
        for d in DIRS: (sd/d).mkdir(parents=True,exist_ok=True)
        stage_dualshock3(sd, report)
        (sd/'wii-retro-manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        (sd/'WII-RETRO-README.txt').write_text('Personal SD build. Third-party software retains its original licenses. No ROMs or BIOS included. See WII-RETRO-DUALSHOCK3.txt for USB controller setup. See source URLs and SHA-256 in wii-retro-manifest.json.\n',encoding='utf-8')
        args.output.parent.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(args.output,'x',zipfile.ZIP_DEFLATED) as z:
            for p in sorted(sd.rglob('*')): z.write(p,p.relative_to(sd))
        print('Concluído: '+str(args.output),flush=True)

if __name__=='__main__': main()
