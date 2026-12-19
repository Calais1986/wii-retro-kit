#!/usr/bin/env python3
"""Wii Retro Kit Installer — MIT; downloads and assembles locally."""
import argparse
from contextlib import ExitStack
import sys
import time
import hashlib
import io
import json
import queue
import re
import shutil
import tempfile
import threading
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

from build_sd import APPS, DIRS, LIMIT, unpack, stage_dualshock3

VERSION = '0.5.4-ds3-preview'
CATALOG = 'https://hbb1.oscwii.org/api/v4/contents'
HOST = 'hbb1.oscwii.org'
UPSTREAM = Path(__file__).resolve().parent / 'upstream'


def receive(response, limit, target=None):
    if target is None:
        data = response.read(limit + 1)
        if len(data) > limit:
            raise ValueError('Download exceeds size limit')
        return data
    size = 0
    with target.open('wb') as out:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            if size > limit:
                raise ValueError('Download exceeds size limit')
            out.write(chunk)
    return target


def file_hash(path, method='sha256'):
    digest = hashlib.new(method)
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def download(url, limit, target=None):
    def trusted(value):
        u = urlsplit(value)
        return u.scheme == 'https' and u.hostname == HOST and not u.username and not u.password and u.port in (None, 443)
    if not trusted(url):
        raise ValueError('Unexpected download URL: ' + url)
    request = urllib.request.Request(url, headers={'User-Agent': 'WiiRetroKit/' + VERSION, 'Cache-Control': 'no-cache', 'Pragma': 'no-cache', 'Accept-Encoding': 'identity'})
    with urllib.request.urlopen(request, timeout=60) as response:
        if not trusted(response.geturl()):
            raise ValueError('Unexpected redirect')
        return receive(response, limit, target)


def catalog():
    entries = json.loads(download(CATALOG, 16 * 1024 * 1024))
    if not isinstance(entries, list):
        raise ValueError('Unexpected OSC v4 catalog format')
    return {entry['slug'].casefold(): entry for entry in entries}


def archive_asset(index, app):
    entry = index.get(app['id'].casefold(), {})
    asset = entry.get('assets', {}).get('archive')
    if not isinstance(asset, dict) or not all(k in asset for k in ('url', 'hash', 'size')):
        raise ValueError('OSC v4 catalog has no complete archive metadata for ' + app['id'])
    return asset


# Pinned official release, same version as OSC (4.0 r1283).
# GitHub release asset metadata: wiidev/usbloadergx, asset 269994635.
USB_GX_URL = 'https://github.com/wiidev/usbloadergx/releases/download/v4.0-r1283/usbloadergx_r1283.zip'
USB_GX_SHA256 = '83e3fa9e18fd715c9617125d674b4b965eddff2ee8c54f11394c0bbc04a421a2'
USB_GX_SIZE = 11160243


OFFICIAL_RELEASES = {
    'usbloader_gx': (USB_GX_URL, USB_GX_SIZE, USB_GX_SHA256),
    'vbagx': ('https://github.com/dborth/vbagx/releases/download/3.0.6/VisualBoyAdvanceGX-3.0.6-Wii.zip', 3730736, '3fa544c75545f42e3a9e2bb884330d59e4ba04bab6df6f0ec3f543298223c729'),
    'snes9xgx': ('https://github.com/dborth/snes9xgx/releases/download/5.0.6/Snes9xGX-5.0.6-Wii.zip', 3084123, '37e869691c23ef91f3238f174f594c175d42db6c14e88a11dc90dcd4e275668b'),
    'fceugx': ('https://github.com/dborth/fceugx/releases/download/4.0.5/FCEUltraGX-4.0.5-Wii.zip', 2891463, '8a1d18d4cac6366b52ce4145c9e34c9b81617632f20afd1f2c91b4abbe58398a'),
}


def github_release_target(url):
    u = urlsplit(url)
    return (u.scheme == 'https' and not u.username and not u.password
            and u.port in (None, 443)
            and (url in {item[0] for item in OFFICIAL_RELEASES.values()} or u.hostname in
                 ('release-assets.githubusercontent.com', 'objects.githubusercontent.com')))


class ReleaseRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not github_release_target(newurl):
            raise ValueError('Unexpected GitHub release redirect')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def official_release(app_id, target):
    url, size, digest = OFFICIAL_RELEASES[app_id]
    request = urllib.request.Request(url, headers={'User-Agent': 'WiiRetroKit/' + VERSION, 'Accept-Encoding': 'identity'})
    opener = urllib.request.build_opener(ReleaseRedirect())
    with opener.open(request, timeout=60) as response:
        if not github_release_target(response.geturl()):
            raise ValueError('Unexpected GitHub asset URL')
        receive(response, size, target)
    if target.stat().st_size != size or file_hash(target) != digest:
        raise ValueError('Official release size/SHA-256 mismatch')
    return target


def verified_download(app, index, progress, target):
    """Retry stale catalog/archive pairs without accepting unverified bytes."""
    for attempt in range(1, 5):
        if attempt > 1:
            time.sleep(attempt - 1)
            index = catalog()
        asset = archive_asset(index, app)
        url = asset['url']
        expected = str(asset['hash']).strip().lower()
        method = {32: 'md5', 64: 'sha256'}.get(len(expected))
        if not method or not re.fullmatch(r'[0-9a-f]+', expected):
            raise ValueError('Invalid OSC checksum metadata')
        size = int(asset['size'])
        if not 0 < size <= LIMIT:
            raise ValueError('Invalid OSC archive size')
        try:
            download(url, LIMIT, target)
        except (OSError, TimeoutError) as exc:
            detail = 'Download failed: ' + str(exc)
        else:
            actual = file_hash(target, method)
            received = target.stat().st_size
            if received == size and actual == expected:
                return target, url
            detail = (f'OSC archive size/checksum mismatch: expected {size} bytes, '
                      f'received {received} bytes; expected {method} {expected}, got {actual}')
        progress(f'{app["name"]}: {detail} (attempt {attempt}/4)')
        if attempt < 4:
            progress('Refreshing OSC catalog and retrying download...')
    raise ValueError(detail + '. Upstream verification failed after 4 attempts; no output written. '
                     'Retry, select a trusted local ZIP or skip the application.')


def validate_paths(data, stage):
    """Reject unsafe FAT/Windows paths and case-insensitive collisions."""
    seen = {p.relative_to(stage).as_posix().casefold(): p.relative_to(stage).as_posix() for p in stage.rglob('*')}
    reserved = {'CON', 'PRN', 'AUX', 'NUL'} | {f'{p}{i}' for p in ('COM', 'LPT') for i in range(1, 10)}
    with zipfile.ZipFile(data if isinstance(data, Path) else io.BytesIO(data)) as archive:
        for entry in archive.infolist():
            name = entry.filename.replace('\\', '/')
            path = PurePosixPath(name)
            if path.is_absolute() or '..' in path.parts:
                raise ValueError('Unsafe archive path: ' + name)
            for i, part in enumerate(path.parts, 1):
                if (part != part.rstrip(' .') or any(ord(c) < 32 or c in '<>:"|?*' for c in part)
                        or part.split('.')[0].upper() in reserved):
                    raise ValueError('Unsafe FAT filename: ' + name)
                prefix = '/'.join(path.parts[:i])
                if seen.setdefault(prefix.casefold(), prefix) != prefix:
                    raise ValueError('Case-insensitive collision: ' + name)


def local_archives(folder):
    """Match the manifest names, also accepting a single browser duplicate suffix."""
    if not folder.is_dir():
        raise ValueError('Select the folder containing the nine original ZIP files.')
    files = [p for p in folder.iterdir() if p.is_file() and not p.is_symlink()]
    result, errors = {}, []
    for app in APPS:
        name = app['id']
        exact = [p for p in files if p.name.casefold() == (name + '.zip').casefold()]
        matches = exact or [p for p in files if re.fullmatch(re.escape(name) + r' \(\d+\)\.zip', p.name, re.IGNORECASE)]
        if len(matches) != 1:
            errors.append(name + '.zip (' + ('missing' if not matches else 'ambiguous') + ')')
        else:
            result[name] = matches[0]
    if errors:
        raise ValueError('Local ZIP files: ' + ', '.join(errors))
    return result


def read_local(path):
    if not path.is_file() or path.is_symlink():
        raise ValueError('Select a regular ZIP file')
    if path.stat().st_size > LIMIT:
        raise ValueError('Archive exceeds size limit')
    return path


