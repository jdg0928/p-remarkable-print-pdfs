---
name: remarkable-print-pdfs
description: Turn reMarkable SVG page exports (including long infinite-scroll pages) into print-ready PDFs, one per notebook, split across letter or A4 sheets at a readable scale. Use when someone wants to print reMarkable notebooks or exported SVG pages.
---

# reMarkable notebooks to printable PDFs

reMarkable notebooks with infinite scroll export pages that are many screens tall, so they do not print cleanly. This skill makes one PDF per notebook. Each tall page continues across as many paper sheets as it needs, and the handwriting prints at about the same size as on the tablet.

## What the input looks like

- A folder of notebook subfolders, each with files named `<Notebook> - page N.svg`. A single notebook folder of SVGs also works.
- Each SVG is 1404 px wide (one reMarkable screen width). It holds:
  - an embedded PNG with the page template (light gray lines) and any **typed text**
  - vector `<path>` elements for the pen strokes
- A page can have only typed text and no paths. Do not treat that page as blank. The script finds ink on the fully rendered page (template included), so it catches typed text too.

## Steps

1. **List the input folder.** Count the notebook subfolders and SVG pages. Tell the user what you found.

2. **Ask the user these questions in one AskUserQuestion call.** Put the recommended choice first.
   - **Scale:** fit width (recommended; handwriting at tablet size), two screens per sheet (about 70% size), or the whole page on one sheet.
   - **Breaks:** move each break up into a blank gap so no line is cut (recommended), or break at the exact sheet height.
   - **Blank space:** trim empty space at the bottom of each page and skip blank sheets (recommended), or keep everything.
   - **Output location:** a new `PDFs` subfolder (recommended), or one PDF inside each notebook folder.
   - Ask about **paper size** (letter or A4) only if you can't tell. Ask whether to **keep the ruled template lines** only if the user brings it up. The default keeps them.

3. **Check the tools.** The script needs Python 3.10 or later and the Python packages `pymupdf`, `numpy` and `pillow`. Install any that are missing (e.g., `pip install pymupdf numpy pillow`; add `--break-system-packages` if pip refuses). If an install fails on the user's computer, copy the SVGs to a workspace that has the tools, run the script there, and copy the PDFs back.

4. **Run the script** from this skill's folder:

   ```
   python3 scripts/build_pdfs.py "<input folder>" "<output folder>" [options]
   ```

   | Option | Values | Default |
   |---|---|---|
   | `--paper` | `letter`, `a4` | `letter` |
   | `--margin` | inches | `0.5` |
   | `--scale` | `fit-width`, `two-screens`, `whole-page` | `fit-width` |
   | `--breaks` | `gaps`, `fixed` | `gaps` |
   | `--no-trim` | flag: keep blank space and blank sheets | trim on |
   | `--no-template` | flag: remove the ruled lines, keep handwriting and typed text | template on |

   The script prints one line per notebook: pages in, sheets out, and the numbers of any skipped blank pages.

5. **Check the output before you report.**
   - For every skipped blank page, render the source SVG and look at it. Confirm it really is blank.
   - Render 4 to 6 sheets side by side at low DPI, including a page that was split, and look at them. Make sure no line of writing is cut at a break and nothing is clipped at the edges.

6. **Report to the user.** Give a short table of notebook, pages and sheets. Name any skipped pages. Tell them to print at 100% (actual size), not "fit to page."

## Notes

- The output keeps vector strokes, so the PDFs stay small and print sharp.
- With fit width on letter paper with 0.5-inch margins, one sheet holds 1872 source px, which is one reMarkable screen.
- With `--breaks gaps`, the script looks up to 700 px above the target break for a blank band 16 px tall. If it finds none, it breaks at the exact height.
- Rarely, a stroke runs slightly past the right edge of the exported page. The export already clips it, so no setting can bring it back.
