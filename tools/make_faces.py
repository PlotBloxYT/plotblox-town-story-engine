"""Draw extra face expressions and per-character face add-ons in the engine's face style (2026-12-07; the idea of
drawn-in glasses/blush/freckles came from the GigaByte kit, the drawing is our own).

    python tools/make_faces.py                      new expressions -> assets/generated/faces/<name>.png
    python tools/make_faces.py --extras glasses     every face + glasses -> <face>__glasses.png
    python tools/make_faces.py --extras blush,freckles   -> <face>__blush_freckles.png
    python tools/make_faces.py --sheet              preview sheet -> out/faces_sheet.jpg

New expressions: wink smirk laugh determined confused scared.
Add-ons (drawn INTO the face, so nothing covers the eyes): glasses blush freckles stubble.
A character gets add-ons with "face_extras": ["glasses"] in its avatar json (avatars_classic/<name>.json);
the renderer then uses <face>__glasses.png whenever it exists (and the plain face otherwise).
Style matched to the existing set: 1024 px, transparent, ink #141414, 24 px strokes, eyes at y 480.
"""
import argparse
import glob
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "assets", "generated", "faces")
S, K = 1024, 2                        # drawn at 2x, scaled down (smooth edges)
INK = (20, 20, 20, 255)
MOUTH = (42, 16, 22, 255)
W_ = 24
EL, ER, EY = 345, 680, 480            # eye centres


def _c(v):
    return int(round(v * K))


class Pen:
    def __init__(self):
        self.im = Image.new("RGBA", (S * K, S * K), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def line(self, pts, w=W_, col=INK):
        p = [(_c(x), _c(y)) for x, y in pts]
        self.d.line(p, fill=col, width=_c(w), joint="curve")
        r = _c(w) / 2
        for x, y in (p[0], p[-1]):
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=col)

    def dot(self, x, y, rx, ry=None, col=INK):
        ry = rx if ry is None else ry
        self.d.ellipse((_c(x - rx), _c(y - ry), _c(x + rx), _c(y + ry)), fill=col)

    def ring(self, x, y, rx, ry, w=W_, col=INK):
        self.d.ellipse((_c(x - rx), _c(y - ry), _c(x + rx), _c(y + ry)), outline=col, width=_c(w))

    def arc(self, x, y, rx, ry, a0, a1, w=W_, col=INK):
        self.d.arc((_c(x - rx), _c(y - ry), _c(x + rx), _c(y + ry)), a0, a1, fill=col, width=_c(w))

    def poly(self, pts, col):
        self.d.polygon([(_c(x), _c(y)) for x, y in pts], fill=col)

    def out(self):
        return self.im.resize((S, S), Image.LANCZOS)


WHITE = (255, 255, 255, 255)


def eye(p, x, y, pr=24, rx=130, ry=120):
    """The set's eye: white with an ink ring and a dot pupil."""
    p.dot(x, y, rx, ry, col=WHITE)
    p.ring(x, y, rx, ry)
    p.dot(x, y, pr)


def _dots(p, dy=0):
    eye(p, EL, EY + dy)
    eye(p, ER, EY + dy)


def wink():
    p = Pen()
    eye(p, EL, EY)
    p.arc(ER, EY + 30, 85, 60, 200, 340)                  # closed happy eye
    p.line([(235, 330), (455, 320)])
    p.line([(570, 330), (790, 330)])
    p.arc(512, 660, 130, 90, 20, 160)                     # grin
    return p.out()


def smirk():
    p = Pen()
    _dots(p)
    p.line([(225, 320), (455, 320)])
    p.arc(680, 330, 120, 60, 200, 340)                    # one brow raised
    p.line([(420, 745), (560, 735)])
    p.arc(560, 690, 70, 50, 20, 110)                      # mouth corner up on one side
    return p.out()


def laugh():
    p = Pen()
    p.arc(EL, EY + 40, 85, 70, 200, 340)
    p.arc(ER, EY + 40, 85, 70, 200, 340)
    p.arc(EL, 310, 110, 50, 200, 340)
    p.arc(ER, 310, 110, 50, 200, 340)
    p.d.chord((_c(372), _c(600), _c(652), _c(840)), 0, 180, fill=MOUTH, outline=INK, width=_c(W_))   # big D mouth
    p.d.chord((_c(440), _c(740), _c(584), _c(830)), 180, 360, fill=(214, 92, 104, 255))           # tongue
    return p.out()


def determined():
    p = Pen()
    _dots(p, 8)
    p.line([(230, 330), (460, 390)], w=30)                # brows down to the middle
    p.line([(565, 390), (795, 330)], w=30)
    p.line([(430, 745), (595, 745)], w=26)
    return p.out()


