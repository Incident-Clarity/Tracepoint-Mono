"""Build the approved 1.1 web assets from the CHG-002 glyphs."""
from pathlib import Path
from subprocess import run
from sys import executable
from fontTools.ttLib import TTFont

root = Path(__file__).resolve().parent
run([executable, root/'CHG-002/prototype.py'], check=True)
src = root/'CHG-002/specimen'
dest = root/'1.1'
dest.mkdir(exist_ok=True)
for path in src.glob('preview-*.woff2'):
    font = TTFont(path, recalcTimestamp=False)
    for record in font['name'].names:
        if record.nameID in (1,3,4,6):
            record.string = record.toUnicode().replace(' Preview','').replace('MonoPreview','Mono').encode(record.getEncoding())
    target = dest/path.name.replace('preview-', 'tracepoint-mono-1.1-')
    font.save(target)
    result = TTFont(target)
    assert result['name'].getDebugName(1) == 'Tracepoint Mono'
    assert result['name'].getDebugName(5) == 'Version 1.100'
    assert set(result.getBestCmap()) == set(font.getBestCmap())
notice = (src/'Tracepoint-Mono-OFL.txt').read_text()
(dest/'Tracepoint-Mono-OFL.txt').write_text(''.join(line.rstrip()+'\n' for line in notice.splitlines()))
css = (src/'preview.css').read_text().replace('Mono Preview','Mono').replace('url("preview-', 'url("/fonts/tracepoint-mono-1.1-')
(dest/'fonts.css').write_text(css)
