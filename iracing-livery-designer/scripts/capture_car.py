"""Photograph one car for uv_preview.py (Windows). iRacing repaints the car by itself when the paint file changes, so
the 8 coded paints are swapped and photographed automatically. The driver's own files are kept and put back.

  python capture_car.py auto --folder CAR --id 123456 --session work/cap [--views front34 rear34]
In iRacing: Paint, choose the car (it then opens seen from behind, leave it like that), Show Custom Paint on. Then hands
off: the tool turns and zooms the car with the mouse, takes every view and puts the driver's files back. iRacing must
stay in front, nothing may cover the car, Trading Paints and the simulator closed. Push the mouse to stop it.
Views: front34 rear34 (right front, left rear), front34_left rear34_right, left right front rear, or name=degrees
(0 behind, 90 left side, 180 front, 270 right side).

  python capture_car.py run ...same...      the person sets each camera angle and presses F8 instead

One step at a time (for an assistant that controls the screen):
  python capture_car.py begin  --folder CAR --id ID --session work/cap
  python capture_car.py view   --session work/cap front34      the 8 shots with the camera as it is now
  python capture_car.py paint  --session work/cap FILE.tga [--spec SPEC.tga]   any livery (or 1..8), for a check shot
  python capture_car.py shot   --session work/cap front34/real  save one shot
  python capture_car.py finish --session work/cap              put the driver's files back and check them

Stopped half way? Run finish: it always works from the saved copies."""
import argparse, ctypes, hashlib, json, os, shutil, subprocess, sys, time
from ctypes import wintypes as w
import numpy as np
from PIL import Image, ImageGrab

HERE = os.path.dirname(os.path.abspath(__file__))


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def find_viewer():
    """Screen rectangle of the car viewer, and the iRacing window it sits in."""
    u = ctypes.windll.user32
    u.WindowFromPoint.argtypes, u.WindowFromPoint.restype = [w.POINT], w.HWND
    u.GetAncestor.argtypes, u.GetAncestor.restype = [w.HWND, w.UINT], w.HWND
    main, view = [], []
    proto = ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)

    def info(h):
        t, c, r = ctypes.create_unicode_buffer(200), ctypes.create_unicode_buffer(200), w.RECT()
        u.GetWindowTextW(h, t, 200)
        u.GetClassNameW(h, c, 200)
        u.GetWindowRect(h, ctypes.byref(r))
        return t.value, c.value, (r.left, r.top, r.right, r.bottom)

    def child(h, _):
        if info(h)[1] == "viewerView":
            view.append(info(h)[2])
        return True

    def top(h, _):
        t, c, r = info(h)
        if c.startswith("Chrome_WidgetWin"):
            if t == "iRacing" and u.IsWindowVisible(h) and not u.IsIconic(h):
                main.append((h, r))
            u.EnumChildWindows(h, proto(child), 0)
        return True
    u.EnumWindows(proto(top), 0)
    if not main:
        sys.exit("the iRacing window is not open (or it is minimised)")
    h, (x0, y0, x1, y1) = main[0]
    box = next((v for v in view if v[2] - v[0] > 400 and v[0] >= x0 and v[1] >= y0 and v[2] <= x1 and v[3] <= y1), None)
    if not box:
        sys.exit("the car viewer is not open: in iRacing go to Paint and choose the car")
    for fx, fy in ((.5, .5), (.1, .1), (.9, .1), (.1, .9), (.9, .9)):
        q = w.POINT(int(box[0] + fx * (box[2] - box[0])), int(box[1] + fy * (box[3] - box[1])))
        if u.GetAncestor(u.WindowFromPoint(q), 2) != h:
            sys.exit("another window covers the car: bring iRacing to the front")
    return box


def grab():
    return ImageGrab.grab(find_viewer(), all_screens=True).convert("RGB")


def load(s):
    p = os.path.join(s, "state.json")
    if not os.path.exists(p):
        sys.exit(f"no session in {s}; run begin first")
    return json.load(open(p, encoding="utf-8"))


