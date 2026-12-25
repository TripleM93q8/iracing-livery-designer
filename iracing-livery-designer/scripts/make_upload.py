"""Last step: check the livery files against what Trading Paints and iRacing accept, and pack them for the client.
  python make_upload.py --car final/car_X.tga [--spec final/car_spec_X.tga] --model "Car name as on the site"
         [--folder PAINT_FOLDER] [--id CUSTOMER_ID] [--custom-number] [--mip car_spec_ID.mip] [--lang ar|en] --out upload
Writes upload/1_livery_*.tga (goes to the site), upload/2_for_iracing/car_spec_ID.tga (the sim turns it into the .mip
the site wants) and upload/steps.txt in the client's language. Stops with a list of problems if a file would be refused."""
import argparse, os, shutil, sys
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--car", required=True)
ap.add_argument("--spec")
ap.add_argument("--mip")
ap.add_argument("--model", required=True)
ap.add_argument("--folder")
ap.add_argument("--lang", choices=("ar", "en"), default="en", help="language of steps.txt")
ap.add_argument("--id", default="ID")
ap.add_argument("--custom-number", action="store_true")
ap.add_argument("--out", default="upload")
a = ap.parse_args()
bad = []


def check(path, what):
    n = len(bad)
    if not os.path.exists(path):
        bad.append(f"{what}: the file is missing: {path}")
        return
    ext = os.path.splitext(path)[1].lower()
    if ext != ".tga" and not (ext == ".png" and what == "livery"):
        bad.append(f"{what}: {ext} is not accepted, it must be TGA")
        return
    try:
        im = Image.open(path)
        im.load()
    except Exception as e:
        bad.append(f"{what}: the file is damaged ({e})")
        return
    if im.size not in ((2048, 2048), (1024, 1024)):
        bad.append(f"{what}: size is {im.size}, it must be 2048x2048 (or 1024x1024)")
    if ext == ".tga":
        head = open(path, "rb").read(18)
        if head[16] != 24:
            bad.append(f"{what}: {head[16]}-bit TGA, it must be 24-bit (32-bit can turn the car black)")
    if np.asarray(im.convert("RGB")).reshape(-1, 3).std(0).max() < 1 and what == "livery":
        bad.append("livery: the file is one flat colour, the design is not in it")
    print(f"{what}: {'OK' if len(bad) == n else 'PROBLEM'}  {im.size[0]}x{im.size[1]} {im.mode} {os.path.getsize(path) / 1e6:.1f} MB")


check(a.car, "livery")
if a.spec:
    check(a.spec, "spec map")
if a.mip:
    if not os.path.exists(a.mip) or not a.mip.lower().endswith(".mip"):
        bad.append(f"mip: not a .mip file: {a.mip}")
    elif a.spec and os.path.exists(a.spec) and os.path.getmtime(a.mip) < os.path.getmtime(a.spec):
        bad.append("mip: older than the spec map, so it belongs to an earlier design")
if bad:
    sys.exit("NOT READY FOR UPLOAD:\n- " + "\n- ".join(bad))
os.makedirs(a.out, exist_ok=True)
livery = "1_livery_" + os.path.basename(a.car)
shutil.copyfile(a.car, os.path.join(a.out, livery))
ar = a.lang == "ar"
T = lambda arabic, english: arabic if ar else english
folder = a.folder or T("(مجلد السيارة)", "(your car's folder)")
num = (T("Custom Number (الرقم مرسوم في التصميم، ويحتاج اشتراك Pro)", "Custom Number (it is painted into the design; needs Trading Paints Pro)")
       if a.custom_number else T("Sim-Stamped Number (اللعبة تحط رقمك)", "Sim-Stamped Number (the sim adds your number)"))
s = [T(f"رفع الليفري على Trading Paints: {a.model}", f"Uploading your livery to Trading Paints: {a.model}"), "",
     T("أ. الليفري", "A. The livery"),
     T("1. ادخل tradingpaints.com وسجّل دخولك، وتأكد إن حساب iRacing مربوط.",
       "1. Sign in at tradingpaints.com and check that your iRacing account is linked."),
     T(f"2. افتح My Paints واختر: {a.model}", f"2. Open My Paints and choose: {a.model}"),
     T(f"3. ارفع الملف: {livery}", f"3. Upload this file: {livery}"),
     T(f"4. نوع الرقم: {num}", f"4. Number type: {num}"),
     T("5. مين يستخدمه: Just Me إذا لك وحدك، أو Community إذا تبي تنشره للكل.",
       "5. Who can use it: Just Me to keep it to yourself, or Community to share it with everyone."), ""]
if a.mip:
    shutil.copyfile(a.mip, os.path.join(a.out, "3_spec_" + os.path.basename(a.mip)))
    s += [T("ب. اللمعة (Spec map)", "B. The spec map"),
          T("1. في صفحة الليفري افتح Paint Options واختر Add spec map.", "1. On the livery's page open Paint Options and choose Add spec map."),
          T(f"2. ارفع الملف: 3_spec_{os.path.basename(a.mip)}", f"2. Upload this file: 3_spec_{os.path.basename(a.mip)}"), ""]
elif a.spec:
    d = os.path.join(a.out, "2_for_iracing")
    os.makedirs(d, exist_ok=True)
    name = f"car_spec_{a.id}"
    shutil.copyfile(a.spec, os.path.join(d, name + ".tga"))
    s += [T("ب. اللمعة (Spec map): الموقع ما يقبلها TGA، واللعبة هي اللي تحولها MIP",
            "B. The spec map: the site does not take it as TGA, the sim turns it into a MIP"),
          T(f"1. انسخ 2_for_iracing\\{name}.tga إلى Documents\\iRacing\\paint\\{folder}",
            f"1. Copy 2_for_iracing\\{name}.tga to Documents\\iRacing\\paint\\{folder}")
          + (T("، وبدّل ID برقمك في iRacing (Customer ID)", ", and replace ID with your iRacing Customer ID") if a.id == "ID" else ""),
          T("   إذا فيه ملف بنفس الاسم، احفظ نسخة منه أول.", "   If a file with that name is already there, keep a copy of it first."),
          T("2. افتح iRacing ثم Paint، اختر السيارة وشغّل Show Custom Paint، وانتظر كم ثانية.",
            "2. In iRacing open Paint, pick the car, turn on Show Custom Paint and wait a few seconds."),
          T(f"3. بيطلع في نفس المجلد {name}.mip. تأكد إن وقته الحين، مو قديم.",
            f"3. {name}.mip appears in the same folder. Check that its time is now, not an old one."),
          T("4. في صفحة الليفري في الموقع افتح Paint Options واختر Add spec map، وارفع ملف الـmip.",
            "4. On the livery's page on the site open Paint Options, choose Add spec map and upload the .mip file."),
          T(f"5. بعد الرفع انقل {name}.tga برا مجلد اللعبة.", f"5. After uploading, move {name}.tga out of the sim's folder."), ""]
s += [T("ج. في اللعبة", "C. In the sim"),
      T("شغّل Trading Paints Downloader وقت اللعب، وتأكد إن الليفري الجديد هو المختار للسيارة.",
        "Keep Trading Paints Downloader running while you drive, and check that the new livery is the one selected for the car.")]
open(os.path.join(a.out, "steps.txt"), "w", encoding="utf-8-sig").write("\n".join(s))
print("READY FOR UPLOAD:", os.path.abspath(a.out), sorted(os.listdir(a.out)))