def stage_apps(stage, local=None, progress=print, recover=None):
    """Stream online ZIPs into owned upstream subfolders; clean up only our own files."""
    stage.mkdir()
    index = None
    archives = local_archives(local) if local is not None else None
    progress('Source: local ZIP files (offline)' if archives is not None else 'Source: verified upstream downloads (online)')
    report, skipped, manual = [], [], []
    for i, app in enumerate(APPS, 1):
        progress(f'[{i}/{len(APPS)}] {app["name"]}')
        replacement = None
        while True:
            # One uniquely owned directory per attempt. Never overwrite/delete the
            # user's upstream ZIPs, including an archive with the same app name.
            with ExitStack() as cleanup:
                try:
                    local_file = replacement or (archives[app['id']] if archives is not None else None)
                    osc_verified = upstream_verified = False
                    if local_file is not None:
                        data = read_local(local_file)
                        url = app['url']
                        source = local_file.name
                    else:
                        UPSTREAM.mkdir(parents=True, exist_ok=True)
                        folder = Path(cleanup.enter_context(tempfile.TemporaryDirectory(dir=UPSTREAM, prefix='download-')))
                        target = folder / (app['id'] + '.zip')
                        progress('Downloading to: ' + str(target))
                        if app['id'].casefold() in OFFICIAL_RELEASES:
                            app_id = app['id'].casefold()
                            data, url = official_release(app_id, target), OFFICIAL_RELEASES[app_id][0]
                            upstream_verified = True
                            source = 'Official release'
                        else:
                            if index is None:
                                index = catalog()
                            data, url = verified_download(app, index, progress, target)
                            osc_verified = upstream_verified = True
                            source = 'OSC download'
                    if data.stat().st_size > LIMIT:
                        raise ValueError('Archive exceeds size limit')
                    validate_paths(data, stage)
                    # Validate every member and conflict before modifying the stage.
                    with tempfile.TemporaryDirectory() as work:
                        candidate = Path(work)
                        boots = unpack(data, candidate)
                        for path in candidate.rglob('*'):
                            dest = stage / path.relative_to(candidate)
                            if dest.exists() and (path.is_dir() != dest.is_dir() or
                                (path.is_file() and file_hash(path) != file_hash(dest))):
                                raise ValueError('Conflicting file: ' + str(path.relative_to(candidate)))
                except Exception as exc:
                    if recover is None or archives is not None:
                        raise RuntimeError(f'{app["name"]}: {exc}') from exc
                    # Remove our failed download before prompting; manual ZIPs remain.
                    cleanup.close()
                    action, path = recover(app, str(exc))
                    if action == 'skip':
                        skipped.append(app['name'])
                        report.append({'id': app['id'], 'status': 'skipped', 'reason': str(exc),
                                       'osc_checksum_verified': False, 'upstream_checksum_verified': False})
                        progress('Skipped: ' + app['name'])
                        break
                    if action == 'local' and path is not None:
                        replacement = Path(path)
                        progress('Using user-selected ZIP: ' + replacement.name)
                    elif action == 'retry':
                        replacement = None
                        index = None
                        progress('Retrying: ' + app['name'])
                    else:
                        raise RuntimeError('Cancelled; no output written.') from exc
                    continue
                # A merge I/O failure is fatal. The output stage is discarded.
                boots = unpack(data, stage)
                if replacement is not None:
                    manual.append(app['name'])
                report.append({'id': app['id'], 'status': 'included', 'url': url,
                               'sha256': file_hash(data),
                               'osc_checksum_verified': osc_verified, 'upstream_checksum_verified': upstream_verified,
                               'input': source, 'boot_files': boots})
                if local_file is None:
                    cleanup.close()
                    progress('Extracted; downloaded ZIP removed: ' + app['name'])
                break
    if len(skipped) == len(APPS):
        raise RuntimeError('No applications included. No output written.')
    for directory in DIRS + ('genplus/bios',):
        (stage / directory).mkdir(parents=True, exist_ok=True)
    stage_dualshock3(stage, report)
    progress('DualShock 3 USB profiles staged for included compatible apps.')
    (stage / 'wii-retro-manifest.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    (stage / 'WII-RETRO-README.txt').write_text(
        'Personal SD build. Third-party licenses apply. No commercial games, BIOS or firmware intentionally added. '
        'Upstream archives may contain demo assets. DualShock 3 USB profiles: see WII-RETRO-DUALSHOCK3.txt. No console system modifications by this installer.\n'
        + 'Skipped: ' + (', '.join(skipped) or 'none') + '\n'
        + 'Manually supplied (not verified against upstream): ' + (', '.join(manual) or 'none') + '\n',
        encoding='utf-8')
    return skipped, manual


