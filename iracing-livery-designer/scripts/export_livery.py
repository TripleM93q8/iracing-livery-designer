"""Approved artwork -> iRacing TGA + layered PSD, checked against each other.
  python export_livery.py --art art.png --name TeamX_v1 --out final --psd TEMPLATE.psd
         [--parts work/template/parts.png] [--top top.png] [--hide "Color Change Logos"] [--group "Paintable Area"] [--above "Base"]
--art  goes under the template's own decals; --top goes above everything in the paintable group.
Without --psd only the TGA is written."""
import argparse, os, sys
import numpy as np
from PIL import Image
import psdlib as P

ap = argparse.ArgumentParser()
ap.add_argument("--art", required=True)
ap.add_argument("--name", required=True)
ap.add_argument("--out", default=".")
ap.add_argument("--psd")
ap.add_argument("--top")
ap.add_argument("--parts", help="parts.png from template_tool.py: warns about panels the art leaves unpainted")
ap.add_argument("--hide", action="append", default=[])
ap.add_argument("--group", default=P.PAINT)
ap.add_argument("--above", help="layer the art goes on top of (default: the template's base layer)")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
tga = os.path.join(a.out, f"car_{a.name}.tga")


def load(path, size):
    im = Image.open(path).convert("RGBA")
    if im.width != im.height:
        sys.exit(f"{path} is {im.size}; the template is square")
    return im if im.size == size else im.resize(size, Image.LANCZOS)


def save_tga(im):
    im.convert("RGB").save(tga)  # RGB = 24-bit, uncompressed
    back = Image.open(tga)
    h = open(tga, "rb").read(18)
    assert back.mode == "RGB" and h[16] == 24, "TGA is not 24-bit"
    print("TGA ok:", tga, back.size, "24-bit")


if a.parts:
    ids = np.asarray(Image.open(a.parts))
    al = np.asarray(load(a.art, ids.shape[::-1]).getchannel("A"))
    empty = [(int(k), float((al[ids == k] < 250).mean())) for k in np.unique(ids) if k]
    empty = [f"{k} ({v:.0%})" for k, v in empty if v > .02]
    print("unpainted panels:", ", ".join(empty) if empty else "none, every panel is covered")

if not a.psd:
    art = load(a.art, (2048, 2048))
    if a.top:
        art.alpha_composite(load(a.top, (2048, 2048)))
    save_tga(Image.alpha_composite(Image.new("RGBA", art.size, (0, 0, 0, 255)), art))
    sys.exit()

psd = P.open_psd(a.psd)
size = psd.size
group = P.find(psd, a.group)
if group is None:
    sys.exit(f"no '{a.group}' group: this is not the official iRacing template. Ask for the official one, or pass --group")
names = [P.norm(x.name) for x in group]
base = P.base_layer(group)
above = a.above or (base.name if base is not None else None)
if above is None or P.norm(above) not in names:
    sys.exit(f"layer '{above}' not in '{group.name}'. Layers, bottom to top: {[x.name for x in group]}")
print("art goes above:", above, "| template layers that stay on top of it:",
      [x.name for x in list(group)[names.index(P.norm(above)) + 1:] if x.visible and P.norm(x.name) not in map(P.norm, a.hide)])
P.insert(psd, group, load(a.art, size), f"{a.name} Livery", above)
if a.top:
    P.insert(psd, group, load(a.top, size), f"{a.name} Top")
for h in a.hide:
    x = P.find(group, h)
    if x is None:
        sys.exit(f"--hide: no layer '{h}'")
    x.visible = False
out_psd = os.path.join(a.out, f"{a.name}_template.psd")
if os.path.abspath(out_psd) == os.path.abspath(a.psd):
    sys.exit("refusing to overwrite the client's template")
warn = []
black = lambda: Image.new("RGBA", size, (0, 0, 0, 255))
flat = P.flatten(group, size, warn, black())
save_tga(flat)
psd.save(out_psd)
again = P.flatten(P.find(P.open_psd(out_psd), a.group), size, None, black())
diff = np.abs(np.asarray(again.convert("RGB"), int) - np.asarray(Image.open(tga), int)).max()
for w in sorted(set(warn)):
    print("WARNING:", w)
print("PSD:", out_psd, "| max difference PSD vs TGA:", diff)
if diff > 0:
    sys.exit("PSD and TGA do not match")
