# Tracepoint Mono

![Tracepoint Mono LinkedIn card showing the diamond zero, distinct 1, I and l, a code sample, and Regular, Medium and Bold weights](assets/tracepoint-mono.svg)

A monospaced family built for [Incident Clarity](https://incidentclarity.dpdns.org/). A diamond marks zero, a curled foot distinguishes lowercase l, and clipped terminals carry through the letters and punctuation.

**[Download v1.2.0](https://github.com/Incident-Clarity/Tracepoint-Mono/releases/download/v1.2.0/Tracepoint-Mono-1.2.0.zip)** · [SHA-256](https://github.com/Incident-Clarity/Tracepoint-Mono/releases/download/v1.2.0/SHA256SUMS) · [Installation](INSTALL.md) · [Changelog](CHANGELOG.md)

| Weight | Desktop | Web |
|---|---|---|
| 400 | Regular | Core and extended WOFF2 |
| 500 | Medium | Core and extended WOFF2 |
| 700 | Bold | Core and extended WOFF2 |

Open `specimen.html` inside the extracted kit to try all three weights offline. Each desktop font contains 2,689 mapped characters. The web stylesheet requests additional scripts and symbols as needed.

[Download the card as PNG (1200x1200)](assets/tracepoint-mono-linkedin.png)

## Build from source

Tested on Linux with [Blood](https://blood-lang.org/) 0.0.25, Google's WOFF2 encoder, GNU coreutils, Info-ZIP zip and unzip. On Ubuntu install the system tools with `sudo apt install woff2 coreutils zip unzip`. The build runs from the repository root without network access or a Python environment.

```sh
blood test
blood run
(cd dist && sha256sum -c SHA256SUMS)
(cd dist/Tracepoint-Mono-1.2.0 && sha256sum -c SHA256SUMS)
```

[font.blood](font.blood) compiles quadratic contours, reconstructs TrueType glyph and location tables, and recalculates SFNT checksums. [main.blood](main.blood) builds the desktop and web faces, invokes the WOFF2 encoder, and assembles the checksummed ZIP under `dist/`. For a byte-for-byte comparison with the published build, run `(cd dist && sha256sum -c ../checksums/1.2.0.sha256)`. Encoder versions can affect compressed bytes.

## How the specimen is drawn

[specimen.blood](specimen.blood) reads the three desktop fonts and turns their TrueType contours into SVG paths. Run `blood run` to regenerate [the full-size specimen](assets/tracepoint-mono-specimen.svg) alongside the kit. The image needs no installed fonts, scripts or external resources.

![Tracepoint Mono full-size vector specimen](assets/tracepoint-mono-specimen.svg)

## Design sources

The base SFNT tables in [sources](sources) come from the approved Tracepoint Mono 1.1 design, derived from Iosevka Extended 34.9.2. The original upstream conversion used FontTools and is preserved in [the previous revision](https://github.com/Incident-Clarity/Tracepoint-Mono/tree/7c87dbe). The Blood build starts from these prepared masters. Desktop and core masters leave 13 glyphs empty and supply six outlines that Blood replaces. The extended master contains the remaining scripts and symbols.

Edit `sources/400.points`, `500.points` or `700.points`. Each block begins with the numeric glyph ID and a label. Each following line is a closed contour of space-separated `x,y,onCurve` triples. A flag of 0 means a quadratic control point. Keep the 600-unit advance, winding, bounding box and existing master metrics in mind when editing. Run the tests and check the offline specimen after changes.

## License

SIL Open Font License 1.1. See the [combined notice](1.2/Tracepoint-Mono-OFL.txt) and [original notice](Iosevka-OFL.txt). Copyright belongs to Renzhi Li for Iosevka and Incident Clarity (Aayan) for the Tracepoint Mono modifications.
