#!/usr/bin/env python3
"""PDF to Markdown – make PDF files easy for AI to read.

Usage:
  No arguments    -> opens a window where you pick PDF files.
  With arguments  -> python pdf2md.py file1.pdf file2.pdf ...  (converts directly)

The Markdown file and its linked PNGs are saved next to the PDF.

© 2026 Christer Törnkvist – licensed under AGPL-3.0
"""
import re
import sys
import threading
from base64 import b64decode
from collections import deque
from datetime import date
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote

import pymupdf
import pymupdf4llm

APP_NAME = "PDF to Markdown"
__version__ = "1.3.1"
AUTHOR = "Christer Törnkvist"
COPYRIGHT = f"© 2026 {AUTHOR}"
REPO_URL = "https://github.com/chto0703009/pdf-to-markdown"


def resource(name: str) -> Path:
    """Path to a file bundled with the app (also works in the PyInstaller build)."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
    return base / name


# Both PyMuPDF4LLM backends use this syntax for generated PNGs.
EMBEDDED_PNG = re.compile(r"(?m)^!\[\]\(data:image/png;base64,([A-Za-z0-9+/=]+)\s*\)$")


TOC_HEADING = re.compile(
    r"(?:table of contents|contents|innehåll(?:sförteckning)?)(?:\s*\(continued\))?:?",
    re.IGNORECASE,
)
MARKDOWN_HEADING = re.compile(r"^ {0,3}#{1,6}[ \t]+")
DOT_LEADER = re.compile(r"[ \t]*(?:[.·][ \t]*){5,}(?=[0-9]+(?:[ \t|]|$))")


def clean_contents(text: str) -> str:
    """Remove dot leaders before page numbers under a contents heading."""
    in_contents = False
    lines = text.split("\n")
    for i, line in enumerate(lines):
        heading = MARKDOWN_HEADING.sub("", line)
        heading = re.sub(r"</?u>|[*_]", "", heading).strip(" #\t")
        if TOC_HEADING.fullmatch(heading):
            in_contents = True
        elif MARKDOWN_HEADING.match(line):
            in_contents = False
        elif in_contents:
            lines[i] = DOT_LEADER.sub(" — ", line)
    return "\n".join(lines)


def link_images(text, page_number, staging, image_folder):
    image_number = 0

    def save_image(match):
        nonlocal image_number
        image_number += 1
        png = b64decode(match.group(1), validate=True)
        digest = sha256(png).hexdigest()[:16]
        filename = f"page-{page_number:03d}-{image_number:02d}-{digest}.png"
        (staging / filename).write_bytes(png)
        path = quote(f"{image_folder.name}/{filename}")
        return f"![Figure {image_number} on page {page_number}]({path})"

    return EMBEDDED_PNG.sub(save_image, text)


def convert(pdf_path: Path, *, save_images: bool = True) -> tuple[Path, str]:
    """Convert one PDF and return (path to the .md file, optional warning)."""
    pdf_path = Path(pdf_path)
    out = pdf_path.with_suffix(".md")
    image_folder = out.with_name(f"{out.stem}-images")

    # Use temporary inline images to keep the library's placement and avoid
    # passing filenames with Markdown delimiters to either layout backend.
    options = dict(page_chunks=True, show_progress=False, embed_images=save_images,
                   image_format="png", force_text=True)
    with pymupdf.open(pdf_path) as doc:
        meta = doc.metadata or {}
        title = (meta.get("title") or "").strip() or pdf_path.stem
        page_count = doc.page_count

        chunks = pymupdf4llm.to_markdown(doc, use_ocr=False, **options)
        total_chars = sum(len(EMBEDDED_PNG.sub("", c["text"]).strip()) for c in chunks)
        ocr_used = bool(page_count and total_chars / page_count < 100)
        if ocr_used:
            del chunks
            chunks = pymupdf4llm.to_markdown(doc, **options)
            total_chars = sum(len(EMBEDDED_PNG.sub("", c["text"]).strip()) for c in chunks)

    header = [
        "---",
        f'title: "{title.replace(chr(34), chr(39))}"',
        f'source: "{pdf_path.name}"',
        f"pages: {page_count}",
    ]
    if meta.get("author"):
        header.append(f'author: "{meta["author"].replace(chr(34), chr(39))}"')
    header += [f"converted: {date.today().isoformat()}", "---", ""]

    with TemporaryDirectory(prefix=".pdf2md-", dir=out.parent) as temp:
        staging = Path(temp)
        parts = []
        for i, chunk in enumerate(chunks, start=1):
            text = clean_contents(chunk["text"].strip())
            if save_images:
                text = link_images(text, i, staging, image_folder)
            parts.append(f"<!-- Page {i} -->\n\n{text}")

        markdown = staging / "output.md"
        markdown.write_text("\n".join(header) + "\n\n".join(parts) + "\n", encoding="utf-8")
        images = list(staging.glob("*.png"))
        if images:
            image_folder.mkdir(exist_ok=True)
            for image in images:
                image.replace(image_folder / image.name)
        # Publish Markdown only after all of its image targets exist.
        markdown.replace(out)

    warning = ""
    if ocr_used:
        warning = "Scanned PDF – the text was read with OCR and may contain errors."
    if page_count and total_chars / page_count < 100:
        warning = "Very little text found – the PDF probably contains only images."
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

    from tkinterdnd2 import COPY, DND_FILES, REFUSE_DROP, TkinterDnD

    root = TkinterDnD.Tk()
    root.title(APP_NAME)
    root.geometry("620x420")

    tk.Label(root, text="Convert PDF files to Markdown (.md) for AI",
             font=("Helvetica", 15, "bold")).pack(pady=(14, 4))
    tk.Label(root, text="Markdown is saved next to the PDF.").pack()

    drop_zone = tk.Label(root, text="Drop PDF files here", relief="groove", pady=12)
    drop_zone.pack(fill="x", padx=12, pady=(10, 0))

    pending = deque()
    worker_running = False

    log = scrolledtext.ScrolledText(root, height=12, wrap="word", font=("Menlo", 11))
    log.pack(fill="both", expand=True, padx=12, pady=10)

    def write(msg):
        root.after(0, lambda: (log.insert("end", msg + "\n"), log.see("end")))

    def work(files, include_images):
        for f in files:
            write(f"Converting {Path(f).name} …")
            try:
                out, warn = convert(Path(f), save_images=include_images)
                write(f"  ✓ Done: {out}")
                if warn:
                    write(f"  ⚠ {warn}")
            except Exception as e:  # noqa: BLE001
                write(f"  ✗ Error: {e}")
        write("Finished.\n")
        root.after(0, start_next_batch)

    def start_next_batch():
        nonlocal worker_running
        worker_running = bool(pending)
        btn.config(state="disabled" if worker_running else "normal")
        if worker_running:
            batch = pending.popleft()
            threading.Thread(target=work, args=batch, daemon=True).start()

    def submit(files):
        pdfs = []
        for filename in files:
            path = Path(filename)
            if path.suffix.lower() == ".pdf" and path.is_file():
                pdfs.append(path)
            else:
                write(f"  ✗ Skipped: {path.name} is not a PDF file.")
        if pdfs:
            pending.append((pdfs, save_images.get()))
            if not worker_running:
                start_next_batch()
        return bool(pdfs)

    def drop(event):
        files = root.tk.splitlist(event.data)
        return COPY if submit(files) else REFUSE_DROP

    def choose():
        files = filedialog.askopenfilenames(
            title="Choose PDF files", filetypes=[("PDF", "*.pdf")],
            initialdir=str(Path.home() / "Desktop"))
        submit(files)

    save_images = tk.BooleanVar(root, value=True)
    tk.Checkbutton(root, text="Save images, screenshots, and diagrams",
                   variable=save_images).pack(pady=(0, 4))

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
    if sys.platform == "darwin":
        def open_documents(*files):
            submit(files)

        root.createcommand("::tk::mac::OpenDocument", open_documents)

    # TkDND creates its native drop view using the window's current geometry.
    # Lay out the window first, and accept files anywhere in the main window.
    root.update_idletasks()
    root.drop_target_register(DND_FILES)
    root.dnd_bind("<<Drop>>", drop)
    root.mainloop()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_cli(sys.argv[1:])
    else:
        run_gui()
