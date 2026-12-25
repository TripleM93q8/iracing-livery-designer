"""Build the iRacing spec map (finish) TGA.  R = metallic, G = roughness (0 smooth, 255 rough), B = clearcoat.
  python make_spec.py --name TeamX_v1 --out final --base satin [--psd TEMPLATE.psd]
         [--colour "#BCBFC4=metallic" ...] [--art art.png] [--mask logos.png=gloss ...]
--colour gives every pixel of --art close to that colour the finish. --mask uses a white-on-black PNG (or its alpha).
Later rules win. --psd keeps the template's own 'Parts' (carbon, vents, trims) from its Custom Spec Map group.
FINISH is a name below or R,G,B."""
import argparse, os, re, sys
import numpy as np
from PIL import Image

# Starting points to tune in the sim. matte/metallic follow Trading Paints' published starters.
FINISH = {"gloss": (0, 40, 0), "satin": (0, 120, 0), "matte": (28, 131, 0), "flat": (0, 224, 0),
          "semi": (120, 80, 0), "metallic": (200, 55, 0), "bright-metallic": (255, 85, 0), "chrome": (255, 10, 0)}


def fin(s):
    v = FINISH.get(s) or tuple(int(x) for x in s.split(","))
    if len(v) != 3 or not all(0 <= x <= 255 for x in v):
        sys.exit(f"bad finish {s}; use one of {list(FINISH)} or R,G,B")
    return np.array(v, float)


ap = argparse.ArgumentParser()
ap.add_argument("--name", required=True)
ap.add_argument("--out", default=".")
ap.add_argument("--base", default="satin")
ap.add_argument("--psd")
ap.add_argument("--art")
ap.add_argument("--colour", action="append", default=[])
ap.add_argument("--mask", action="append", default=[])
ap.add_argument("--tolerance", type=float, default=40)
a = ap.parse_args()
psd = None
size = (2048, 2048)
if a.psd:
    import psdlib as P
    psd = P.open_psd(a.psd)
    size = psd.size
s = np.ones((size[1], size[0], 3)) * fin(a.base)
mix = lambda s, m, v: s * (1 - m[..., None]) + v * m[..., None]
if a.colour:
    if not a.art:
        sys.exit("--colour needs --art")
    art = np.asarray(Image.open(a.art).convert("RGB").resize(size, Image.LANCZOS), float)
    for r in a.colour:
        c, f = r.rsplit("=", 1)
        c = c.lstrip("#")
        if not re.fullmatch(r"[0-9a-fA-F]{6}", c):
            sys.exit(f"bad colour '{r}': write it as #RRGGBB=finish")
        d = np.linalg.norm(art - [int(c[i:i + 2], 16) for i in (0, 2, 4)], axis=2)
        m = np.clip(1.5 - d / a.tolerance, 0, 1)
        print(f"{r}: {(m > .5).mean():.1%} of the sheet")
        if (m > .5).mean() < .0005:
            print(f"WARNING: #{c} is not in the art, so '{f}' was not used anywhere")
        s = mix(s, m, fin(f))
for r in a.mask:
    p, f = r.rsplit("=", 1)
    im = Image.open(p)
    if "A" in im.getbands() and im.getchannel("A").getextrema()[0] < 255:
        im = im.getchannel("A")
    s = mix(s, np.asarray(im.convert("L").resize(size, Image.LANCZOS), float) / 255, fin(f))
if psd:
    spec = P.find(psd, P.SPEC)
    if spec is None:
        print("WARNING: template has no Custom Spec Map group; check that this car supports custom spec maps")
    else:
        for i, ch in enumerate(("red channel", "green channel", "blue channel")):
            g = next((x for x in spec if P.norm(x.name).startswith(ch)), None)
            for x in (g or []):
                if x.visible and not x.is_group() and not P.is_base(x, g):
                    q = np.asarray(P.layer_rgba(x, size), float)
                    m = q[..., 3] / 255
                    s[..., i] = s[..., i] * (1 - m) + q[..., i if q[..., i].max() else 0] * m
                    print(f"kept template {ch} / {x.name}: {m.mean():.1%}")
os.makedirs(a.out, exist_ok=True)
out = os.path.join(a.out, f"car_spec_{a.name}.tga")
Image.fromarray(s.round().clip(0, 255).astype(np.uint8)).save(out)
assert open(out, "rb").read(18)[16] == 24
print("spec ok:", out, size, "24-bit")
