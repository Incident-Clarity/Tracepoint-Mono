"""Build the three Tracepoint Mono web fonts from the official Iosevka web archive."""
from hashlib import sha256
from pathlib import Path
from sys import argv
from zipfile import ZipFile

from fontTools import subset
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "1.0"
CREDIT = "Copyright (c) 2026, Incident Clarity (Aayan), Tracepoint Mono modifications."
LICENSE = (HERE / "Iosevka-OFL.txt").read_text()
DIGEST = "b3a571f96eee93a681b97a834043e55a23511bdbf6aa380d1ffaa948289142e9"


def draw(font, width):
    """600 unit cells. Clipped terminals, signal dots and an octagonal zero."""
    cmap = font.getBestCmap()

    def install(char, *contours):
        pen = TTGlyphPen(None)
        for points in contours:
            pen.moveTo(points[0])
            for point in points[1:]:
                pen.lineTo(point)
            pen.closePath()
        name = cmap[ord(char)]
        font["glyf"][name] = pen.glyph()
        font["hmtx"][name] = (600, min(x for points in contours for x, _ in points))

    def octagon(x, y, w, h, cut):
        return [(x,y+cut),(x,y+h-cut),(x+cut,y+h),(x+w-cut,y+h),
                (x+w,y+h-cut),(x+w,y+cut),(x+w-cut,y),(x+cut,y)]

    def dot(y):
        radius = 41 + width // 2
        return octagon(300-radius, y-radius, radius*2, radius*2, radius//2)

    install(".", dot(82))
    install(":", dot(82), dot(445))
    install("0", octagon(65,-8,470,751,134),
            octagon(65+width,-8+width,470-2*width,751-2*width,134-width//2)[::-1],
            [(300,290),(235,367),(300,444),(365,367)])
    a, b = 300-width//2, 300+width//2
    install("I", [(76,0),(76,width-35),(111,width),(a,width),(a,735-width),
                  (76,735-width),(76,700),(111,735),(524,735),(524,770-width),
                  (489,735-width),(b,735-width),(b,width),(524,width),(524,35),(489,0)])
    install("T", [(a,0),(a,735-width),(55,735-width),(55,690),(100,735),
                  (545,735),(545,780-width),(500,735-width),(b,735-width),(b,0)])
    install("i", [(89,0),(89,width),(a,width),(a,528-width),(112,528-width),
                  (112,493),(147,528),(b,528),(b,width),(511,width),(511,35),(476,0)], dot(682))
    left = [(162,-65),(162,745),(240,823),(480,823),(480,823-width),
            (162+width,823-width),(162+width,width-143),(480,width-143),(480,-143),(240,-143)]
    install("[", left)
    install("]", [(600-x,y) for x,y in reversed(left)])


def build(archive, style, weight, width):
    suffix = "" if weight == 400 else style
    font = TTFont(archive.open(f"TTF/Iosevka-Extended{suffix}.ttf"), recalcTimestamp=False)
    options = subset.Options()
    options.hinting = False
    options.layout_features = []
    sub = subset.Subsetter(options=options)
    sub.populate(unicodes=[*range(0x20,0x250), *range(0x300,0x530),
                           *range(0x1e00,0x1f00), *range(0x2000,0x2600)])
    sub.subset(font)
    draw(font, width)
    names = font["name"]
    names.names.clear()
    for key, value in {
        0: LICENSE.splitlines()[0] + " " + CREDIT, 1: "Tracepoint Mono", 2: style,
        3: f"IncidentClarity:TracepointMono-{style}:1.000", 4: "Tracepoint Mono " + style,
        5: "Version 1.000", 6: "TracepointMono-" + style,
        9: "Renzhi Li (Iosevka), Incident Clarity (Tracepoint Mono modifications)",
        10: "Derived from Iosevka Extended 34.9.2.", 13: "SIL Open Font License 1.1",
        14: "https://openfontlicense.org/",
    }.items():
        names.setName(value, key, 3, 1, 0x409)
    font["head"].fontRevision = 1.0
    font.flavor = "woff2"
    target = OUT / f"tracepoint-mono-{weight}.woff2"
    font.save(target)
    result = TTFont(target)
    assert result["OS/2"].usWeightClass == weight
    assert all(result["hmtx"][result.getBestCmap()[i]][0] == 600 for i in range(32,127))
    print(target.name, target.stat().st_size)


if __name__ == "__main__":
    source = Path(argv[1])
    if sha256(source.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected Iosevka 34.9.2 web archive")
    OUT.mkdir(parents=True, exist_ok=True)
    with ZipFile(source) as archive:
        for face in [("Regular",400,76), ("Medium",500,90), ("Bold",700,122)]:
            build(archive, *face)
    (OUT / "Tracepoint-Mono-OFL.txt").write_text(CREDIT + "\n" + LICENSE)
