"""Draws the app icon: a red PDF page turning into a white Markdown page (M↓).

Run:  python icon/make_icon.py   ->  icon/icon.png (1024x1024) and icon/AppIcon.icns
"""
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).parent
S = 2048  # draw at double size and scale down for smooth edges
k = S / 1024


def px(v):
    return int(v * k)


def font(size, bold=True):
    path = "/System/Library/Fonts/HelveticaNeue.ttc"
    return ImageFont.truetype(path, px(size), index=1 if bold else 0)


def page(w, h, fold, fill, outline=None):
    """A document page with a folded corner, drawn on its own image."""
    im = Image.new("RGBA", (px(w) + 1, px(h) + 1), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    W, H, F, r = px(w), px(h), px(fold), px(28)
    # Body: rounded rectangle minus the folded corner
    d.rounded_rectangle([0, 0, W, H], radius=r, fill=fill)
    d.polygon([(W - F, 0), (W, 0), (W, F)], fill=(0, 0, 0, 0))
    # Folded corner
    d.polygon([(W - F, 0), (W - F, F - r // 2), (W - F + r // 2, F), (W, F)],
              fill=outline or (0, 0, 0, 60))
    return im


def shadow(im, offset=(0, 22), blur=34, alpha=90):
    a = im.split()[3].point(lambda v: v * alpha // 255)
    sh = Image.new("RGBA", im.size, (20, 30, 60, 0))
    sh.putalpha(a)
    pad = px(blur * 3)
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    big.paste(sh, (pad + px(offset[0]), pad + px(offset[1])), sh)
    return big.filter(ImageFilter.GaussianBlur(px(blur))), pad


def place(canvas, im, x, y, angle=0):
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    sh, pad = shadow(im)
    canvas.alpha_composite(sh, (px(x) - pad, px(y) - pad))
    canvas.alpha_composite(im, (px(x), px(y)))


def main():
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    # Background: macOS-style rounded square with a soft blue gradient
    bg = Image.new("RGBA", (S, S))
    top, bot = (92, 140, 255), (40, 70, 200)
    gd = ImageDraw.Draw(bg)
    for y in range(S):
        t = y / S
        gd.line([(0, y), (S, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bot)))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([px(100), px(100), px(924), px(924)],
                                           radius=px(185), fill=255)
    base_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    base_sh.putalpha(mask.point(lambda v: v * 70 // 255))
    base_sh = base_sh.filter(ImageFilter.GaussianBlur(px(18)))
    canvas.alpha_composite(base_sh, (0, px(12)))
    canvas.paste(bg, (0, 0), mask)

    # --- PDF page (back, left, slightly tilted) ---
    pdf = page(360, 460, 110, (229, 50, 45, 255), (255, 150, 140, 255))
    d = ImageDraw.Draw(pdf)
    d.text((px(160), px(215)), "PDF", font=font(112), fill="white", anchor="mm")
    for i in range(3):  # text lines
        y = px(300 + i * 42)
        d.rounded_rectangle([px(44), y, px(250 - i * 40), y + px(20)], radius=px(10),
                            fill=(246, 150, 146, 255))
    place(canvas, pdf, 140, 160, angle=8)

    # --- Markdown page (front, right) ---
    md = page(380, 480, 110, (255, 255, 255, 255), (205, 214, 232, 255))
    d = ImageDraw.Draw(md)
    for i in range(3):
        y = px(120 + i * 44)
        d.rounded_rectangle([px(44), y, px(300 - i * 60), y + px(18)], radius=px(9),
                            fill=(200, 208, 224, 255))
    # Markdown mark: dark box with "M" and down arrow
    bx0, by0, bx1, by1 = px(40), px(275), px(340), px(440)
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=px(30), fill=(36, 41, 47, 255))
    d.text((px(135), px(358)), "M", font=font(120), fill="white", anchor="mm")
    ax, aw = px(262), px(26)  # arrow
    d.rectangle([ax - aw // 2, px(312), ax + aw // 2, px(370)], fill="white")
    d.polygon([(ax - px(48), px(360)), (ax + px(48), px(360)), (ax, px(410))], fill="white")
    place(canvas, md, 465, 380, angle=-4)

    # --- Arrow from PDF to Markdown ---
    arrow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ad = ImageDraw.Draw(arrow)
    cx, cy, R = px(520), px(330), px(78)
    ad.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(255, 196, 40, 255),
               outline="white", width=px(10))
    ad.rectangle([cx - px(40), cy - px(13), cx + px(14), cy + px(13)], fill=(36, 41, 47, 255))
    ad.polygon([(cx + px(8), cy - px(38)), (cx + px(48), cy), (cx + px(8), cy + px(38))],
               fill=(36, 41, 47, 255))
    sh, pad = shadow(arrow.crop((cx - R - 20, cy - R - 20, cx + R + 20, cy + R + 20)), blur=16)
    canvas.alpha_composite(sh, (cx - R - 20 - pad, cy - R - 20 - pad))
    canvas.alpha_composite(arrow)

    out = canvas.resize((1024, 1024), Image.LANCZOS)
    out.save(HERE / "icon.png")

    # .icns via iconutil
    iconset = HERE / "AppIcon.iconset"
    shutil.rmtree(iconset, ignore_errors=True)
    iconset.mkdir()
    for size in (16, 32, 128, 256, 512):
        out.resize((size, size), Image.LANCZOS).save(iconset / f"icon_{size}x{size}.png")
        out.resize((size * 2, size * 2), Image.LANCZOS).save(iconset / f"icon_{size}x{size}@2x.png")
    subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(HERE / "AppIcon.icns")],
                   check=True)
    shutil.rmtree(iconset)
    print("Done:", HERE / "icon.png", HERE / "AppIcon.icns")


if __name__ == "__main__":
    main()