def check_destination(destination, mode):
    if mode == 'sd':
        if not destination.is_dir() or destination.is_symlink() or any(destination.iterdir()):
            raise ValueError('Select an existing EMPTY folder or FAT32 SD card. Nothing is formatted or overwritten.')
    elif destination.exists() or destination.is_symlink() or not destination.parent.is_dir():
        raise ValueError('Choose a new ZIP filename in an existing folder.')


def publish(stage, destination, mode):
    check_destination(destination, mode)
    created = []
    try:
        if mode == 'zip':
            with destination.open('xb') as f:
                created.append(destination)
                with zipfile.ZipFile(f, 'w', zipfile.ZIP_DEFLATED) as z:
                    for p in sorted(stage.rglob('*')):
                        z.write(p, p.relative_to(stage))
        else:
            for p in sorted(stage.rglob('*')):
                target = destination / p.relative_to(stage)
                if p.is_dir():
                    target.mkdir()
                    created.append(target)
                else:
                    with target.open('xb') as f:
                        created.append(target)
                        with p.open('rb') as src:
                            shutil.copyfileobj(src, f)
    except BaseException:
        for p in reversed(created):
            try:
                p.rmdir() if p.is_dir() else p.unlink()
            except OSError:
                pass
        raise


def prepare(destination, mode, local=None, progress=print, recover=None):
    check_destination(destination, mode)
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / 'sd'
        result = stage_apps(stage, local, progress, recover)
        progress('All packages staged. Writing output...')
        publish(stage, destination, mode)
    progress('Done: ' + str(destination))
    return result


