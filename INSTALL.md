# Tracepoint Mono 1.2.0

Verify the extracted files with `sha256sum -c SHA256SUMS` in this directory. Open `specimen.html` locally to compare the three weights.

## Desktop

Open the three TTFs in `desktop/` with your operating system's font manager and install them. Restart your editor and select Tracepoint Mono. Older Windows applications may list Medium separately. Remove an earlier installation before installing this version.

## Web

Copy the entire `web/` directory into the site. Link its stylesheet and use a fallback for unsupported scripts and emoji.

```html
<link rel="stylesheet" href="web/fonts.css">
<style>code { font-family: "Tracepoint Mono", monospace; }</style>
```

Use weights 400, 500 and 700. Each weight has two complementary files. Keep both with the CSS. Include OFL.txt and Iosevka-OFL.txt when redistributing.

Version 1.2.0 uses font revision 1.200. The desktop files contain all 2,689 mapped code points in each weight. Normal text advances one 600-unit cell. Combining marks and double-width symbols can advance zero or two cells.
