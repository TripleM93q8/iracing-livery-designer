"""Read an iRacing car template (PSD).
  python template_tool.py TEMPLATE.psd --out work/template
Writes: report.txt (layer tree), layers/*.png, guide.png (wireframe + number/sponsor/mandatory areas),
and parts_test.png: every body panel numbered, with arrows to the template's top. Show that file on the car with the
preview script to learn which panel is which, and how each one is turned."""
import argparse, colorsys, json, os, re
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import psdlib as P

ap = argparse.ArgumentParser()
ap.add_argument("psd")
ap.add_argument("--out", default="template")
a = ap.parse_args()
psd = P.open_psd(a.psd)
size = psd.size
os.makedirs(os.path.join(a.out, "layers"), exist_ok=True)
lines = [f"{os.path.basename(a.psd)}  size={size}  mode={psd.color_mode}"]


def walk(g, d=0, path=""):
    for x in reversed(list(g)):
        off = "" if x.visible else "  [hidden]"
        lines.append("  " * d + ("+ " if x.is_group() else "- ") + f"{x.name}  bbox={x.bbox}{off}")
        if x.is_group():
            walk(x, d + 1, path + x.name + "__")
        elif "pattern" not in x.name.lower():
            fn = re.sub(r"[^\w\-]+", "_", path + x.name)[:110] + ".png"
            P.layer_rgba(x, size).save(os.path.join(a.out, "layers", fn))


walk(psd)
guide = Image.new("RGBA", size, (60, 62, 66, 255))
legend = []
for name, col in (("Mask", None), ("Wire", (150, 215, 255)), ("Sponsor Blocks", (80, 200, 120)),
                  ("Number Blocks", (255, 90, 90)), ("Car Mandatory", None)):
    x = P.find(psd, name)
    if x is None or x.is_group():
        lines.append(f"NOTE: no '{name}' layer")
        continue
    im = P.layer_rgba(x, size)
    if col:
        al = im.getchannel("A").point(lambda v: int(v * .75))
        im = Image.new("RGBA", size, col + (0,))
        im.putalpha(al)
    guide.alpha_composite(im)
    legend.append(name)
d = ImageDraw.Draw(guide)
step = size[0] // 16
for i in range(0, size[0], step):
    d.line([(i, 0), (i, size[1])], fill=(255, 255, 0, 70))
    d.line([(0, i), (size[0], i)], fill=(255, 255, 0, 70))
    d.text((i + 3, 2), str(i), fill=(255, 255, 0, 255))
    d.text((3, i + 2), str(i), fill=(255, 255, 0, 255))
guide.convert("RGB").save(os.path.join(a.out, "guide.png"))

# Number the body panels: in the wireframe every panel is one connected net of lines.
wire = P.find(psd, "Wire")
if wire is not None and not wire.is_group():
    w = np.asarray(P.layer_rgba(wire, size))[..., 3]
    n, lab, st, _ = cv2.connectedComponentsWithStats((w > 60).astype(np.uint8), connectivity=8)
    found = []
    for k in np.argsort(-st[1:, 2] * st[1:, 3])[:250] + 1:
        x, y, ww, hh = st[k, :4]
        c, _ = cv2.findContours((lab[y:y + hh, x:x + ww] == k).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        f = np.zeros((hh, ww), np.uint8)
        cv2.drawContours(f, c, -1, 1, -1)
        if f.sum() > size[0] * size[1] // 5000:
            found.append((int(f.sum()), (int(x), int(y), int(ww), int(hh)), f))
    found = sorted(found, key=lambda q: -q[0])[:254]
    ids = np.zeros((size[1], size[0]), np.uint8)
    test = np.full((size[1], size[0], 3), 40, np.uint8)
    for k, (area, (x, y, ww, hh), f) in enumerate(found, 1):
        ids[y:y + hh, x:x + ww][f > 0] = k
        hue = tuple(int(255 * v) for v in colorsys.hsv_to_rgb(k * .381966 % 1, .55, .95))
        tile = Image.new("RGB", (ww, hh), hue)
        td = ImageDraw.Draw(tile)
        t = max(34, min(110, min(ww, hh) // 2))
        font = ImageFont.load_default(t * .45)
        for ty in range(t // 2, hh + t // 2, t):
            for tx in range(t // 2, ww + t // 2, int(t * 1.3)):
                td.text((tx - t * .12, ty), str(k), font=font, fill=(0, 0, 0), anchor="mm")
                ax = tx + t * .32
                td.polygon([(ax, ty - t * .2), (ax - t * .1, ty - t * .02), (ax + t * .1, ty - t * .02)], fill=(200, 0, 0))
        big = cv2.dilate(f, np.ones((3, 3), np.uint8)) > 0
        test[y:y + hh, x:x + ww][big] = np.asarray(tile)[big]
    Image.fromarray(ids).save(os.path.join(a.out, "parts.png"))
    Image.fromarray(test).save(os.path.join(a.out, "parts_test.png"))
    json.dump([dict(id=k, area=q[0], x=q[1][0], y=q[1][1], w=q[1][2], h=q[1][3]) for k, q in enumerate(found, 1)],
              open(os.path.join(a.out, "parts.json"), "w"), indent=0)
    lines.append(f"{len(found)} body panels numbered: parts_test.png (to look at), parts.png (pixel value = panel number)")
else:
    lines.append("NOTE: no wireframe, so the panels are not numbered; find them in guide.png")

official = P.find(psd, P.PAINT) is not None and wire is not None
lines.append("OFFICIAL TEMPLATE: yes" if official else
             "OFFICIAL TEMPLATE: NO. This looks like somebody's finished paint, not iRacing's blank template. Ask the client for the official one")
paint = P.find(psd, P.PAINT)
if paint is not None:
    b = P.base_layer(paint)
    lines.append(f"art will go above layer: {b.name if b is not None else 'NOT FOUND, pass --above'}")
for g in (P.PAINT, P.SPEC):
    if P.find(psd, g) is None:
        lines.append(f"WARNING: group '{g}' not found, pass the right group name to the export scripts")
open(os.path.join(a.out, "report.txt"), "w", encoding="utf-8").write("\n".join(lines))
print("\n".join(lines))
print("guide layers:", ", ".join(legend))
