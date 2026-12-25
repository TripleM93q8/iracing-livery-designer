"""Exact preview on the real in-sim car. The sim photographs the car wearing 8 coded paints from one fixed camera;
from those shots every pixel of the car learns its place on the template. After that, any artwork is shown on the
same car without opening the sim again.

  python uv_preview.py patterns --out work/calib             write 01_white.tga ... 08_ramp.tga and spec_flat.tga
  python uv_preview.py solve --shots work/calib/hero --out work/hero.npz      01*.png ... 08*.png, same camera
  python uv_preview.py render --map work/hero.npz --art art.png --out preview.png

Render uses the shots 01 and 02 for light and shadow. Pass --white/--black with two shots taken with the real
spec map to get real shine."""
import argparse, glob, os, sys
import cv2
import numpy as np
from PIL import Image

N, BITS = 2048, 7            # 7 bits per axis = 128 cells of 16 px; the ramp shot finds the place inside a cell
CELL = N >> BITS
TONES = 6
NAMES = ["white", "black", "code1", "code2", "code3", "code4", "code5", "ramp"]
lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
enc = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - .055)


def read(p):
    return np.asarray(Image.open(p).convert("RGB"), np.float32) / 255


def patterns(out):
    os.makedirs(out, exist_ok=True)
    i = np.arange(N)
    g = (i // CELL) ^ ((i // CELL) >> 1)
    planes = [np.broadcast_to(((g >> b) & 1)[None], (N, N)) for b in range(BITS)]
    planes += [np.broadcast_to(((g >> b) & 1)[:, None], (N, N)) for b in range(BITS)]
    planes.append(np.zeros((N, N), int))
    ims = [np.full((N, N, 3), 255), np.zeros((N, N, 3))]
    ims += [np.dstack(planes[k:k + 3]) * 255 for k in range(0, 15, 3)]
    f = (i % CELL + .5) / CELL
    tri = np.where((i // CELL) % 2 == 0, f, 1 - f) * 255
    ims.append(np.dstack([np.broadcast_to(tri[None], (N, N)), np.broadcast_to(tri[:, None], (N, N)), np.zeros((N, N))]))
    for k, (n, im) in enumerate(zip(NAMES, ims), 1):
        Image.fromarray(im.astype(np.uint8)).save(os.path.join(out, f"{k:02d}_{n}.tga"))
    Image.fromarray(np.full((N, N, 3), (0, 255, 0), np.uint8)).save(os.path.join(out, "spec_flat.tga"))
    print("wrote 8 paints + spec_flat.tga to", out)


def smooth(uv, good, paint, sigma=4.0):
    """Split the car into panels (no jump in the map), then fit a local plane inside each one. That removes the
    noise and fills unread pixels without mixing two panels across a seam."""
    H, W = good.shape
    cut = ~good
    for ax in (0, 1):
        j = np.abs(np.diff(uv, axis=ax)).max(2) > CELL * 1.25
        cut |= np.pad(j, ((0, 1), (0, 0)) if ax == 0 else ((0, 0), (0, 1)))
    n, lab, st, _ = cv2.connectedComponentsWithStats((~cut).astype(np.uint8), connectivity=4)
    keep = [k for k in range(1, n) if st[k, 4] >= 25]
    best = np.full((H, W), 1e-4, np.float32)
    out = uv.copy()
    R = int(sigma * 3) + 2
    for k in keep:
        x, y, w, h = st[k, :4]
        v = np.s_[max(y - R, 0):y + h + R, max(x - R, 0):x + w + R]
        m = (lab[v] == k).astype(np.float64)
        gy, gx = np.mgrid[:m.shape[0], :m.shape[1]].astype(np.float64)
        g = lambda a: cv2.GaussianBlur(a, (2 * R + 1, 2 * R + 1), sigma, borderType=cv2.BORDER_CONSTANT)
        s0 = np.maximum(g(m), 1e-9)
        mx, my = g(m * gx) / s0, g(m * gy) / s0
        xx, yy, xy = g(m * gx * gx) / s0 - mx ** 2 + .05, g(m * gy * gy) / s0 - my ** 2 + .05, g(m * gx * gy) / s0 - mx * my
        det = xx * yy - xy ** 2
        res = []
        for i in (0, 1):
            t = uv[v][..., i].astype(np.float64)
            c = t[m > 0].mean()
            t = (t - c) * m
            mt = g(t) / s0
            tx, ty = g(t * gx) / s0 - mx * mt, g(t * gy) / s0 - my * mt
            res.append(mt + c + ((tx * yy - ty * xy) * (gx - mx) + (ty * xx - tx * xy) * (gy - my)) / det)
        # A pixel belongs to its own panel; unread pixels go to the panel with most weight around them.
        weight = np.where(m > 0, 2, np.where(np.isin(lab[v], keep), 0, s0)).astype(np.float32)
        win = weight > best[v]
        best[v][win] = weight[win]
        out[v][win] = np.dstack(res)[win]
    left = paint & (best <= 1e-4)
    if left.any() and (~left & paint).any():
        src = paint & ~left
        _, l2 = cv2.distanceTransformWithLabels((~src).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        ys, xs = np.nonzero(src)
        idx = np.zeros(l2.max() + 1, int)
        idx[l2[ys, xs]] = np.arange(len(ys))
        q = idx[l2[left]]
        out[left] = out[ys[q], xs[q]]
    return out.astype(np.float32)


def solve(shots, out):
    ims = []
    for k in range(1, 9):
        f = [p for p in sorted(glob.glob(os.path.join(shots, f"{k:02d}*"))) if p.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp"))]
        if not f:
            sys.exit(f"missing shot {k:02d} ({NAMES[k - 1]}) in {shots}")
        ims.append(read(f[0]))
    if len({i.shape for i in ims}) > 1:
        sys.exit("the shots differ in size; the window must not change between shots")
    W, K = lin(ims[0]), lin(ims[1])
    span = W - K
    paint = span.min(2) > .02
    if paint.mean() < .02:
        sys.exit("white and black shots look the same: the custom paint was not showing")
    # Nothing outside the paint may move between shots, otherwise the camera moved.
    still = ~cv2.dilate((np.abs(ims[0] - ims[1]).max(2) > .03).astype(np.uint8), np.ones((41, 41))).astype(bool)
    if still.any():
        for k, im in enumerate(ims[1:], 2):
            e = np.abs(im - ims[0]).max(2)[still].mean()
            if e > .02:
                print(f"WARNING: shot {k:02d} background differs ({e:.3f}); did the camera or light change?")
    r = [np.clip((lin(i) - K) / np.maximum(span, 1e-3), 0, 1) for i in ims[2:]]
    bits = np.concatenate(r[:5], 2)[..., :2 * BITS]
    conf = np.abs(enc(bits) - .5)

    def axis(o):
        b = (enc(bits[..., o:o + BITS]) > .5).astype(int)
        c = b[..., BITS - 1].copy()
        v = c.copy()
        for q in range(BITS - 2, -1, -1):
            c = c ^ b[..., q]
            v = v * 2 + c
        return v

    cu, cv_ = axis(0), axis(BITS)
    # At most one blurred bit per axis is normal (a cell edge). More means a panel edge or a stamped decal.
    good = paint & ((conf[..., :BITS] < .18).sum(2) <= 1) & ((conf[..., BITS:] < .18).sum(2) <= 1)
    if good.sum() < 1000:
        sys.exit("could not read the codes; check that shots 03-07 are in order and not blurred")

    # The ramp is evenly spread over the car, so ranking its values undoes the sim's tone curve. The curve bends
    # differently in light and shade, so it is measured in brightness bands and blended between them.
    lum, ramp = W.mean(2), r[5]
    mid, tone = [], []
    edges = np.quantile(lum[good], np.linspace(0, 1, TONES + 1))
    for j in range(TONES):
        z = good & (lum >= edges[j]) & (lum <= edges[j + 1])
        mid.append(np.median(lum[z]))
        tone.append(np.quantile(np.r_[ramp[..., 0][z], ramp[..., 1][z]], np.linspace(0, 1, 256)))
    mid, tone = np.array(mid), np.maximum.accumulate(np.array(tone), 1) + np.arange(256) * 1e-7
    pos = np.interp(lum, mid, np.arange(TONES))

    def fine(t, cell):
        f = 0
        for j in range(TONES):
            f = f + np.interp(t, tone[j], np.linspace(0, 1, 256)) * np.clip(1 - np.abs(pos - j), 0, 1)
        return (cell + np.where(cell % 2 == 0, f, 1 - f)) * CELL

    uv = np.dstack([fine(ramp[..., 0], cu), fine(ramp[..., 1], cv_)]).astype(np.float32)
    med = np.dstack([cv2.medianBlur(uv[..., i], 5) for i in (0, 1)])
    good &= np.abs(uv - med).max(2) < CELL
    uv = smooth(uv, good, paint)
    np.savez_compressed(out, uv=uv, paint=paint, good=good, white=ims[0], black=ims[1],
                        mid=mid, tone=tone.astype(np.float32))
    print(f"map saved: {out} | paint = {paint.mean():.1%} of the shot | read directly = {good.sum() / paint.sum():.1%}")
    if good.sum() / paint.sum() < .7:
        print("WARNING: under 70% read; use a bigger, sharper shot with motion blur and depth of field off")


def render(map_, art, out, white=None, black=None):
    m = np.load(map_)
    uv, paint = m["uv"], m["paint"]
    wi, bi = (read(white) if white else m["white"]), (read(black) if black else m["black"])
    if wi.shape != m["white"].shape or bi.shape != wi.shape:
        sys.exit("--white/--black must come from the same camera and size as the calibration shots")
    W, K = lin(wi), lin(bi)
    im = Image.open(art).convert("RGBA")
    im = Image.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, 255)), im).convert("RGB")
    a = lin(np.asarray(im.resize((N, N), Image.LANCZOS), np.float32) / 255).astype(np.float32)
    mid, tone = m["mid"], m["tone"]
    # Average four samples per screen pixel so thin lines do not break up.
    du, dv = np.gradient(uv, axis=1), np.gradient(uv, axis=0)
    jump = (np.abs(du).max(2) > 12) | (np.abs(dv).max(2) > 12)
    du[jump] = 0
    dv[jump] = 0
    acc = 0
    for x in (-.25, .25):
        for y in (-.25, .25):
            p = (uv + x * du + y * dv - .5).astype(np.float32)
            acc = acc + cv2.remap(a, p[..., 0], p[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    e = enc(acc / 4).clip(0, 1) * 255
    pos = np.interp(lin(m["white"]).mean(2), mid, np.arange(len(mid)))[..., None]
    lo = np.minimum(pos.astype(int), len(mid) - 2)
    x0 = np.minimum(e.astype(int), 254)
    curve = lambda b: tone[b, x0] * (1 - (e - x0)) + tone[b, x0 + 1] * (e - x0)
    amount = curve(lo) * (1 - (pos - lo)) + curve(lo + 1) * (pos - lo)
    res = enc(K + amount * np.maximum(W - K, 0))
    o = np.where(paint[..., None], res, wi)
    Image.fromarray((o.clip(0, 1) * 255 + .5).astype(np.uint8)).save(out)
    print("preview:", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    s = ap.add_subparsers(dest="cmd", required=True)
    p = s.add_parser("patterns"); p.add_argument("--out", required=True)
    p = s.add_parser("solve"); p.add_argument("--shots", required=True); p.add_argument("--out", required=True)
    p = s.add_parser("render"); p.add_argument("--map", required=True); p.add_argument("--art", required=True)
    p.add_argument("--out", required=True); p.add_argument("--white"); p.add_argument("--black")
    a = ap.parse_args()
    if a.cmd == "patterns":
        patterns(a.out)
    elif a.cmd == "solve":
        solve(a.shots, a.out)
    else:
        render(a.map, a.art, a.out, a.white, a.black)
