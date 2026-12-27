# Tracepoint Mono

Local release candidate **1.1.0**. A monospaced family derived from Iosevka Extended 34.9.2 for Incident Clarity. The diamond inside zero, angled terminals and curled lowercase l help distinguish similar characters. The three upright weights are Regular 400, Medium 500 and Bold 700.

## Try it offline

After building, extract `dist/Tracepoint-Mono-1.1.0.zip` and open `specimen.html` in a browser. [Installation](INSTALL.md) covers desktop and web use. The [comparison](CHG-002/comparison.html) shows the previous design alongside the CHG-002 prototype.

## Build and verify

Run these commands in the project root with Python 3.13 and uv. The checked-in 1.0 baseline lets you build the kit without a separate Iosevka download.

```sh
uv venv --python 3.13
uv pip install -r requirements.txt
.venv/bin/python package.py
.venv/bin/python verify.py
(cd dist && sha256sum -c ../checksums/1.1.0.sha256)
```

To regenerate the baseline first, run these commands after dependency installation and before packaging. The build checks the archive against the SHA-256 pinned in build.py before reading its contents.

```sh
curl -fL --retry 3 https://github.com/be5invis/Iosevka/releases/download/v34.9.2/PkgWebFont-Iosevka-34.9.2.zip -o /tmp/iosevka-34.9.2.zip
.venv/bin/python build.py /tmp/iosevka-34.9.2.zip
```

| Input or output | Purpose |
|---|---|
| build.py and 1.0 | Baseline glyphs, subset and metadata |
| CHG-002/prototype.py | 1.1 glyphs and Unicode ranges |
| release.py and 1.1 | Web files with the blog's absolute font paths |
| package.py and dist | Local ZIP with desktop fonts, portable web CSS, specimen, checksums, notices and instructions |
| verify.py | Checks ZIP integrity, font metadata, coverage, outlines and metrics. Pass `--blog /path/to/checkout` to compare the bundled web assets with a local site without writing to it. |
| .github/workflows/build.yml | Manual verification only. No release, upload or deployment step. |

The expected checksum is versioned separately from the generated ZIP. Change it only after reviewing a deliberate version update. [Version history](CHANGELOG.md) records the design changes. The repository has no dependency on a running server or blog checkout.

## Rights

The font software is distributed under the SIL Open Font License 1.1. Keep the [Iosevka notice](Iosevka-OFL.txt) and [combined notice](1.1/Tracepoint-Mono-OFL.txt) with the fonts. The notices credit Renzhi Li for Iosevka and Incident Clarity (Aayan) for the Tracepoint Mono modifications.
