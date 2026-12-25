"""Copy an approved livery into the iRacing paint folder, with a backup. Run only after the client says yes.
  python install_livery.py --folder CAR --id 123456 --car car_X.tga [--spec car_spec_X.tga]
         [--team] [--custom-number] [--paint-root PATH] [--dry-run]
  python install_livery.py --folder ... --id ... --check-mip     is the .mip newer than the spec TGA?
  python install_livery.py --folder ... --id ... --restore STAMP put a backup back"""
import argparse, datetime, filecmp, os, shutil, sys

ap = argparse.ArgumentParser()
ap.add_argument("--folder", required=True)
ap.add_argument("--id", required=True)
ap.add_argument("--car")
ap.add_argument("--spec")
ap.add_argument("--team", action="store_true", help="--id is a team id")
ap.add_argument("--custom-number", action="store_true", help="number is painted in the art (car_num_)")
ap.add_argument("--paint-root")
ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--check-mip", action="store_true")
ap.add_argument("--restore")
a = ap.parse_args()
if not a.id.isdigit():
    sys.exit("--id must be the numeric iRacing Customer ID (or team id)")
home = os.path.expanduser("~")
roots = [a.paint_root] if a.paint_root else [os.path.join(home, d, "iRacing", "paint")
                                             for d in ("Documents", os.path.join("OneDrive", "Documents"))]
root = next((r for r in roots if os.path.isdir(r)), None)
if not root:
    sys.exit(f"paint folder not found in {roots}; pass --paint-root")
dst = os.path.join(root, a.folder)
if not os.path.isdir(dst):
    near = [d for d in os.listdir(root) if a.folder[:5].lower() in d.lower()]
    sys.exit(f"no folder '{a.folder}' in {root}. Similar: {near}. iRacing makes it once the car is owned and opened.")
who = ("team_" if a.team else "") + a.id
car = os.path.join(dst, f"car_{'num_' if a.custom_number else ''}{who}.tga")
spec = os.path.join(dst, f"car_spec_{who}.tga")
mip = spec[:-4] + ".mip"
store = os.path.join(dst, "_livery_backup")
if a.check_mip:
    if not os.path.exists(mip):
        sys.exit("NO MIP yet: open the car in iRacing with Show Custom Paint on, or drive it in Test Drive")
    t = lambda p: datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M:%S")
    if not os.path.exists(spec):
        sys.exit(f"MIP is from {t(mip)} but the spec TGA is gone, so its age cannot be compared")
    print("spec TGA", t(spec), "| MIP", t(mip))
    if os.path.getmtime(mip) < os.path.getmtime(spec):
        sys.exit("MIP IS OLD: do not upload it")
    print("MIP is fresh, ready to upload:", mip)
    sys.exit()
if a.restore:
    src = os.path.join(store, a.restore)
    if not os.path.isdir(src):
        sys.exit(f"no backup {a.restore}; have {os.listdir(store) if os.path.isdir(store) else []}")
    for f in os.listdir(src):
        if f == "_created.txt":  # files that did not exist before that install
            for g in open(os.path.join(src, f)).read().split():
                if os.path.exists(os.path.join(dst, g)):
                    os.remove(os.path.join(dst, g))
                    print("removed", g)
            continue
        shutil.copy2(os.path.join(src, f), dst)
        print("restored", f)
    sys.exit()
jobs = [(s, d) for s, d in ((a.car, car), (a.spec, spec)) if s]
if not jobs:
    sys.exit("nothing to install: pass --car and/or --spec")
for s, _ in jobs:
    h = open(s, "rb").read(18)
    if h[16] != 24:
        sys.exit(f"{s} is {h[16]}-bit; iRacing car paint must be 24-bit")
old = [d for _, d in jobs if os.path.exists(d)] + ([mip] if a.spec and os.path.exists(mip) else [])
print("will write:", *[d for _, d in jobs], sep="\n  ")
print("will back up:", *(old or ["nothing"]), sep="\n  ")
if a.dry_run:
    sys.exit()
stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
os.makedirs(os.path.join(store, stamp))
for f in old:
    shutil.copy2(f, os.path.join(store, stamp))
new = [d for _, d in jobs if d not in old] + ([mip] if a.spec and mip not in old else [])
open(os.path.join(store, stamp, "_created.txt"), "w").write("\n".join(os.path.basename(f) for f in new))
print("backup:", stamp)
for s, d in jobs:
    shutil.copyfile(s, d)  # new timestamp, so --check-mip can compare
    assert filecmp.cmp(s, d, shallow=False), f"copy of {d} does not match"
    print("installed", d)
