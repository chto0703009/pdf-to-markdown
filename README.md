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

Not sure? Choose **Apple menu → About This Mac**. If it says "Chip Apple M…" you have Apple Silicon; if it says "Processor Intel…" you have Intel.

### Install

1. Open the DMG and drag **PDF to Markdown** to **Applications**.
2. The first time: right-click the app and choose **Open** (the app is not signed by Apple, so macOS asks once).

## Usage

1. Open **PDF to Markdown** from **Applications**.
2. Leave **Save images, screenshots, and diagrams** checked to export detected figures as PNGs. Clear it for text-only output.
3. Drop one or more PDFs into the app window or click **Choose PDF files …**. You can also drop PDFs onto the app icon in Finder.
4. Look next to the source PDF for the Markdown file. For example, `Manual.pdf` produces `Manual.md` and, when figures are exported, a `Manual-images/` folder.

Image links are relative to the Markdown file. Move or share the image folder alongside the Markdown file to keep the links working. If you upload only the Markdown file to an AI tool, attach the relevant PNGs or the PDF for questions about figures.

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
- **Screenshots and detected diagrams** are saved as PNGs and linked where they appear in the Markdown.
- **Structure is kept**: headings, bold/italic, lists and tables. In recognized tables of contents, long dot leaders become a short separator, as in `Main Program Window — 15`.
- **Scanned PDFs** are read with OCR automatically when the PDF has almost no text (requires [Tesseract](https://github.com/tesseract-ocr/tesseract), e.g. `brew install tesseract`).

### Markdown or PDF for the AI?

| | Markdown | PDF |
|---|---|---|
| Text input | Plain text with Markdown structure | PDF support depends on the tool |
| Images and layout | Detected figures linked | Original page layout |
| Searchable and editable | Yes | Text may be searchable |

Use Markdown for text and linked figures. Use the PDF when the original page layout matters.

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
```

The version number, app name and author are read from `pdf2md.py`. The Intel build uses PyMuPDF 1.28.2 because newer versions have no prebuilt x86_64 wheels.

## Built with

- [PyMuPDF4LLM](https://github.com/pymupdf/pymupdf4llm) – PDF → Markdown
- [TkinterDnD2](https://github.com/Eliav2/tkinterdnd2) – drag and drop
- [PyInstaller](https://pyinstaller.org) – packaging as a macOS app

## Keywords

#pdf #markdown #pdf-to-markdown #pdf2md #pdf-converter #macos #mac-app #apple-silicon #intel #dmg #ai #llm #rag #claude #chatgpt #ocr #pymupdf #pymupdf4llm #python #converter

## License

© 2026 Christer Törnkvist.

PyMuPDF is licensed under **AGPL-3.0**, so this project is AGPL-3.0 as well. See [LICENSE](LICENSE).