def confused():
    p = Pen()
    _dots(p)
    p.arc(EL, 300, 115, 55, 200, 340)                     # one brow up
    p.line([(570, 360), (800, 330)])                      # one brow flat/down
    pts = [(420, 750), (455, 730), (490, 755), (525, 730), (560, 755), (595, 735)]
    p.line(pts, w=20)                                     # wobbly mouth
    return p.out()


def scared():
    p = Pen()
    eye(p, EL, EY, pr=14, rx=140, ry=130)                 # wide eyes, tiny pupils
    eye(p, ER, EY, pr=14, rx=140, ry=130)
    p.line([(230, 300), (450, 250)])                      # worried brows (inner ends up)
    p.line([(575, 250), (795, 300)])
    pts = [(410, 770), (450, 745), (490, 770), (530, 745), (570, 770), (610, 745)]
    p.line(pts, w=20)
    p.poly([(860, 260), (835, 330), (845, 355), (875, 355), (885, 330)], (120, 200, 255, 255))   # sweat drop
    return p.out()


NEW = {"wink": wink, "smirk": smirk, "laugh": laugh, "determined": determined, "confused": confused,
       "scared": scared}


# ------------------------------------------------------------------ add-ons
def glasses(p):
    for x in (EL, ER):
        p.ring(x, EY, 150, 125, w=20)
    p.arc(512, EY + 10, 32, 30, 200, 340, w=18)          # bridge
    p.line([(195, EY - 20), (150, EY - 35)], w=18)
    p.line([(830, EY - 20), (875, EY - 35)], w=18)


def blush(p):
    for x in (235, 790):
        p.dot(x, 660, 70, 34, col=(255, 120, 140, 120))


def freckles(p):
    for x, y in ((230, 640), (265, 610), (285, 660), (745, 640), (780, 610), (800, 660)):
        p.dot(x, y, 9, col=(150, 90, 60, 230))


def stubble(p):
    import random
    r = random.Random(4)
    for _ in range(110):
        x = r.uniform(330, 700)
        y = r.uniform(820, 905) - 0.0007 * (x - 512) ** 2 * 0
        p.dot(x, y, 4.5, col=(60, 45, 40, 200))


EXTRAS = {"glasses": glasses, "blush": blush, "freckles": freckles, "stubble": stubble}


def with_extras(base, names):
    p = Pen()
    for n in names:
        EXTRAS[n](p)
    layer = p.out()
    out = base.copy()
    if "glasses" in names:                                # glasses go over the eyes, cheeks under the ink
        out.alpha_composite(layer)
    else:
        under = Image.new("RGBA", base.size, (0, 0, 0, 0))
        under.alpha_composite(layer)
        under.alpha_composite(base)
        out = under
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--extras", default="")
    ap.add_argument("--sheet", action="store_true")
    a = ap.parse_args()
    os.makedirs(DIR, exist_ok=True)
    for n, fn in NEW.items():
        fn().save(os.path.join(DIR, n + ".png"))
    print("faces: %s" % " ".join(NEW))
    if a.extras:
        names = sorted(x.strip() for x in a.extras.split(",") if x.strip())
        bad = [n for n in names if n not in EXTRAS]
        if bad:
            raise SystemExit("unknown add-on %s (have: %s)" % (bad, ", ".join(EXTRAS)))
        tag = "__" + "_".join(names)
        k = 0
        for f in sorted(glob.glob(os.path.join(DIR, "*.png"))):
            if "__" in os.path.basename(f):
                continue
            with_extras(Image.open(f).convert("RGBA"), names).save(f[:-4] + tag + ".png")
            k += 1
        print("%d faces with %s" % (k, tag))
    if a.sheet:
        fs = [f for f in sorted(glob.glob(os.path.join(DIR, "*.png")))
              if "__" not in os.path.basename(f) or (a.extras and os.path.basename(f).endswith(tag + ".png"))]
        cols = 8
        sh = Image.new("RGB", (cols * 150, ((len(fs) + cols - 1) // cols) * 170), (245, 205, 176))
        d = ImageDraw.Draw(sh)
        for i, f in enumerate(fs):
            im = Image.open(f).convert("RGBA").resize((140, 140), Image.LANCZOS)
            x, y = (i % cols) * 150, (i // cols) * 170
            sh.paste(im, (x + 5, y + 22), im)
            d.text((x + 5, y + 4), os.path.basename(f)[:-4][:22], fill="black")
        os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
        sh.save(os.path.join(ROOT, "out", "faces_sheet.jpg"))
        print("sheet -> out/faces_sheet.jpg")


if __name__ == "__main__":
    main()
