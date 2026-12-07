"""Shorts thumbnail (1080x1920) from two clean (uncaptioned) frames + big bold text.

    python bounce/tools/make_thumbnail.py <top.png> <bottom.png> <out.jpg> "TOP TEXT" "bottom text"

Top half = the hook action, bottom half = the narrator's reaction. Text: Montserrat 900, white with a thick black
outline; the top line on a yellow banner. Colours get a vivid boost so it pops in the feed.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf")
W, H = 1080, 1920


def fill(img, w, h, focus_y=0.42):
    """Scale + crop img to exactly w x h, keeping the point at focus_y (0 top .. 1 bottom) in view."""
    s = max(w / img.width, h / img.height)
    im = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x0 = (im.width - w) // 2
    y0 = int(min(max(0, im.height * focus_y - h / 2), im.height - h))
    return im.crop((x0, y0, x0 + w, y0 + h))


def pop(im):
    im = ImageEnhance.Color(im).enhance(1.35)
    im = ImageEnhance.Contrast(im).enhance(1.12)
    return ImageEnhance.Brightness(im).enhance(1.05)


def text(d, xy, s, size, fill_c="white", stroke=12, anchor="mm"):
    f = ImageFont.truetype(FONT, size)
    d.text(xy, s, font=f, fill=fill_c, stroke_width=stroke, stroke_fill="black", anchor=anchor)
    return d.textbbox(xy, s, font=f, stroke_width=stroke, anchor=anchor)


def fit_size(d, s, maxw, start):
    size = start
    while size > 40:
        f = ImageFont.truetype(FONT, size)
        b = d.textbbox((0, 0), s, font=f, stroke_width=12)
        if b[2] - b[0] <= maxw:
            return size
        size -= 4
    return size


def main():
    top, bottom, out, t1, t2 = sys.argv[1:6]
    canvas = Image.new("RGB", (W, H), "black")
    a = pop(fill(Image.open(top).convert("RGB"), W, H // 2, 0.40))
    b = pop(fill(Image.open(bottom).convert("RGB"), W, H // 2, 0.62))
    canvas.paste(a, (0, 0))
    canvas.paste(b, (0, H // 2))
    d = ImageDraw.Draw(canvas)
    d.rectangle((0, H // 2 - 7, W, H // 2 + 7), fill="black")            # split line
    s1 = fit_size(d, t1, W - 80, 150)                                     # top banner
    f1 = ImageFont.truetype(FONT, s1)
    bb = d.textbbox((W // 2, 170), t1, font=f1, stroke_width=12, anchor="mm")
    d.rounded_rectangle((bb[0] - 30, bb[1] - 18, bb[2] + 30, bb[3] + 18), 28, fill="#facc15", outline="black", width=8)
    text(d, (W // 2, 170), t1, s1, "white")
    s2 = fit_size(d, t2, W - 120, 130)                                    # bottom line
    text(d, (W // 2, H // 2 + 130), t2, s2, "white")
    canvas.save(out, quality=95)
    print("thumbnail ->", out)


if __name__ == "__main__":
    main()
