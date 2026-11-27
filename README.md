<p align="center"><img src="icon/icon.png" width="160" alt="Icon: a PDF turning into Markdown"></p>

# PDF to Markdown

Convert PDF files to clean Markdown (`.md`) that is easy to read for AI tools such as Claude, ChatGPT and others – and for you.

A native macOS app for Apple Silicon and Intel.

Created by **Christer Törnkvist**.

## Download

Get the latest version from [Releases](../../releases/latest):

| Mac | File |
|---|---|
| Apple Silicon (M1/M2/M3/M4…) | `PDF-to-Markdown-x.y.z-apple-silicon.dmg` |
| Intel | `PDF-to-Markdown-x.y.z-intel.dmg` |

Not sure? Choose  → *About This Mac*. If it says "Chip Apple M…" you have Apple Silicon; if it says "Processor Intel…" you have Intel.

### Install

1. Open the DMG and drag **PDF to Markdown** to **Applications**.
2. The first time: right-click the app and choose **Open** (the app is not signed by Apple, so macOS asks once).

## Usage

1. Launch **PDF to Markdown**.
2. Click **Choose PDF files …** and select one or more PDFs.
3. The Markdown file is saved in the **same folder** as the PDF, with the same name but `.md`.

## What you get

```markdown
---
title: "Document title"
source: "document.pdf"
pages: 37
author: "Author"
converted: 2026-11-27
---
<!-- Page 1 -->

# Heading
Text, **bold**, lists and | tables | are kept …

<!-- Page 2 -->
…
```

- **Metadata at the top** (title, source file, page count, author, date).
- **Page markers** (`<!-- Page N -->`) so the AI can refer to the right page.
- **Structure is kept**: headings, bold/italic, lists and tables.
- **Scanned PDFs** are read with OCR automatically when the PDF has almost no text (requires [Tesseract](https://github.com/tesseract-ocr/tesseract), e.g. `brew install tesseract`).

### Markdown or PDF for the AI?

| | Markdown | PDF |
|---|---|---|
| Cost (tokens) | Low – roughly 5–10× less | High – every page is also sent as an image |
| Works in every AI tool | Yes | Varies |
| Images and layout | Lost | Visible |
| Searchable and editable | Yes | No |

Use Markdown for text and reasoning; use the PDF when the images matter.

## Command line

```bash
"/Applications/PDF to Markdown.app/Contents/MacOS/PDF to Markdown" file1.pdf file2.pdf
```

Or from source:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python pdf2md.py file.pdf
```

## Building

Requires Python 3.13 from [python.org](https://www.python.org/downloads/macos/) (universal2) and Rosetta 2 for the Intel build.

```bash
./build.sh                 # builds both DMGs into dist/
python icon/make_icon.py   # redraws the app icon (requires Pillow)
VERSION=1.2.0 ./build.sh   # with a different version number
```

The version number, app name and author are read from `pdf2md.py`. The Intel build uses PyMuPDF 1.28.2 because newer versions have no prebuilt x86_64 wheels.

## Built with

- [PyMuPDF4LLM](https://github.com/pymupdf/pymupdf4llm) – PDF → Markdown
- [PyInstaller](https://pyinstaller.org) – packaging as a macOS app

## Keywords

#pdf #markdown #pdf-to-markdown #pdf2md #pdf-converter #macos #mac-app #apple-silicon #intel #dmg #ai #llm #rag #claude #chatgpt #ocr #pymupdf #pymupdf4llm #python #converter

## License

© 2026 Christer Törnkvist.

PyMuPDF is licensed under **AGPL-3.0**, so this project is AGPL-3.0 as well. See [LICENSE](LICENSE).
