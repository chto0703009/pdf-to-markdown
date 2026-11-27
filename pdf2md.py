#!/usr/bin/env python3
"""PDF till Markdown – gör PDF-filer lätta att läsa för AI.

Användning:
  Utan argument  -> öppnar ett fönster där du väljer PDF-filer.
  Med argument   -> python pdf2md.py fil1.pdf fil2.pdf ...  (konverterar direkt)

Markdown-filen sparas bredvid PDF:en med samma namn men .md.

© 2026 Christer Törnkvist – licens AGPL-3.0
"""
import sys
import threading
from datetime import date
from pathlib import Path

import pymupdf
import pymupdf4llm

__version__ = "1.0.1"
AUTHOR = "Christer Törnkvist"
COPYRIGHT = f"© 2026 {AUTHOR}"
REPO_URL = "https://github.com/chto0703009/pdf-to-markdown"


def resource(name: str) -> Path:
    """Sökväg till en fil som följer med appen (fungerar även i PyInstaller-bygget)."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
    return base / name


def convert(pdf_path: Path) -> tuple[Path, str]:
    """Konverterar en PDF och returnerar (sökväg till .md, ev. varning)."""
    pdf_path = Path(pdf_path)
    doc = pymupdf.open(pdf_path)
    meta = doc.metadata or {}
    title = (meta.get("title") or "").strip() or pdf_path.stem

    # Först utan OCR (ren text, ingen skräptext från skärmdumpar/bilder).
    chunks = pymupdf4llm.to_markdown(doc, page_chunks=True, show_progress=False,
                                     use_ocr=False)
    texts = [c.get("text", "").strip() for c in chunks]
    total_chars = sum(len(t) for t in texts)
    ocr_used = False
    # Nästan ingen text? Då är det troligen en inskannad PDF -> kör OCR.
    if doc.page_count and total_chars / doc.page_count < 100:
        chunks = pymupdf4llm.to_markdown(doc, page_chunks=True, show_progress=False)
        texts = [c.get("text", "").strip() for c in chunks]
        total_chars = sum(len(t) for t in texts)
        ocr_used = True

    parts = [f"<!-- Sida {i} -->\n\n{t}" for i, t in enumerate(texts, start=1)]

    header = [
        "---",
        f'title: "{title.replace(chr(34), chr(39))}"',
        f'source: "{pdf_path.name}"',
        f"pages: {doc.page_count}",
    ]
    if meta.get("author"):
        header.append(f'author: "{meta["author"].replace(chr(34), chr(39))}"')
    header += [f"converted: {date.today().isoformat()}", "---", ""]

    md = "\n".join(header) + "\n\n".join(parts) + "\n"
    out = pdf_path.with_suffix(".md")
    out.write_text(md, encoding="utf-8")

    warning = ""
    if ocr_used:
        warning = "Inskannad PDF – texten är OCR-läst och kan innehålla fel."
    if doc.page_count and total_chars / doc.page_count < 100:
        warning = "Väldigt lite text hittades – PDF:en är troligen bara bilder."
    doc.close()
    return out, warning


def run_cli(paths):
    for p in paths:
        try:
            out, warn = convert(Path(p))
            print(f"✓ {p} -> {out}")
            if warn:
                print(f"  ⚠ {warn}")
        except Exception as e:  # noqa: BLE001
            print(f"✗ {p}: {e}", file=sys.stderr)


def run_gui():
    import tkinter as tk
    from tkinter import filedialog, scrolledtext

    root = tk.Tk()
    root.title("PDF till Markdown")
    root.geometry("620x380")

    tk.Label(root, text="Gör om PDF-filer till Markdown (.md) för AI",
             font=("Helvetica", 15, "bold")).pack(pady=(14, 4))
    tk.Label(root, text="Markdown-filen sparas i samma mapp som PDF:en.").pack()

    log = scrolledtext.ScrolledText(root, height=12, wrap="word", font=("Menlo", 11))
    log.pack(fill="both", expand=True, padx=12, pady=10)

    def write(msg):
        root.after(0, lambda: (log.insert("end", msg + "\n"), log.see("end")))

    def work(files):
        for f in files:
            write(f"Konverterar {Path(f).name} …")
            try:
                out, warn = convert(Path(f))
                write(f"  ✓ Klar: {out}")
                if warn:
                    write(f"  ⚠ {warn}")
            except Exception as e:  # noqa: BLE001
                write(f"  ✗ Fel: {e}")
        write("Färdig.\n")
        root.after(0, lambda: btn.config(state="normal"))

    def choose():
        files = filedialog.askopenfilenames(
            title="Välj PDF-filer", filetypes=[("PDF", "*.pdf")],
            initialdir=str(Path.home() / "Desktop"))
        if files:
            btn.config(state="disabled")
            threading.Thread(target=work, args=(files,), daemon=True).start()

    btn = tk.Button(root, text="Välj PDF-filer …", command=choose, width=20, height=2)
    btn.pack(pady=(0, 6))
    tk.Label(root, text=f"Version {__version__}  ·  {COPYRIGHT}",
             fg="gray50", font=("Helvetica", 10)).pack(pady=(0, 10))

    def show_about():
        import webbrowser
        win = tk.Toplevel(root)
        win.title("Om PDF till Markdown")
        win.resizable(False, False)
        try:
            img = tk.PhotoImage(file=str(resource("icon/icon.png"))).subsample(8)
            lbl = tk.Label(win, image=img)
            lbl.image = img
            lbl.pack(pady=(18, 6))
        except tk.TclError:
            pass
        tk.Label(win, text="PDF till Markdown", font=("Helvetica", 16, "bold")).pack()
        tk.Label(win, text=f"Version {__version__}").pack(pady=(2, 10))
        tk.Label(win, text=f"Skapad av {AUTHOR}", font=("Helvetica", 13)).pack()
        tk.Label(win, text=COPYRIGHT, fg="gray50").pack(pady=(2, 8))
        link = tk.Label(win, text=REPO_URL, fg="#2b5ce6", cursor="pointinghand")
        link.pack()
        link.bind("<Button-1>", lambda _e: webbrowser.open(REPO_URL))
        tk.Label(win, text="Licens: AGPL-3.0  ·  Byggd med PyMuPDF4LLM",
                 fg="gray50", font=("Helvetica", 10)).pack(pady=(8, 18), padx=30)

    # macOS: "Om PDF till Markdown" i appmenyn
    root.createcommand("tkAboutDialog", show_about)
    root.mainloop()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_cli(sys.argv[1:])
    else:
        run_gui()
