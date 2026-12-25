<div dir="rtl">

# مصمم ليفري iRacing: مهارة لـ Claude

[English](README.md) · **العربية**

اوصف الليفري اللي تبيه، وأرسل تمبليت سيارتك، واعتمد صورة المعاينة، وتستلم ملفات جاهزة للرفع على [Trading Paints](https://www.tradingpaints.com). تشتغل على أي سيارة لها تمبليت في iRacing، وتكلمك **بالعربي أو الإنجليزي** على حسب اللغة اللي تكتب فيها.

![مثال لليفري معروض على السيارة من قدام ومن ورا](docs/preview.jpg)

*تصميم تجريبي بأدوات المهارة، معروض على السيارة.*

## وش تستلم

| الملف | وش فايدته |
|---|---|
| <span dir="ltr">`1_livery_….tga`</span> | الليفري بصيغة 24-bit، ترفعه على Trading Paints مباشرة |
| <span dir="ltr">`2_for_iracing/car_spec_….tga`</span> | ملف اللمعة (معدني، لامع، مطفي). iRacing يحوله إلى MIP اللي يطلبه الموقع |
| <span dir="ltr">`steps.txt`</span> | خطوات الرفع بلغتك وبأسماء ملفاتك |
| <span dir="ltr">`…_template.psd`</span> | ملف PSD بالطبقات للتعديل لاحقاً |

## كيف تشتغل

1. **السيارة:** تقول الموديل والسنة بالضبط.
2. **الفكرة:** الجو، الألوان، اسم الفريق، الشعارات، الرعاة، وأي ليفري عاجبك.
3. **التمبليت:** ترسل ملف PSD حق السيارة. تنزله مجاناً من [Trading Paints](https://www.tradingpaints.com/cartemplates) أو من صفحة Paint في iRacing.
4. **المعاينة:** توصلك صورة مع خيارات ألوان واقتراحات، وتعدّل لين تعتمد.
5. **الملفات:** ما تنعمل إلا بعد اعتمادك، وبعدها ينفحص المقاس والصيغة وسلامة الملف والقطع اللي ما تلونت.
6. **الرفع:** خطوات واضحة لليفري واللمعة.

![يسار: كل قطعة في التمبليت مرقمة. يمين: ملف الليفري النهائي](docs/template.jpg)

*يسار: المهارة ترقّم كل قطعة في التمبليت. يمين: ملف الليفري المبني عليه.*

## التثبيت

**تطبيق Claude أو claude.ai:** نزّل [ملف المهارة](iracing-livery-designer.skill)، وارفعه من الإعدادات في قسم Skills. إذا ما انقبل الملف، غيّر آخر اسمه إلى <span dir="ltr">`.zip`</span>. لازم يكون تشغيل الأكواد مفعّل.

**Claude Code:** انسخ مجلد `iracing-livery-designer` إلى مجلد المهارات، وثبّت مكتبات بايثون (Python 3.10 أو أحدث).

ويندوز (PowerShell)، من داخل المجلد اللي نزلته:

<div dir="ltr">

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills" | Out-Null
Copy-Item iracing-livery-designer "$env:USERPROFILE\.claude\skills\" -Recurse -Force
python -m pip install -r iracing-livery-designer\scripts\requirements.txt
```

</div>

ماك أو لينكس:

<div dir="ltr">

```bash
mkdir -p ~/.claude/skills
cp -r iracing-livery-designer ~/.claude/skills/
python3 -m pip install -r iracing-livery-designer/scripts/requirements.txt
```

</div>

بعدها افتح محادثة جديدة.

## الاستخدام

اطلب بكلامك العادي، أو اكتب <span dir="ltr">`/iracing-livery-designer`</span> في Claude Code:

> أبي ليفري لسيارتي Acura NSX GT3 في iRacing، كحلي وأبيض مع لمسة برتقالي، واسم الفريق "Your Team".

جهّز معك:

- ملف التمبليت (PSD) لسيارتك
- شعار الفريق وشعارات الرعاة (PNG شفاف أو SVG)
- للمعاينة: iRacing مفتوح على نفس جهاز الويندوز، أو لقطة للسيارة بيضاء سادة من صفحة Paint

## السيارات المجرّبة

| التمبليت | قراءة القطع وترقيمها | الليفري و PSD واللمعة |
|---|---|---|
| Mercedes-AMG GT3 2020 | نعم | نعم |
| Lamborghini Huracán GT3 EVO | نعم | نعم |
| McLaren 720S GT3 EVO | نعم | نعم |
| Acura NSX GT3 EVO 22 | نعم | نعم |

باقي السيارات المفروض تشتغل، لأن الأدوات تقرأ الطبقات من التمبليت اللي ترسله. إذا سيارة ما اشتغلت، افتح Issue واكتب اسمها والرسالة اللي طلعت لك.

## أشياء لازم تعرفها

- **اللمعة:** الموقع ما يقبل إلا <span dir="ltr">`.mip`</span>، و iRacing بس هو اللي يطلّعه. هالخطوة تصير على جهازك، وشرحها في <span dir="ltr">`steps.txt`</span>.
- **المعاينة:** مع Claude Code على ويندوز و iRacing موجود، المهارة تصوّر سيارتك بنفسها بعد إذنك: تلفها في صفحة Paint، وتصوّرها في دقيقة ونص تقريباً، وترجّع ملفات طلائك. والمعاينة تطلع قريبة جداً من اللعبة (تأكدنا منها داخل اللعبة على المرسيدس والماكلارين). غير كذا تستخدم لقطة وحدة منك، والأماكن تكون تقريبية.
- **شوف الليفري في iRacing قبل ما ترفعه.**
- **الشعارات:** iRacing يطلب إذن مكتوب لشعارات وعلامات الغير، ويمنع التبغ والكحول والمخدرات والمحتوى السياسي.
- **الرقم المرسوم في التصميم** يحتاج Trading Paints Pro.
- تمبليتات iRacing مو موجودة هنا. نزّلها من الصفحات الرسمية.

هذا مشروع غير رسمي، وما له علاقة بـ iRacing أو Trading Paints أو Anthropic أو أي شركة سيارات. الأسماء والعلامات ملك أصحابها.

</div>
