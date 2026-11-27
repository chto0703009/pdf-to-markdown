<p align="center"><img src="icon/icon.png" width="160" alt="Ikon: PDF blir Markdown"></p>

# PDF till Markdown

Gör om PDF-filer till Markdown (`.md`) så att de blir lätta att läsa för AI-verktyg som Claude, ChatGPT och liknande – och för dig själv.

*Convert PDF files to clean, AI-friendly Markdown. Native macOS app for Apple Silicon and Intel.*

Skapad av **Christer Törnkvist**.

## Ladda ner

Hämta senaste versionen under [Releases](../../releases/latest):

| Mac | Fil |
|---|---|
| Apple Silicon (M1/M2/M3/M4…) | `PDF-till-Markdown-x.y.z-apple-silicon.dmg` |
| Intel | `PDF-till-Markdown-x.y.z-intel.dmg` |

Osäker? Välj  → *Om den här datorn*. Står det "Chip Apple M…" är det Apple Silicon, står det "Processor Intel…" är det Intel.

### Installera

1. Öppna DMG-filen och dra **PDF till Markdown** till **Program**.
2. Första gången: högerklicka på appen och välj **Öppna** (appen är inte signerad av Apple, så macOS frågar en gång).

## Använda

1. Starta **PDF till Markdown**.
2. Klicka **Välj PDF-filer …** och markera en eller flera PDF:er.
3. Markdown-filen sparas i **samma mapp** som PDF:en, med samma namn men `.md`.

## Vad du får

```markdown
---
title: "Dokumentets titel"
source: "dokument.pdf"
pages: 37
author: "Författare"
converted: 2026-11-27
---
<!-- Sida 1 -->

# Rubrik
Text, **fetstil**, listor och | tabeller | behålls …

<!-- Sida 2 -->
…
```

- **Metadata överst** (titel, källfil, sidantal, författare, datum).
- **Sidmarkeringar** (`<!-- Sida N -->`) så att AI:n kan hänvisa till rätt sida.
- **Struktur behålls**: rubriker, fetstil/kursiv, listor och tabeller.
- **Inskannade PDF:er** läses med OCR automatiskt när PDF:en nästan saknar text (kräver [Tesseract](https://github.com/tesseract-ocr/tesseract), t.ex. `brew install tesseract`).

### Markdown eller PDF till AI:n?

| | Markdown | PDF |
|---|---|---|
| Kostnad (tokens) | Låg – ca 5–10× mindre | Hög – varje sida skickas även som bild |
| Fungerar i alla AI-verktyg | Ja | Varierar |
| Bilder och layout | Försvinner | Syns |
| Sökbar och redigerbar | Ja | Nej |

Använd Markdown för text och resonemang; ta PDF:en när bilderna är viktiga.

## Kommandorad

```bash
"/Applications/PDF till Markdown.app/Contents/MacOS/PDF till Markdown" fil1.pdf fil2.pdf
```

Eller från källkoden:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python pdf2md.py fil.pdf
```

## Bygga själv

Kräver Python 3.13 från [python.org](https://www.python.org/downloads/macos/) (universal2) och Rosetta 2 för Intel-bygget.

```bash
./build.sh                 # bygger båda DMG-filerna i dist/
python icon/make_icon.py   # ritar om appikonen (kräver Pillow)
VERSION=1.1.0 ./build.sh   # med annat versionsnummer
```

Intel-versionen använder PyMuPDF 1.28.2 eftersom nyare versioner saknar färdiga x86_64-paket.

## Byggd med

- [PyMuPDF4LLM](https://github.com/pymupdf/pymupdf4llm) – PDF → Markdown
- [PyInstaller](https://pyinstaller.org) – paketering till macOS-app

## Sökord

#pdf #markdown #pdf-to-markdown #pdf2md #pdf-converter #macos #mac-app #apple-silicon #intel #dmg #ai #llm #rag #claude #chatgpt #ocr #pymupdf #pymupdf4llm #python #svenska

## Licens

© 2026 Christer Törnkvist.

PyMuPDF är licensierat under **AGPL-3.0**, och därför är även detta projekt AGPL-3.0. Se [LICENSE](LICENSE).