def busy():
    """Another program writing paint files, or a running session, would spoil the shots (or somebody's race)."""
    t = subprocess.run(["tasklist", "/fo", "csv", "/nh"], capture_output=True, text=True, errors="replace").stdout.lower()
    if "iracingsim64" in t:
        sys.exit("the simulator is running: leave the session first")
    if '"trading paints' in t:
        sys.exit("Trading Paints is running: close it from the icon next to the clock first")


def begin(a):
    busy()
    if os.path.exists(os.path.join(a.session, "state.json")):
        sys.exit("this session is already open; run finish first")
    home = os.path.expanduser("~")
    roots = [a.paint_root] if a.paint_root else [os.path.join(home, d, "iRacing", "paint")
                                                 for d in ("Documents", os.path.join("OneDrive", "Documents"))]
    dst = next((os.path.join(r, a.folder) for r in roots if os.path.isdir(os.path.join(r, a.folder))), None)
    if not dst or not a.id.isdigit():
        sys.exit(f"paint folder '{a.folder}' not found in {roots}, or --id is not a number")
    keep = os.path.join(a.session, "original")
    os.makedirs(keep, exist_ok=True)
    files = {}
    for n in (f"car_{a.id}.tga", f"car_{a.id}.mip", f"car_num_{a.id}.tga", f"car_spec_{a.id}.tga", f"car_spec_{a.id}.mip"):
        p = os.path.join(dst, n)
        files[n] = None
        if os.path.exists(p):
            shutil.copy2(p, keep)
            files[n] = md5(p)
            assert md5(os.path.join(keep, n)) == files[n], "backup copy does not match"
    json.dump(dict(dst=os.path.abspath(dst), id=a.id, files=files), open(os.path.join(a.session, "state.json"), "w"), indent=1)
    cal = os.path.join(a.session, "patterns")
    if not os.path.exists(os.path.join(cal, "08_ramp.tga")):
        sys.path.insert(0, HERE)
        import uv_preview
        uv_preview.patterns(cal)
    print("kept safe:", [n for n, h in files.items() if h] or "nothing was there", "in", keep)


def paint(a, which, spec=None):
    s = load(a.session)
    cal = os.path.join(a.session, "patterns")
    if str(which).isdigit():
        which = os.path.join(cal, next(f for f in os.listdir(cal) if f.startswith(f"{int(which):02d}_")))
        spec = spec or os.path.join(cal, "spec_flat.tga")
    num = os.path.join(s["dst"], f"car_num_{s['id']}.tga")
    if os.path.exists(num):
        os.remove(num)  # it would win over car_ID.tga; finish brings it back
    sp = os.path.join(s["dst"], f"car_spec_{s['id']}.tga")
    if spec and not (os.path.exists(sp) and md5(sp) == md5(spec)):
        shutil.copyfile(spec, sp)
    shutil.copyfile(which, os.path.join(s["dst"], f"car_{s['id']}.tga"))
    print("on the car:", os.path.basename(which))


def shot(a, name, im=None):
    im = im or grab()
    p = os.path.join(a.session, "shots", name + ".png")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p)
    print("saved", p, im.size)


def moved(x, y, part):
    if x.size != y.size:
        sys.exit("the viewer changed size; start this view again")
    return (np.abs(np.asarray(x, np.int16) - np.asarray(y, np.int16)).max(2) > 25).mean() > part


def view(a, name):
    load(a.session)
    last = grab()
    for k in range(1, 9):
        paint(a, k)
        start = time.time()
        if k == 1:
            time.sleep(6)  # the flat finish has to load too, and the car may already be white
        while k > 1 and not moved(grab(), last, .01):
            if time.time() - start > 30:
                sys.exit(f"paint {k} never showed up. Is Show Custom Paint on? Run finish, then try again")
            time.sleep(.4)
        calm, now = 0, grab()
        while calm < 3:  # wait until it stands still
            time.sleep(.5)
            new = grab()
            calm = 0 if moved(new, now, .0005) else calm + 1
            now = new
            if time.time() - start > 60:
                sys.exit("the picture never stands still; do not touch the camera")
        shot(a, f"{name}/{k:02d}", now)
        last = now


