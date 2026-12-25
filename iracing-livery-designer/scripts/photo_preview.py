"""Concept preview on one screenshot of the client's exact car (no calibration).
  python photo_preview.py --photo car.png --art art.png --panels panels.json --out preview.png [--debug]
panels.json: [{"name":"door", "photo":[[x,y],...], "art":[[u,v],...], "outline":[[x,y],...], "holes":[[[x,y],...]]}]
photo/art are matching points (4 or more, same order): photo in screenshot pixels, art in artwork pixels.
outline (default: the photo points) limits where the panel is drawn; holes are left alone (windows, wheels, lights).
The screenshot must show the car in PLAIN white or light grey. Its light and shadow are kept, so any old logo or
stripe under a panel will show through the new design."""
import argparse, json, sys
import cv2
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
for x in ("photo", "art", "panels", "out"):
    ap.add_argument("--" + x, required=True)
ap.add_argument("--paper", help="paint colour in the photo as #hex (default: measured per panel)")
ap.add_argument("--debug", action="store_true", help="draw the outlines and points")
a = ap.parse_args()
ph = np.asarray(Image.open(a.photo).convert("RGB"), np.float32) / 255
art = np.asarray(Image.open(a.art).convert("RGBA"), np.float32) / 255
H, W = ph.shape[:2]
out = ph ** 2.2
src = out.copy()


def tps(P, Q, X):
    """Smooth warp taking points P to Q, evaluated at X (exact on the points)."""
    s = np.ptp(P, 0).max()
    c = P.mean(0)
    P, X = (P - c) / s, (X - c) / s
    U = lambda A, B: (lambda d: d * np.log(d + 1e-12))(((A[:, None] - B[None]) ** 2).sum(-1))
    n = len(P)
    L = np.zeros((n + 3, n + 3))
    L[:n, :n] = U(P, P)
    L[:n, n:] = np.c_[np.ones(n), P]
    L[n:, :n] = L[:n, n:].T
    w = np.linalg.solve(L, np.r_[Q, np.zeros((3, 2))])
    return U(X, P) @ w[:n] + np.c_[np.ones(len(X)), X] @ w[n:]


for p in json.load(open(a.panels, encoding="utf-8")):
    P, Q = np.array(p["photo"], float), np.array(p["art"], float)
    if len(P) != len(Q) or len(P) < 4:
        sys.exit(f"panel {p['name']}: needs 4 or more matching points")
    ol = np.array(p.get("outline", p["photo"]), float)
    x0, y0 = np.maximum(np.floor(ol.min(0)).astype(int) - 2, 0)
    x1, y1 = np.minimum(np.ceil(ol.max(0)).astype(int) + 3, (W, H))
    gx, gy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
    if len(P) == 4:
        M = cv2.getPerspectiveTransform(P.astype(np.float32), Q.astype(np.float32))
        X = np.stack([gx, gy, np.ones_like(gx)], -1) @ M.T
        uv = X[..., :2] / X[..., 2:]
    else:
        uv = np.concatenate([tps(P, Q, c) for c in np.array_split(np.c_[gx.ravel(), gy.ravel()].astype(float), 64)]).reshape(*gx.shape, 2)
    uv = uv.astype(np.float32)
    # Blur the art first when it is shrunk on screen, so letters stay clean.
    k = max(np.median(np.abs(np.gradient(uv, axis=1))).item(), np.median(np.abs(np.gradient(uv, axis=0))).item(), .01)
    k = max(k, float(np.median(np.hypot(*np.moveaxis(np.gradient(uv, axis=1), -1, 0)))))
    pre = art.copy()
    pre[..., :3] = pre[..., :3] ** 2.2 * pre[..., 3:]
    if k > 1.2:
        pre = cv2.GaussianBlur(pre, (0, 0), .42 * k)
    t = cv2.remap(pre, uv[..., 0], uv[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.int32(ol * 16)], 255, cv2.LINE_AA, 4)
    for h in p.get("holes", []):
        cv2.fillPoly(m, [np.int32(np.array(h, float) * 16)], 0, cv2.LINE_AA, 4)
    m = m[y0:y1, x0:x1].astype(np.float32) / 255
    base = src[y0:y1, x0:x1]
    if a.paper:
        paper = np.array([int(a.paper.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]) ** 2.2
    else:
        paper = np.percentile(base[m > .5], 60, axis=0)
    shade = (base.mean(2) / max(paper.mean(), .02))[..., None]
    if paper.mean() < .12:
        print(f"WARNING: {p['name']} is dark in the photo; light and shadow will be poor. Ask for a white car shot")
    lit = t[..., :3] * np.minimum(shade, 1) + t[..., 3:] * np.clip(shade - 1, 0, None) * .35 * paper.mean()
    al = (t[..., 3] * m)[..., None]
    tgt = out[y0:y1, x0:x1]
    out[y0:y1, x0:x1] = tgt * (1 - al) + lit * m[..., None]
o = (np.clip(out, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
if a.debug:
    o = o.copy()
    for p in json.load(open(a.panels, encoding="utf-8")):
        cv2.polylines(o, [np.int32(p.get("outline", p["photo"]))], True, (255, 0, 255), 1, cv2.LINE_AA)
        for i, q in enumerate(p["photo"]):
            cv2.circle(o, tuple(int(v) for v in q), 3, (255, 0, 0), -1)
            cv2.putText(o, str(i), (int(q[0]) + 4, int(q[1])), 0, .5, (255, 0, 0), 1, cv2.LINE_AA)
Image.fromarray(o).save(a.out)
print("preview:", a.out)