def gui():
    # Keep the DLL directory handle alive for the lifetime of the GUI.
    dll_scope = None
    if sys.platform == 'win32' and (Path(sys.executable).parent / 'python313._pth').is_file():
        import os
        dll_scope = os.add_dll_directory(str(Path(sys.executable).parent))
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    root = tk.Tk()
    root.title('Wii Retro Kit ' + VERSION)
    root.resizable(False, False)
    frame = ttk.Frame(root, padding=20)
    frame.grid()
    ttk.Label(frame, text='Prepare your Wii SD card', font=('TkDefaultFont', 15, 'bold')).grid(sticky='w')
    ttk.Label(frame, text='Nine homebrew apps + DualShock 3 USB profiles.\nNo formatting, no overwriting, no cIOS installation.').grid(sticky='w', pady=(8, 12))
    source = tk.StringVar(value='online')
    source_box = ttk.LabelFrame(frame, text='Application source', padding=8)
    source_box.grid(row=2, column=0, columnspan=2, sticky='ew')
    choices = [ttk.Radiobutton(source_box, text='Download automatically', variable=source, value='online'),
               ttk.Radiobutton(source_box, text='Use existing ZIP files (offline)', variable=source, value='local')]
    for choice in choices:
        choice.pack(anchor='w')
    log = tk.Text(frame, width=65, height=13, state='disabled')
    log.grid(row=3, column=0, columnspan=2, pady=10)
    events = queue.Queue()
    busy = False
    def recovery_dialog(app, error):
        dialog = tk.Toplevel(root)
        dialog.title('Download problem')
        dialog.transient(root)
        dialog.resizable(False, False)
        panel = ttk.Frame(dialog, padding=16)
        panel.pack(fill='both', expand=True)
        ttk.Label(panel, text=app['name'] + ' could not be prepared', font=('TkDefaultFont', 12, 'bold')).pack(anchor='w')
        ttk.Label(panel, text='The download failed verification or could not be opened. You can continue without this application.', wraplength=480).pack(anchor='w', pady=8)
        ttk.Label(panel, text=error, wraplength=480).pack(anchor='w', pady=8)
        choice = [('cancel', None)]
        def finish(action, path=None):
            choice[0] = (action, path)
            dialog.destroy()
        def choose_local():
            path = filedialog.askopenfilename(parent=dialog, title='Select the original ZIP for ' + app['name'], filetypes=[('ZIP archives', '*.zip')])
            if path:
                if messagebox.askyesno('Confirm local ZIP', 'Use this ZIP from your own trusted source? Its contents will be checked, but its upstream checksum will not be verified.', parent=dialog):
                    finish('local', path)
        actions = ttk.Frame(panel)
        actions.pack(fill='x', pady=(8, 0))
        ttk.Button(actions, text='Retry', command=lambda: finish('retry')).pack(side='left', padx=3)
        ttk.Button(actions, text='Select local ZIP', command=choose_local).pack(side='left', padx=3)
        ttk.Button(actions, text='Skip application', command=lambda: finish('skip')).pack(side='left', padx=3)
        ttk.Button(actions, text='Cancel build', command=lambda: finish('cancel')).pack(side='left', padx=3)
        dialog.protocol('WM_DELETE_WINDOW', lambda: finish('cancel'))
        dialog.grab_set()
        root.wait_window(dialog)
        return choice[0]

    def ask_recovery(app, error):
        response = queue.Queue(maxsize=1)
        events.put(('recover', (app, error, response)))
        return response.get()

    def start(mode):
        nonlocal busy
        if busy:
            return
        local = None
        if source.get() == 'local':
            folder = filedialog.askdirectory(title='Choose folder containing the nine original ZIP files')
            if not folder:
                return
            local = Path(folder)
            try:
                local_archives(local)
            except ValueError as exc:
                messagebox.showerror('Local ZIP files', str(exc))
                return
        value = (filedialog.askdirectory(title='Choose an empty SD card/folder') if mode == 'sd' else
                 filedialog.asksaveasfilename(defaultextension='.zip', initialfile='Wii-Retro-Kit.zip', filetypes=[('ZIP', '*.zip')]))
        if not value:
            return
        destination = Path(value)
        if not messagebox.askyesno('Confirm destination', f'Prepare {destination}? Existing files will never be overwritten.'):
            return
        busy = True
        for b in buttons + choices:
            b.state(['disabled'])
        def worker():
            try:
                skipped, manual = prepare(destination, mode, local=local,
                    progress=lambda s: events.put(('log', s)), recover=ask_recovery)
                summary = f'Output ready: {len(APPS) - len(skipped)}/{len(APPS)} applications included.'
                if skipped:
                    summary += '\nSkipped: ' + ', '.join(skipped)
                if manual:
                    summary += '\nLocal ZIPs (not upstream-verified): ' + ', '.join(manual)
                summary += '\nSee wii-retro-manifest.json. Safely eject your SD before removing it.'
                events.put(('done', summary))
            except Exception as e:
                events.put(('error', str(e)))
        threading.Thread(target=worker, daemon=False).start()
    def poll():
        nonlocal busy
        while not events.empty():
            kind, value = events.get_nowait()
            if kind == 'recover':
                app, error, response = value
                try:
                    response.put(recovery_dialog(app, error))
                except Exception:
                    response.put(('cancel', None))
                continue
            log.configure(state='normal')
            log.insert('end', value + '\n')
            log.see('end')
            log.configure(state='disabled')
            if kind != 'log':
                busy = False
                for b in buttons + choices:
                    b.state(['!disabled'])
                (messagebox.showerror if kind == 'error' else messagebox.showinfo)('Wii Retro Kit', value)
        root.after(100, poll)
    buttons = [ttk.Button(frame, text='Prepare SD card', command=lambda: start('sd')),
               ttk.Button(frame, text='Create ZIP', command=lambda: start('zip'))]
    for i, b in enumerate(buttons):
        b.grid(row=4, column=i, padx=4, sticky='ew')
    root.protocol('WM_DELETE_WINDOW', lambda: messagebox.showinfo('Please wait', 'Preparation is still running.') if busy else root.destroy())
    root.after(100, poll)
    root.mainloop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--sd', type=Path, help='Existing empty SD card or folder')
    group.add_argument('--zip', type=Path, help='New ZIP output filename')
    parser.add_argument('--local', type=Path, help='Use locally acquired ZIPs instead of downloading')
    args = parser.parse_args()
    if not args.sd and not args.zip:
        if args.local:
            parser.error('--local requires --sd or --zip')
        gui()
    else:
        try:
            prepare(args.sd or args.zip, 'sd' if args.sd else 'zip', args.local)
        except Exception as exc:
            parser.exit(1, f'Error: {exc}\n')


if __name__ == '__main__':
    main()