def at_mouse(x, y):
    q = w.POINT()
    ctypes.windll.user32.GetCursorPos(ctypes.byref(q))
    return abs(q.x - x) < 25 and abs(q.y - y) < 25


def drag(box, dx, each=None, step=None):
    """Turn the car by dragging sideways dx pixels, low in the viewer. each(done) is called after every step."""
    u, room = ctypes.windll.user32, int((box[2] - box[0]) * .8)
    y = int(box[1] + .9 * (box[3] - box[1]))
    step, done = step or 12, 0
    while abs(done) < abs(dx):
        find_viewer()  # stops if something covers the car
        part = min(abs(dx) - abs(done), room)
        way = 1 if dx > 0 else -1
        x = int((box[0] + box[2]) / 2 - way * part / 2)
        u.SetCursorPos(x, y)
        time.sleep(.1)
        u.mouse_event(2, 0, 0, 0, 0)
        try:
            go = 0
            while go < part:
                time.sleep(.02)
                if not at_mouse(x + way * go, y):
                    sys.exit("stopped: the mouse was moved")
                go = min(part, go + step)
                u.SetCursorPos(x + way * go, y)
                if each:
                    each(done + way * go)
            time.sleep(.15)
        finally:
            u.mouse_event(4, 0, 0, 0, 0)
        done += way * part
        time.sleep(.2)


def small(im):
    g = im.convert("L")
    return np.asarray(g.resize((240, round(240 * g.height / g.width)), Image.BOX), np.float32)


