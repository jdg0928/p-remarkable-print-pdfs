# reMarkable notebooks to printable PDFs

This tool turns reMarkable notebook pages, exported as SVG files, into PDFs that print cleanly on letter or A4 paper.

On a reMarkable with infinite scroll on, one page can be many screens tall. If you print that page as is, it shrinks to fit a single sheet and you can't read it. This tool splits each tall page across as many sheets as it needs, so handwriting prints at about the same size as on the tablet.

## What it does

- Makes one PDF for each notebook.
- Keeps every page at full width and continues tall pages onto more sheets.
- Breaks pages in the blank gaps between lines, so no line of writing is cut in half.
- Removes empty space at the bottom of each page and skips blank pages.
- Keeps pen strokes as vector lines, so they print sharp and the files stay small.
- Includes typed text (the reMarkable keyboard feature).
- Can remove the ruled template lines if you want a plain white page.

## Requirements

- Python 3.10 or later
- The Python packages in `requirements.txt` (PyMuPDF, NumPy and Pillow)

## Install

1. Install Python 3.10 or later from [python.org](https://www.python.org/downloads/), if you don't already have it. On Windows, select **Add python.exe to PATH** during the install.
2. Download this repo. On GitHub, click **Code**, then **Download ZIP**, and unzip it. If you use git, you can clone it instead.
3. Open a terminal (Terminal on Mac, PowerShell on Windows) in the repo folder.
4. Install the packages.

   Mac or Linux:

   ```
   python3 -m pip install -r requirements.txt
   ```

   Windows:

   ```
   py -m pip install -r requirements.txt
   ```

## Export your notebooks from reMarkable

Do these steps in the reMarkable desktop app. Repeat them for each notebook, and use the same parent folder each time.

1. Select the notebook.
2. Click **Export**.
3. Choose **SVG**.
4. Click **Export**.
5. Go to the parent folder for your exports (e.g., `Downloads/reMarkable Exports`).
6. Click **Place folder here**.

The app makes a folder named for the notebook, with one SVG file for each page:

```
reMarkable Exports/
├── Meeting Notes/
│   ├── Meeting Notes - page 1.svg
│   └── Meeting Notes - page 2.svg
└── To Do/
    ├── To Do - page 1.svg
    └── To Do - page 2.svg
```

You can also point the tool at a single notebook folder.

## Run it

Give the tool the folder of SVG exports and a folder for the PDFs.

Mac or Linux:

```
python3 remarkable-print-pdfs/scripts/build_pdfs.py ~/"Downloads/reMarkable Exports" ~/"Downloads/reMarkable Exports/PDFs"
```

Windows:

```
py remarkable-print-pdfs\scripts\build_pdfs.py "$HOME\Downloads\reMarkable Exports" "$HOME\Downloads\reMarkable Exports\PDFs"
```

The tool prints one line for each notebook, with the number of pages it read, the number of sheets it made, and any blank pages it skipped:

```
Meeting Notes: 12 pages -> 19 sheets
To Do: 8 pages -> 11 sheets (blank pages skipped: 4)
```

**Print at 100% (actual size).** Do not use "fit to page." The PDFs already have the correct margins.

## Options

| Option | What it does | Default |
|---|---|---|
| `--paper letter` or `--paper a4` | Sets the paper size. | `letter` |
| `--margin 0.5` | Sets the margin on all sides, in inches. | `0.5` |
| `--scale fit-width` | Fills the sheet width. Handwriting prints at about the same size as on the tablet. | yes |
| `--scale two-screens` | Fits about two reMarkable screens on each sheet. Uses fewer sheets, but writing prints at about 70% size. | |
| `--scale whole-page` | Shrinks each page to fit on one sheet. Tall pages become very small. | |
| `--breaks gaps` | Moves each page break up into a blank gap, so no line is cut. | yes |
| `--breaks fixed` | Breaks at the exact sheet height, even through writing. | |
| `--no-trim` | Keeps empty space at the bottom of pages, and keeps blank sheets. | trim on |
| `--no-template` | Removes the ruled template lines. Keeps handwriting and typed text. | template on |

Example: A4 paper, no ruled lines:

```
python3 remarkable-print-pdfs/scripts/build_pdfs.py "reMarkable Exports" "PDFs" --paper a4 --no-template
```

## Use it as a Claude skill

The `remarkable-print-pdfs` folder is also a skill for [Claude](https://claude.ai). With the skill added, you can ask Claude to "print my reMarkable notebooks." Claude asks you about scale, page breaks, blank space and where to save the PDFs. Then it runs the tool and checks the output.

To add it, download `remarkable-print-pdfs.skill` from the [latest release](https://github.com/jdg0928/p-remarkable-print-pdfs/releases/latest) and upload it in Claude's skill settings. Your organization's settings control whether you can add skills.

## Limits

- The tool reads the SVG export only. It does not read reMarkable PDF or PNG exports.
- The tool finds writing by how dark it is. The standard light gray templates work. A dark template, such as a heavy grid, can count as writing. If that happens, blank space is not trimmed. Use `--no-trim` for consistent results with those templates.
- Sometimes a pen stroke goes slightly past the right edge of the page. The reMarkable export already cuts it off, so the tool can't print it.

## License

[MIT](LICENSE). You can use, change and share this tool. Keep the copyright notice.
