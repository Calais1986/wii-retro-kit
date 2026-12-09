#!/usr/bin/env python3
"""Wii Retro Kit — MIT. Builds a personal SD archive from upstream packages."""
import argparse, hashlib, io, json, os, stat, tempfile, urllib.request, zipfile, shutil
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
APPS = json.loads((ROOT / 'apps.json').read_text(encoding='utf-8'))
LIMIT = 256 * 1024 * 1024
DIRS = ('wbfs','games','snes9xgx/roms','snes9xgx/saves','fceugx/roms','fceugx/saves','vbagx/roms','vbagx/saves','genplus/roms','not64/roms','wiisxrx/isos','wiisxrx/bios')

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
        (sd/'wii-retro-manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        (sd/'WII-RETRO-README.txt').write_text('Personal SD build. Third-party software retains its original licenses. No ROMs or BIOS included. Controller settings must be configured on Wii. See source URLs and SHA-256 in wii-retro-manifest.json.\n',encoding='utf-8')
        args.output.parent.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(args.output,'x',zipfile.ZIP_DEFLATED) as z:
            for p in sorted(sd.rglob('*')): z.write(p,p.relative_to(sd))
        print('Concluído: '+str(args.output),flush=True)

if __name__=='__main__': main()
