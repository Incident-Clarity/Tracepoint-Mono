"""Build the opt-in CHG-002 specimen from our existing Iosevka-based 1.000 files."""
from copy import deepcopy
from pathlib import Path
from shutil import copyfile

from fontTools import subset
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "1.0"
OUT = HERE / "specimen"
OUT.mkdir(exist_ok=True)
# Common Latin text, combining accents, punctuation, arrows and terminal box rules.
RANGES = [(32, 255), (0x300, 0x36F), (0x2000, 0x206F), (0x2190, 0x21FF), (0x2500, 0x257F)]
CORE = {cp for start, end in RANGES for cp in range(start, end+1)}


def redraw(font, w):
    cmap = font.getBestCmap()

    def shape(char, path):
        pen = TTGlyphPen(None)
        parse_path(path, pen)
        name = cmap[ord(char)]
        glyph = pen.glyph()
        glyph.recalcBounds(font["glyf"])
        font["glyf"][name] = glyph
        font["hmtx"][name] = 600, glyph.xMin

    # Clipped entry, short shoulder and a single flat stem.
    shape('r', f"""M135 0 V486 L169 520 H{135+w} V395
        Q{260+w//2} 528 438 528 H519 V{556-w} L489 {526-w} H450
        Q{135+w} {526-w} {135+w} 210 V0 Z""")
    # A stepped crossbar following the same cut as the lowercase r.
    x, b = 209, 209+w
    shape('t', f"""M72 {520-w} V490 L102 520 H{x} V665 L{b} 727 V520
        H506 V{550-w} L476 {520-w} H{b} V183 Q{b} {w-5} 406 {w-5}
        H520 V25 L487 -8 H402 Q{x} -8 {x} 180 V{520-w} Z""")
    # A hooked baseline makes l distinct from capital I and digit 1.
    x, b = 232, 232+w
    shape('l', f"""M94 {735-w} V700 L129 735 H{b} V205
        Q{b} {w-5} 423 {w-5} Q470 {w-5} 522 {w+21}
        V24 Q478 -8 413 -8 Q{x} -8 {x} 197 V{735-w} Z""")
    # Double-storey a with an open top and a horizontal counter.
    edge = 519-w
    stroke = w-9
    shape('a', f"""M102 419 Q166 528 314 528 Q519 528 519 324 V0 H{edge}
        V62 Q{edge-56} -8 245 -8 Q67 -8 67 149 Q67 314 283 314
        H{edge} V327 Q{edge} {528-stroke} 307 {528-stroke}
        Q211 {528-stroke} 154 {392-w//3} Z
        M{edge} {314-stroke} H284 Q{67+w} {314-stroke} {67+w} 151
        Q{67+w} {stroke-8} 254 {stroke-8} Q{edge} {stroke-8} {edge} 186 Z""")
    # A rising flag and short two-sided foot set the 1 apart in logs.
    x, b = 302-w//2, 302+w//2
    shape('1', f"""M90 0 V{w-32} L122 {w} H{x} V{736-w}
        L105 {507-w//3} V{603-w//3} L{x} 735 H{b} V{w} H508 V32 L476 0 Z""")


def full_face(weight, w):
    source = SOURCE / f"tracepoint-mono-{weight}.woff2"
    f = TTFont(source, recalcTimestamp=False)
    for record in f["name"].names:
        if record.nameID in (1, 3, 4, 5, 6):
            text = record.toUnicode().replace('Tracepoint Mono', 'Tracepoint Mono Preview').replace('TracepointMono-', 'TracepointMonoPreview-').replace('1.000', '1.100')
            record.string = text.encode(record.getEncoding())
    f["head"].fontRevision = 1.1
    redraw(f, w)
    return f


def build(weight, w):
    f = full_face(weight, w)
    original = f.getBestCmap().copy()
    for part, points in [('core', CORE), ('extra', set(original)-CORE)]:
        font = deepcopy(f)
        options = subset.Options()
        options.name_IDs = ['*']
        options.name_languages = ['*']
        sub = subset.Subsetter(options=options)
        sub.populate(unicodes=points)
        sub.subset(font)
        path = OUT / f"preview-{weight}-{part}.woff2"
        font.save(path)
        check = TTFont(path)
        assert set(check.getBestCmap()) == set(original) & points
        assert check["name"].getDebugName(0) == f["name"].getDebugName(0)
        assert check["OS/2"].usWeightClass == weight
        assert all(check["hmtx"][glyph][0] == f["hmtx"][original[cp]][0]
                   for cp, glyph in check.getBestCmap().items())
        print(weight, part, path.stat().st_size, len(check.getBestCmap()))


if __name__ == '__main__':
    for weight, stem in [(400,76), (500,90), (700,122)]:
        build(weight, stem)
    # Limit both faces so unsupported emoji go directly to system fallback.
    def css_range(intervals):
        return ", ".join(f"U+{lo:04X}-{hi:04X}" for lo, hi in intervals)

    extra = [(hi+1, lo-1) for (_, hi), (lo, _) in zip(RANGES, RANGES[1:])]
    extra.append((RANGES[-1][1]+1, 0x25FF))
    ranges = {"core": css_range(RANGES), "extra": css_range(extra)}

    css = []
    for weight in (400, 500, 700):
        for part in ("extra", "core"):
            rule = (f'@font-face {{\n  font-family: "Tracepoint Mono Preview";\n'
                    f'  font-weight: {weight};\n  font-display: swap;\n'
                    f'  src: url("preview-{weight}-{part}.woff2") format("woff2");\n')
            rule += f"  unicode-range: {ranges[part]};\n"
            css.append(rule+"}\n")
    (OUT/"preview.css").write_text("\n".join(css))
    copyfile(SOURCE/'Tracepoint-Mono-OFL.txt', OUT/'Tracepoint-Mono-OFL.txt')
