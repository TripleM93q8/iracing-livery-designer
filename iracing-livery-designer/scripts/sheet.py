"""Lay out captures in one board: the final livery sheet, or numbered colour options.
  python sheet.py --config sheet.json --out sheet.png
{"title":"TEAM X", "subtitle":"Porsche 911 GT3 R", "columns":2, "logo":"logo.png", "accent":"#C9A063",
 "font":"font.ttf", "items":[{"image":"hero.png","label":"3/4 front","wide":true}, ...],
 "colours":[["Silver","#BCBFC4"], ...]}
Item paths are relative to the config. An item may have its own "colours": ["#..", ...] (colour options)."""
import argparse, json, os
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("--config", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--width", type=int, default=2400)
a = ap.parse_args()
c = json.load(open(a.config, encoding="utf-8"))
root = os.path.dirname(os.path.abspath(a.config))
at = lambda p: p if os.path.isabs(p) else os.path.join(root, p)


def font(s):
    for f in (at(c["font"]) if c.get("font") else None, "C:/Windows/Fonts/segoeuib.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "DejaVuSans-Bold.ttf"):
        try:
            if f:
                return ImageFont.truetype(f, s)
        except OSError:
            continue
    return ImageFont.load_default(s)


def text(d, xy, s, f, fill, anchor):
    d.text(xy, shape(s), font=f, fill=fill, anchor=anchor)


def shape(s):
    """Pillow without raqm draws Arabic unjoined and backwards; fix it when the helper packages exist."""
    from PIL import features
    if not any("\u0600" <= ch <= "\u06ff" for ch in s) or features.check("raqm"):
        return s
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(s))
    except ImportError:
        raise SystemExit("Arabic label: run  pip install arabic-reshaper python-bidi")


W, M, G = a.width, 60, 36
bg, ink, acc = (20, 21, 24), (240, 240, 238), c.get("accent", "#C9A063")
cols = c.get("columns", 2)
cw = (W - 2 * M - G * (cols - 1)) // cols
rows, row = [], []
for it in c["items"]:
    im = Image.open(at(it["image"])).convert("RGB")
    if it.get("wide"):
        if row:
            rows.append(row)
            row = []
        rows.append([(it, im)])
    else:
        row.append((it, im))
        if len(row) == cols:
            rows.append(row)
            row = []
if row:
    rows.append(row)
LAB, HEAD = 74, 190
plan, y = [], HEAD
for r in rows:
    w = W - 2 * M if r[0][0].get("wide") else cw
    h = min(round(w * im.height / im.width) for _, im in r)
    plan.append((r, w, h, y))
    y += h + LAB
sw = 170 if c.get("colours") else 0
o = Image.new("RGB", (W, y + sw + 30), bg)
d = ImageDraw.Draw(o)
x = M
if c.get("logo"):
    lg = Image.open(at(c["logo"])).convert("RGBA")
    lg = lg.crop(lg.getbbox())
    k = min(90 / lg.height, 700 / lg.width)
    lg = lg.resize((round(lg.width * k), round(lg.height * k)), Image.LANCZOS)
    o.paste(lg, (M, 85 - lg.height // 2), lg)
    x += lg.width + 40
text(d, (x, 85), c.get("title", ""), font(58), ink, "lm")
text(d, (W - M, 85), c.get("subtitle", ""), font(38), acc, "rm")
d.line([(M, 150), (W - M, 150)], fill=acc, width=3)
for r, w, h, y in plan:
    for i, (it, im) in enumerate(r):
        x = M + i * (w + G)
        k = w / im.width
        im = im.resize((w, round(im.height * k)), Image.LANCZOS)
        t = (im.height - h) // 2
        o.paste(im.crop((0, t, w, t + h)), (x, y))
        text(d, (x, y + h + 32), it.get("label", ""), font(32), ink, "lm")
        for j, col in enumerate(reversed(it.get("colours", []))):
            d.rounded_rectangle((x + w - (j + 1) * 84, y + h + 12, x + w - j * 84 - 10, y + h + 52), 6, fill=col, outline=(150, 150, 150))
if sw:
    y = o.height - sw
    n = len(c["colours"])
    bw = min(420, (W - 2 * M - G * (n - 1)) // n)
    for i, (nm, col) in enumerate(c["colours"]):
        x = M + i * (bw + G)
        d.rounded_rectangle((x, y, x + bw, y + 80), 8, fill=col, outline=(150, 150, 150))
        text(d, (x, y + 112), nm, font(28), ink, "lm")
        d.text((x + bw, y + 112), col, font=font(28), fill=acc, anchor="rm")
o.save(a.out)
print("sheet:", a.out, o.size)
