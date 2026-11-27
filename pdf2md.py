#!/usr/bin/env python3
"""PDF to Markdown – make PDF files easy for AI to read.

Usage:
  No arguments    -> opens a window where you pick PDF files.
  With arguments  -> python pdf2md.py file1.pdf file2.pdf ...  (converts directly)

The Markdown file is saved next to the PDF with the same name but .md.

© 2026 Christer Törnkvist – licensed under AGPL-3.0
"""
import sys
import threading
from datetime import date
from pathlib import Path

import pymupdf
import pymupdf4llm

APP_NAME = "PDF to Markdown"
__version__ = "1.1.0"
AUTHOR = "Christer Törnkvist"
COPYRIGHT = f"© 2026 {AUTHOR}"
REPO_URL = "https://github.com/chto0703009/pdf-to-markdown"


def resource(name: str) -> Path:
    """Path to a file bundled with the app (also works in the PyInstaller build)."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
    return base / name


def convert(pdf_path: Path) -> tuple[Path, str]:
    """Convert one PDF and return (path to the .md file, optional warning)."""
    pdf_path = Path(pdf_path)
    doc = pymupdf.open(pdf_path)
    meta = doc.metadata or {}
    title = (meta.get("title") or "").strip() or pdf_path.stem

    # First pass without OCR (clean text, no garbage from screenshots/images).
    chunks = pymupdf4llm.to_markdown(doc, page_chunks=True, show_progress=False,
                                     use_ocr=False)
    texts = [c.get("text", "").strip() for c in chunks]
    total_chars = sum(len(t) for t in texts)
    ocr_used = False
    # Almost no text? Then it is probably a scanned PDF -> run OCR.
    if doc.page_count and total_chars / doc.page_count < 100:
        chunks = pymupdf4llm.to_markdown(doc, page_chunks=True, show_progress=False)
        texts = [c.get("text", "").strip() for c in chunks]
        total_chars = sum(len(t) for t in texts)
        ocr_used = True

    parts = [f"<!-- Page {i} -->\n\n{t}" for i, t in enumerate(texts, start=1)]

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
        warning = "Scanned PDF – the text was read with OCR and may contain errors."
    if doc.page_count and total_chars / doc.page_count < 100:
        warning = "Very little text found – the PDF probably contains only images."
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
    root.title(APP_NAME)
    root.geometry("620x380")

    tk.Label(root, text="Convert PDF files to Markdown (.md) for AI",
             font=("Helvetica", 15, "bold")).pack(pady=(14, 4))
    tk.Label(root, text="The Markdown file is saved in the same folder as the PDF.").pack()

    log = scrolledtext.ScrolledText(root, height=12, wrap="word", font=("Menlo", 11))
    log.pack(fill="both", expand=True, padx=12, pady=10)

    def write(msg):
        root.after(0, lambda: (log.insert("end", msg + "\n"), log.see("end")))

    def work(files):
        for f in files:
            write(f"Converting {Path(f).name} …")
            try:
                out, warn = convert(Path(f))
                write(f"  ✓ Done: {out}")
                if warn:
                    write(f"  ⚠ {warn}")
            except Exception as e:  # noqa: BLE001
                write(f"  ✗ Error: {e}")
        write("Finished.\n")
        root.after(0, lambda: btn.config(state="normal"))

    def choose():
        files = filedialog.askopenfilenames(
            title="Choose PDF files", filetypes=[("PDF", "*.pdf")],
            initialdir=str(Path.home() / "Desktop"))
        if files:
            btn.config(state="disabled")
            threading.Thread(target=work, args=(files,), daemon=True).start()

    btn = tk.Button(root, text="Choose PDF files …", command=choose, width=20, height=2)
    btn.pack(pady=(0, 6))
    tk.Label(root, text=f"Version {__version__}  ·  {COPYRIGHT}",
             fg="gray50", font=("Helvetica", 10)).pack(pady=(0, 10))

    def show_about():
        import webbrowser
        win = tk.Toplevel(root)
        win.title(f"About {APP_NAME}")
        win.resizable(False, False)
        try:
            img = tk.PhotoImage(file=str(resource("icon/icon.png"))).subsample(8)
            lbl = tk.Label(win, image=img)
            lbl.image = img
            lbl.pack(pady=(18, 6))
        except tk.TclError:
            pass
        tk.Label(win, text=APP_NAME, font=("Helvetica", 16, "bold")).pack()
        tk.Label(win, text=f"Version {__version__}").pack(pady=(2, 10))
        tk.Label(win, text=f"Created by {AUTHOR}", font=("Helvetica", 13)).pack()
        tk.Label(win, text=COPYRIGHT, fg="gray50").pack(pady=(2, 8))
        link = tk.Label(win, text=REPO_URL, fg="#2b5ce6", cursor="pointinghand")
        link.pack()
        link.bind("<Button-1>", lambda _e: webbrowser.open(REPO_URL))
        tk.Label(win, text="License: AGPL-3.0  ·  Built with PyMuPDF4LLM",
                 fg="gray50", font=("Helvetica", 10)).pack(pady=(8, 18), padx=30)

    # macOS: "About PDF to Markdown" in the app menu
    root.createcommand("tkAboutDialog", show_about)
    root.mainloop()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_cli(sys.argv[1:])
    else:
        run_gui()
