# Know Your Mind Workbook

This folder contains several iterations of a Python/ReportLab builder for the workbook, plus the merged final version:

- `build_ebook_v1.py`
- `build_ebook_v2.py`
- `build_ebook_v3.py`
- `build_ebook_final.py`

## Recommended build

Use `build_ebook_final.py`. It is the consolidated version with:

- the richest combined content from the available versions
- safer page-breaking for question blocks and score tables
- a local PDF output path
- a more complete workbook structure

## Requirements

- Python 3.10+
- `reportlab`
- `pillow`

Install dependencies:

```bash
python -m pip install reportlab pillow
```

## Build the PDF

From this folder, run:

```bash
python build_ebook_final.py
```

The PDF will be written next to the script as:

```text
know_your_mind_final.pdf
```

## Optional logo

If you want the inner-page branding logo to appear, place `logo_transparent.png` in one of these locations:

- `./logo_transparent.png`
- `./assets/logo_transparent.png`

If no logo is found, the PDF still builds; the logo is simply skipped.

## Notes on the versions

- `build_ebook_v1.py` compiles, but uses an older structure and a simpler scoring model.
- `build_ebook_v2.py` is not a reliable build target because it contains a syntax error.
- `build_ebook_v3.py` compiles and contains major content expansion.
- `build_ebook_final.py` is the recommended merged output.

## Troubleshooting

If you get `ModuleNotFoundError: No module named 'reportlab'`, install dependencies again:

```bash
python -m pip install --upgrade reportlab pillow
```

If you want to verify syntax without generating the PDF:

```bash
python -m py_compile build_ebook_final.py
```
