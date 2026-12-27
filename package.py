"""Build a local, deterministic web and desktop kit. No upload step."""
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from shutil import copyfile
from subprocess import run
from sys import executable
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
VERSION = '1.1.0'
KIT = f'Tracepoint-Mono-{VERSION}'
FACES = [(400, 76, 'Regular'), (500, 90, 'Medium'), (700, 122, 'Bold')]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def desktop(font, style, path):
    font.flavor = None
    family = 'Tracepoint Mono'
    names = font['name']
    # Legacy Windows style linking treats Medium as a separate regular family.
    fields = {
        1: family + (' Medium' if style == 'Medium' else ''),
        2: 'Regular' if style == 'Medium' else style,
        3: f'IncidentClarity:TracepointMono-{style}:1.100',
        4: f'{family} {style}',
        6: f'TracepointMono-{style}',
        16: family,
        17: style,
    }
    for name_id, value in fields.items():
        names.setName(value, name_id, 3, 1, 0x409)
    font.save(path)


def assemble(kit):
    web = kit / 'web'
    ttf = kit / 'desktop'
    web.mkdir(parents=True)
    ttf.mkdir()
    full_face = run_path(str(ROOT/'CHG-002/prototype.py'))['full_face']
    for weight, stem, style in FACES:
        desktop(full_face(weight, stem), style, ttf/f'TracepointMono-{style}.ttf')
        for part in ('core', 'extra'):
            name = f'tracepoint-mono-1.1-{weight}-{part}.woff2'
            copyfile(ROOT/'1.1'/name, web/name)
    css = (ROOT/'1.1/fonts.css').read_text().replace('url("/fonts/', 'url("./')
    (web/'fonts.css').write_text(css)
    for item in ['Iosevka-OFL.txt', 'CHANGELOG.md', 'specimen.html', 'INSTALL.md']:
        copyfile(ROOT/item, kit/item)
    copyfile(ROOT/'1.1/Tracepoint-Mono-OFL.txt', kit/'OFL.txt')
    files = sorted(p for p in kit.rglob('*') if p.is_file())
    (kit/'SHA256SUMS').write_text(''.join(f'{digest(p)}  {p.relative_to(kit).as_posix()}\n' for p in files))


def main():
    run([executable, ROOT/'release.py'], check=True)
    out = ROOT/'dist'
    out.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp:
        kit = Path(tmp)/KIT
        assemble(kit)
        archive = Path(tmp)/(KIT+'.zip')
        with ZipFile(archive, 'w') as z:
            for file in sorted(p for p in kit.rglob('*') if p.is_file()):
                info = ZipInfo(file.relative_to(tmp).as_posix(), (2026, 12, 27, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                z.writestr(info, file.read_bytes())
        archive.replace(out/archive.name)
    sums = f'{digest(out/archive.name)}  {archive.name}\n'
    (out/'SHA256SUMS').write_text(sums)
    print(sums.strip())


if __name__ == '__main__':
    main()
