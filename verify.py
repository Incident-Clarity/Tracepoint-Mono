"""Verify the package, optionally checking an existing Tracepoint checkout."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from fontTools.ttLib import TTFont

from package import FACES, KIT, ROOT, digest


def verify(blog=None):
    archive = ROOT/'dist'/f'{KIT}.zip'
    assert (ROOT/'dist/SHA256SUMS').read_text().strip() == f'{digest(archive)}  {archive.name}'
    with ZipFile(archive) as z:
        assert z.testzip() is None
        files = {p.removeprefix(KIT+'/'): z.read(p) for p in z.namelist()}

    checks = files.pop('SHA256SUMS').decode()
    assert checks == ''.join(f'{sha256(data).hexdigest()}  {name}\n' for name, data in sorted(files.items()))
    assert files['OFL.txt'] == (ROOT/'1.1/Tracepoint-Mono-OFL.txt').read_bytes()
    assert files['Iosevka-OFL.txt'] == (ROOT/'Iosevka-OFL.txt').read_bytes()
    if blog:
        assert files['OFL.txt'] == (blog/'static/fonts/Tracepoint-Mono-OFL.txt').read_bytes()
        assert files['web/fonts.css'].replace(b'url("./', b'url("/fonts/') == (blog/'themes/tracepoint/assets/css/fonts.css').read_bytes()
    for weight, _, style in FACES:
        desktop = TTFont(BytesIO(files[f'desktop/TracepointMono-{style}.ttf']))
        assert desktop['name'].getDebugName(16) == 'Tracepoint Mono'
        assert desktop['name'].getDebugName(17) == style
        assert desktop['name'].getDebugName(6) == f'TracepointMono-{style}'
        cmap = desktop.getBestCmap()
        assert len(cmap) == 2689
        assert all(desktop['hmtx'][cmap[i]][0] == 600 for i in range(32,127))
        assert {desktop['hmtx'][g][0] for g in cmap.values()} == {0,600,1200}
        seen = set()
        for part in ('core', 'extra'):
            filename = f'tracepoint-mono-1.1-{weight}-{part}.woff2'
            data = files['web/'+filename]
            assert filename.encode() in files['web/fonts.css']
            if blog:
                assert data == (blog/'static/fonts'/filename).read_bytes(), filename
            web = TTFont(BytesIO(data))
            assert web['name'].getDebugName(1) == 'Tracepoint Mono'
            for font in (desktop,web):
                assert font['OS/2'].usWeightClass == weight
                assert font['name'].getDebugName(5) == 'Version 1.100'
                assert font['post'].isFixedPitch and font['head'].unitsPerEm == 1000
                assert 'Preview' not in font['name'].getDebugName(4)
                assert 'Renzhi Li' in font['name'].getDebugName(0)
                assert 'Incident Clarity' in font['name'].getDebugName(0)
                assert 'Open Font License' in font['name'].getDebugName(13)
            for cp, glyph in web.getBestCmap().items():
                assert cp not in seen
                seen.add(cp)
                assert desktop['hmtx'][cmap[cp]] == web['hmtx'][glyph]
                for table, key in [(desktop, cmap[cp]), (web, glyph)]:
                    coords, ends, flags = table['glyf'][key].getCoordinates(table['glyf'])
                    signature = (list(coords), list(ends), list(flags))
                    if table is desktop:
                        expected = signature
                    else:
                        assert signature == expected, (weight, cp)
        assert seen == set(cmap)
        print(f'{style}: {len(seen)} matching desktop/web characters, names and metrics verified')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run verification without Python optimization')
    parser = ArgumentParser()
    parser.add_argument('--blog', type=Path)
    verify(parser.parse_args().blog)