def car_box(im):
    """Where the car is: everything with sharp detail (the backdrop is a smooth gradient)."""
    g = np.asarray(im.convert("L").resize((im.width // 2, im.height // 2), Image.BOX), np.float32)
    e = (np.abs(np.diff(g, axis=1))[:-1] + np.abs(np.diff(g, axis=0))[:, :-1]) > 24
    e[:int(e.shape[0] * .12), int(e.shape[1] * .88):] = False  # the mouse hints in the corner
    e[:4] = e[-4:] = e[:, :4] = e[:, -4:] = False  # the viewer's own frame
    xs, ys = np.where(e.sum(0) > 2)[0], np.where(e.sum(1) > 2)[0]
    if not len(xs) or not len(ys):
        sys.exit("cannot see a car in the viewer")
    return xs[0] / e.shape[1], ys[0] / e.shape[0], xs[-1] / e.shape[1], ys[-1] / e.shape[0]


def full_turn(box):
    """Pixels of dragging that turn the car once round, measured by turning it until the first picture comes back."""
    first, seen = small(grab()), []

    def look(done):
        time.sleep(.07)
        seen.append((done, float(np.abs(small(grab()) - first).mean())))
    width = box[2] - box[0]
    drag(box, int(width * .78), look, max(4, width // 160))
    d, e = np.array(seen).T
    top = e.max()
    far = np.where(e > .6 * top)[0][0]
    k = far + int(np.argmin(e[far:]))
    if e[k] > .35 * top or k > len(e) - 2:
        # the first deep dip may lie before a later, equal one: none found at all
        sys.exit("could not measure a full turn; use 'run' and set the camera by hand")
    for j in range(far, k):  # the first return, not the second
        if e[j] < e[k] * 1.25 + .3 and e[j] <= e[j - 1] and e[j] <= e[j + 1]:
            k = j
            break
    a, b, c = e[k - 1], e[k], e[k + 1]
    per = d[k] + (d[1] - d[0]) * (.5 * (a - c) / (a - 2 * b + c) if a - 2 * b + c > 0 else 0)
    return float(per), int(d[-1]), e


ANGLES = dict(rear=0, rear34=48, left=90, front34_left=135, front=180, front34=225, right=270, rear34_right=312)


def auto(a):
    want = {}
    for v in a.views:
        n, _, deg = v.partition("=")
        if not deg and n not in ANGLES:
            sys.exit(f"unknown view '{n}': use one of {', '.join(ANGLES)} or name=degrees")
        want[n] = float(deg) if deg else ANGLES[n]
    box = find_viewer()
    x0, y0, x1, y1 = car_box(grab())
    if not a.any_start and (abs(x0 + x1 - 1) > .06 or x1 - x0 > .55):
        sys.exit("the car is not seen from straight behind. Choose the car again in Paint so the view starts fresh")
    begin(a)
    ok = False
    try:
        paint(a, 1)
        time.sleep(6)
        per, turned, _ = full_turn(box)
        at = turned / per * 360
        print(f"one full turn = {per:.0f} pixels of dragging")
        u = ctypes.windll.user32
        for n, deg in want.items():
            drag(box, round(((deg - at + 180) % 360 - 180) / 360 * per))
            at = deg
            time.sleep(.6)
            for _ in range(12):  # fill the viewer without cutting anything off
                x0, y0, x1, y1 = car_box(grab())
                if min(x0, y0, 1 - x1, 1 - y1) < .035 or max(x1 - x0, (y1 - y0)) > .86:
                    break
                u.mouse_event(0x800, 0, 0, 120, 0)
                time.sleep(.5)
            for _ in range(12):
                x0, y0, x1, y1 = car_box(grab())
                if min(x0, y0, 1 - x1, 1 - y1) > .012:
                    break
                u.mouse_event(0x800, 0, 0, ctypes.c_ulong(-120).value, 0)
                time.sleep(.5)
            print(f"[{n}] car fills {x1 - x0:.0%} x {y1 - y0:.0%} of the viewer")
            view(a, n)
        ok = True
    finally:
        finish(a)
    if ok:
        print("DONE. Look at one shot of every view, then run uv_preview.py solve on each")


def finish(a):
    s = load(a.session)
    for n, h in s["files"].items():
        p, k = os.path.join(s["dst"], n), os.path.join(a.session, "original", n)
        if h:
            shutil.copy2(k, p)
            assert md5(p) == h, f"{n} was not restored correctly; the original is {k}"
            print("restored", n)
        elif os.path.exists(p):
            os.remove(p)
            print("removed", n)
    os.rename(os.path.join(a.session, "state.json"), os.path.join(a.session, "state_done.json"))
    print("the driver's files are back")


def run(a):
    import winsound
    begin(a)
    try:
        for v in a.views:
            print(f"\n[{v}] set the camera in iRacing, then press F8")
            while not ctypes.windll.user32.GetAsyncKeyState(0x77) & 0x8000:
                time.sleep(.05)
            time.sleep(1)
            view(a, v)
            winsound.Beep(900, 500)
    finally:
        finish(a)


if __name__ == "__main__":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except (AttributeError, OSError):
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    P = {n: sub.add_parser(n) for n in ("auto", "run", "begin", "view", "paint", "shot", "finish")}
    for n in P:
        P[n].add_argument("--session", required=True)
    for n in ("auto", "run", "begin"):
        P[n].add_argument("--folder", required=True)
        P[n].add_argument("--id", required=True)
        P[n].add_argument("--paint-root")
    for n in ("auto", "run"):
        P[n].add_argument("--views", nargs="+", default=["front34", "rear34"])
    P["auto"].add_argument("--any-start", action="store_true", help="skip the check that the car is seen from behind")
    P["paint"].add_argument("which")
    P["paint"].add_argument("--spec")
    P["shot"].add_argument("name")
    P["view"].add_argument("name")
    a = ap.parse_args()
    if a.cmd == "paint":
        paint(a, a.which, a.spec)
    elif a.cmd == "shot":
        shot(a, a.name)
    elif a.cmd == "view":
        view(a, a.name)
    else:
        globals()[a.cmd](a)
