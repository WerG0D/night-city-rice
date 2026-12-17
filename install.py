#!/usr/bin/env python3
"""Install Night City Rice for the current user or restore a previous installation."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
from datetime import datetime

root = Path(__file__).resolve().parent
home = Path.home()
share = home / '.local/share'
terminal = home / '.config/night-city'
state = home / '.local/state/night-city-rice'
wall = share / 'plasma/wallpapers/io.github.werg0d.midnight'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def restore(folder):
    manifest = json.loads((folder / 'manifest.json').read_text())
    for relative, info in manifest.items():
        target = home / relative
        if target.is_symlink() or target.exists() and (
                not target.is_file() or digest(target) != info['installed']):
            print('Kept locally modified file:', target)
            continue
        if info['existed']:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(folder / 'files' / relative, target)
        else:
            target.unlink(missing_ok=True)
    for path in [wall / 'contents/ui', wall / 'contents', wall, terminal]:
        if path.is_dir() and not path.is_symlink() and not any(path.iterdir()):
            path.rmdir()
    print('Restore complete. Backup retained at', folder)


def profiles():
    tracks = {
        'samurai': None,
        'arasaka': ('38;2;255;48;58', 'A R A S A K A', 'Battleground Arasaka', 'Paul Leonard-Morgan'),
        'david': ('38;2;80;255;98', 'E D G E R U N N E R S', 'I Really Want to Stay at Your House',
                  'Rosa Walton & Hallie Coggins')
    }
    for name, track in tracks.items():
        for small in (False, True):
            cfg = json.loads((root / 'terminal/config.jsonc').read_text())
            stem = name + ('-small' if small else '')
            logo = 'compact.txt' if stem == 'samurai-small' else stem + '.txt'
            cfg['logo'].update(source=str(terminal / logo), position='auto')
            modules = cfg['modules']
            if track:
                color, label, title, artist = track
                cfg['logo']['color'] = {'1': color}
                modules[5:6] = [
                    dict(type='custom', format=f'\033[1;{color}m{label}   //   {title.upper()}\033[0m'),
                    dict(type='custom', format=f'\033[38;2;176;193;214m{artist}\033[0m')]
            if small:
                cfg['modules'] = modules[5:]
            limit = 48 if small else 58
            modules[-1]['text'] = f"fortune -s -n {limit} | tr -s '[:space:]' ' '"
            filename = 'config' if stem == 'samurai' else stem
            yield terminal / (filename + '.jsonc'), json.dumps(cfg, indent=2).encode()


def payload(mode):
    if mode in ('terminal', 'all'):
        for path in (root / 'terminal').iterdir():
            if path.suffix in ('.txt', '.conf', '.toml', '.sh', '.fish'):
                yield terminal / path.name, path.read_bytes()
        yield from profiles()
        conf = str(terminal / 'kitty.conf').replace('%', '%%')
        if any(c in conf for c in ('"', '\\', '$', chr(96), '\n', '\r')):
            raise SystemExit('The KDE launcher does not support this home directory path')
        yield share / 'applications/night-city.desktop', f"""[Desktop Entry]
Type=Application
Name=Night City Terminal
Icon=utilities-terminal
Exec=kitty --config "{conf}"
Categories=System;TerminalEmulator;
""".encode()
    if mode in ('desktop', 'all'):
        for path in (root / 'Midnight').rglob('*'):
            if path.is_file() and path.suffix in ('.qml','.png','.qsb','.frag','.json','.conf'):
                yield wall / path.relative_to(root / 'Midnight'), path.read_bytes()
        for target, name in [(share / 'color-schemes/Orbital.colors','Orbital.colors'),
                             (share / 'icons/night-city.svg','orbital.svg'),
                             (home / '.config/btop/themes/Orbital.theme','Orbital.theme'),
                             (home / '.config/cava/night-city.conf','cava.conf')]:
            yield target, (root / 'extras' / name).read_bytes()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=('terminal','desktop','all','restore'), nargs='?', default='all')
    cli.add_argument('--backup', type=Path)
    cli.add_argument('--dry-run', action='store_true')
    args = cli.parse_args()
    if args.mode == 'restore':
        if args.dry_run or not args.backup:
            cli.error('Use restore --backup PATH')
        restore(args.backup)
        return
    files = dict(payload(args.mode))
    for path in files:
        if path.is_symlink() or path.exists() and not path.is_file() or not path.resolve().is_relative_to(home.resolve()):
            raise SystemExit(f'Unsafe or incompatible destination: {path}')
        if args.dry_run:
            print(path)
    if args.dry_run:
        return
    folder = state / datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    folder.mkdir(mode=0o700, parents=True)
    manifest = {}
    for path, data in files.items():
        relative = str(path.relative_to(home))
        manifest[relative] = dict(installed=hashlib.sha256(data).hexdigest(), existed=path.exists())
        if path.exists():
            saved = folder / 'files' / relative
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, saved)
    (folder / 'manifest.json').write_text(json.dumps(manifest, indent=2))
    print('Backup:', folder)
    try:
        for path, data in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
                tmp.write(data)
            os.replace(tmp.name, path)
    except OSError:
        restore(folder)
        raise
    print('Installation complete. See Activation in the README.')


if __name__ == '__main__':
    main()
