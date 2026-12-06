"""Chapters 8-12: Weighted Scoring & Sensitivity Analysis, 9 Wireframes, Traceability, Risks, Sources."""

from __future__ import annotations

from .common import BY, ROWS, TIER, badge, h2
from .part_a import bars
from .part_b import SHORT


def sec8() -> str:
    ex = BY["REQ-04"]
    rows = ""
    for r in ROWS:
        rows += (
            f'<tr><td class="c">{r["rank"]}</td><td class="c"><span class="id">{r["req_id"]}</span></td><td>{r["title_fa"]}</td>'
            f'<td class="c">{r["category_fa"]}</td><td class="c">{r["qfd_type_fa"]}</td><td class="c">{r["mentions"]}</td>'
            f'<td class="c">{r["reddit_demand"]:.1f}</td><td class="c">{r["pain_severity"]:.1f}</td>'
            f'<td class="c">{r["educational_value"]:.0f}</td><td class="c">{r["feasibility"]:.0f}</td>'
            f'<td class="c"><b>{r["weighted_score"]:.2f}</b></td><td class="c">{badge(r["moscow"])}</td>'
            f'<td class="c">{r["story_points"]}</td></tr>'
        )
    bar_html = ""
    for r in ROWS:
        col = TIER[r["moscow"]][1]
        bar_html += bars([(f'{r["req_id"]} {SHORT[r["req_id"]]}', r["weighted_score"])], maxv=100, color=col)

    schemes = [
        ("پایه", (0.35, 0.25, 0.25, 0.15)),
        ("وزن برابر", (0.25, 0.25, 0.25, 0.25)),
        ("تقاضا‌محور", (0.5, 0.2, 0.2, 0.1)),
        ("ارزش‌محور", (0.2, 0.2, 0.4, 0.2)),
        ("بدون دادهٔ ردیت", (0.0, 0.4, 0.4, 0.2)),
    ]
    ranks = {}
    for k, w in schemes:
        sc = {
            r["req_id"]: w[0] * r["reddit_demand"]
            + w[1] * r["pain_severity"]
            + w[2] * r["educational_value"]
            + w[3] * r["feasibility"]
            for r in ROWS
        }
        order = sorted(sc, key=lambda x: -sc[x])
        ranks[k] = {q: i + 1 for i, q in enumerate(order)}

    srows = ""
    for r in ROWS:
        cells = ""
        for k, _ in schemes:
            v = ranks[k][r["req_id"]]
            st = "background:#fee4e2;font-weight:700" if v <= 4 else ""
            cells += f'<td class="c" style="{st}">{v}</td>'
        srows += f'<tr><td><span class="id">{r["req_id"]}</span> {SHORT[r["req_id"]]}</td>{cells}</tr>'
    shead = "".join(f'<th class="c">{k}</th>' for k, _ in schemes)

    def tot(m: str, key: str) -> int:
        return sum(r[key] for r in ROWS if r["moscow"] == m)

    sums = "".join(
        f'<tr><td>{badge(m)}</td><td class="c">{sum(1 for r in ROWS if r["moscow"] == m)}</td>'
        f'<td class="c">{tot(m, "story_points")}</td><td class="c">{tot(m, "estimated_hours")}</td></tr>'
        for m in TIER
    )
    sprints = [
        ("S1", "هفته ۱–۲", "راه‌اندازی معماری و CI/CD، احراز هویت (FR-01, 02)، پایهٔ ذخیره و همگام‌سازی (FR-31)، نهایی‌سازی UX، ارزیابی فروشندهٔ ASR", "Must"),
        ("S2", "هفته ۳–۴", "آزمون تعیین سطح و مسیر (FR-05, 06, 07)، موتور تمرین بدون قلب (FR-09, 10)، شروع تولید محتوای A1", "Must"),
        ("S3", "هفته ۵–۶", "استریک و هدف روزانه (FR-18, 19, 20)، پنل مدرس (FR-32)، بازخورد و گرامر (FR-12, 13, 14)", "Must + Should"),
        ("S4", "هفته ۷–۸", "مرور SRS و واژگان (FR-15, 16, 17)، تثبیت همگام‌سازی (FR-31). <b>خروجی: نسخهٔ آلفا داخلی</b>", "Should"),
        ("S5", "هفته ۹–۱۰", "تشخیص گفتار (FR-24, 25)، حساب و پشتیبانی (FR-03, 04)، اشتراک و پرداخت (FR-11)", "Should"),
        ("S6", "هفته ۱۱–۱۲", "لیگ و ضدتقلب (FR-21, 22)، تنظیمات و دسترس‌پذیری (FR-28)، آزمون پایان واحد (FR-08)", "Should"),
        ("S7", "هفته ۱۳–۱۴", "پنل مدیر (FR-33)، گروه مطالعه (FR-23)، گزارش خطای محتوا (FR-27)؛ تست کارایی و امنیت", "Should"),
        ("S8", "هفته ۱۵–۱۶", "بتای بسته، رفع باگ، مستندات (PR-05)، آمادهٔ انتشار. <b>در صورت ظرفیت:</b> FR-26, 29 (Could)", "Release"),
    ]
    spt = "".join(
        f'<tr><td class="c"><b class="ltr">{a}</b></td><td class="c">{b}</td><td>{c}</td><td class="c">{d}</td></tr>'
        for a, b, c, d in sprints
    )
    return f"""
<h1>۸. اولویت‌گذاری و جدول امتیازدهی</h1>
{h2('۸', '۱', 'چرا امتیازدهی وزن‌دار؟')}
<p>اولویت‌بندی صرفاً سلیقه‌ای (مثلاً «به نظر من این مهم است») در پروژه‌ها اختلاف و بازکاری می‌آورد. در این سند هر نیازمندی با چهار معیار در مقیاس ۰ تا ۱۰۰ امتیاز می‌گیرد و امتیاز نهایی به سطح MoSCoW نگاشت می‌شود؛ بنابراین هر اولویت یک «دلیل عددی» دارد که قابل بحث و بازنگری است.</p>
<div class="note info" style="text-align:center;font-size:10.5pt"><span class="ltr" style="font-size:10pt"><b>Score = 0.35 × Demand + 0.25 × Pain + 0.25 × Value + 0.15 × Feasibility</b></span></div>
<table class="keep-together"><thead><tr><th>معیار</th><th class="c" style="width:14mm">وزن</th><th>نحوهٔ محاسبه</th><th style="width:26mm">نوع</th></tr></thead><tbody>
<tr><td><b>تقاضای کاربران (Demand)</b></td><td class="c">35٪</td><td>نرمال‌سازی فراوانی موضوع و میزان تعامل (Upvote + نظر) در پست‌های ۴ ماه اخیر</td><td>مبتنی بر داده</td></tr>
<tr><td><b>شدت مشکل (Pain)</b></td><td class="c">25٪</td><td>نسبت پست‌های دارای شکایت، باگ، تهدید به ترک یا درخواست تغییر</td><td>مبتنی بر داده</td></tr>
<tr><td><b>ارزش آموزشی/کسب‌وکار (Value)</b></td><td class="c">25٪</td><td>اثر مستقیم بر یادگیری واقعی و ماندگاری کاربر</td><td>داوری کارشناسی</td></tr>
<tr><td><b>امکان‌پذیری (Feasibility)</b></td><td class="c">15٪</td><td>هزینه، ریسک فنی و پیچیدگی در نسخهٔ اول</td><td>داوری کارشناسی</td></tr></tbody></table>
<p><b>مثال محاسبه (REQ-04):</b> <span class="ltr">0.35×{ex['reddit_demand']} + 0.25×{ex['pain_severity']} + 0.25×{ex['educational_value']:.0f} + 0.15×{ex['feasibility']:.0f} = {ex['weighted_score']:.2f}</span> ← بالای ۷۰ ⇒ ضروری.</p>
<h3>نگاشت امتیاز به اولویت</h3>
<table class="keep-together"><thead><tr><th class="c" style="width:24mm">امتیاز</th><th style="width:36mm">سطح</th><th>معنی</th></tr></thead><tbody>
<tr><td class="c ltr">≥ 70</td><td>{badge('Must-have')}</td><td>بدون آن نسخهٔ اول معنا ندارد (Must).</td></tr>
<tr><td class="c ltr">61 – 69.9</td><td>{badge('Should-have')}</td><td>ارزش بالا؛ در صورت امکان در نسخهٔ اول (Should).</td></tr>
<tr><td class="c ltr">56 – 60.9</td><td>{badge('Could-have')}</td><td>مفید؛ می‌تواند به نسخه‌های بعد برود (Could).</td></tr>
<tr><td class="c ltr">&lt; 56</td><td>{badge("Won't-have (v1)")}</td><td>برای نسخه‌های آینده برنامه‌ریزی می‌شود.</td></tr></tbody></table>

{h2('۸', '۲', 'نمودار امتیاز نهایی')}
<div class="fig">{bar_html}<div class="cap">شکل ۴. امتیاز وزن‌دار هر نیازمندی (رنگ = سطح اولویت: قرمز ضروری، نارنجی مهم، آبی مطلوب، خاکستری بعدی)</div></div>

{h2('۸', '۳', 'جدول کامل امتیازدهی')}
<table class="compact"><thead><tr><th class="c">رتبه</th><th class="c">کد</th><th>نیازمندی</th><th class="c">نوع</th><th class="c">QFD</th><th class="c">پست</th><th class="c">تقاضا<br>35٪</th><th class="c">درد<br>25٪</th><th class="c">ارزش<br>25٪</th><th class="c">امکان<br>15٪</th><th class="c">امتیاز</th><th class="c">اولویت</th><th class="c">SP</th></tr></thead><tbody>{rows}</tbody></table>
<p class="small">SP = Story Point (برآورد اولیه). «پست» = تعداد پست‌های مرتبط از ۱۸۰۰ پست نمونه.</p>

{h2('۸', '۴', 'تحلیل حساسیت: آیا اولویت‌ها به وزن‌ها وابسته‌اند؟')}
<p>برای آنکه نتیجه فقط محصول انتخاب خاص وزن‌ها نباشد، رتبه‌ها با چهار ترکیب دیگر محاسبه شد. خانه‌های قرمز، ۴ رتبهٔ برتر در هر سناریو است.</p>
<table class="keep-together"><thead><tr><th>نیازمندی</th>{shead}</tr></thead><tbody>{srows}</tbody></table>
<ul>
<li><b>REQ-04 و REQ-07</b> در هر چهار سناریوی «با دادهٔ ردیت» در رتبه‌های ۱ و ۲ می‌مانند؛ و <b>REQ-03 و REQ-01</b> در سه سناریو در ۴ رتبهٔ برتر هستند (در سناریوی ارزش‌محور جای REQ-03 را REQ-08 می‌گیرد). یعنی هستهٔ «ضروری» نسبت به انتخاب وزن‌ها مقاوم است.</li>
<li>اگر دادهٔ ردیت نادیده گرفته شود (ستون آخر)، ترتیب به‌شدت تغییر می‌کند: REQ-07 از رتبه ۲ به ۱۱ و «حالت آفلاین» از رتبه ۱۴ به ۵ می‌رود. این نشان می‌دهد ارزش واقعی روش داده‌محور، در اصلاح قضاوت‌های شهودی است.</li>
<li>REQ-02، REQ-13 و REQ-08 مرز «ضروری/مهم» هستند؛ پیشنهاد می‌شود پس از پایلوت ۵۰۰ نفره دوباره امتیازدهی شوند.</li>
</ul>

{h2('۸', '۵', 'خلاصهٔ بار کاری و نقشهٔ راه ۱۶ هفته‌ای')}
<table class="keep-together"><thead><tr><th>سطح</th><th class="c">تعداد REQ</th><th class="c">جمع SP</th><th class="c">جمع ساعت (برآورد اولیه)</th></tr></thead><tbody>{sums}</tbody></table>
<p class="small">برآورد ساعت‌ها اولیه است و باید در جلسهٔ Planning Poker تیم دوباره برآورد شود.</p>
<table class="keep-together"><thead><tr><th class="c" style="width:12mm">اسپرینت</th><th class="c" style="width:20mm">بازه</th><th>محتوای اصلی</th><th class="c" style="width:22mm">اولویت</th></tr></thead><tbody>{spt}</tbody></table>"""


def phone(inner: str, foot: bool = True) -> str:
    nav = '<div class="ph-foot"><span>خانه</span><span>مرور</span><span>لیگ</span><span>پروفایل</span></div>' if foot else ""
    return f'<div class="phone"><div class="notch"></div>{inner}{nav}</div>'


def wf(code: str, title: str, desc: str, inner: str, foot: bool = True) -> str:
    return f'<div class="wf">{phone(inner, foot)}<div class="t"><span class="ltr">{code}</span> {title}</div><div class="d">{desc}</div></div>'


def circles(n: int, on: int) -> str:
    return "".join(
        f'<span class="circle{" on" if i < on else ""}">{d}</span>'
        for i, d in enumerate(["ش", "ی", "د", "س", "چ", "پ", "ج"][:n])
    )


def sec9() -> str:
    w1 = wf(
        "W-01",
        "شروع و تعیین هدف",
        "FR-01، FR-05، FR-20",
        """<div style="text-align:center;font-weight:700;font-size:8.4pt;margin:1.8mm 0">خوش آمدید به زبان‌یار</div>
<div class="box g" style="text-align:center">هدف یادگیری شما چیست؟</div>
<div class="box">سفر</div><div class="box">کار و مکالمهٔ حرفه‌ای</div><div class="box sel"><b>آزمون (IELTS/TOEFL)</b></div><div class="box">مهاجرت</div>
<div style="margin:1.5mm 0">زمان مطالعهٔ روزانه:</div>
<div style="text-align:center"><span class="circle">۵</span><span class="circle on">۱۰</span><span class="circle">۱۵</span><span class="circle">۲۰</span></div>
<div class="btn">ادامه و تعیین سطح</div>
<div style="text-align:center;margin-top:2mm;font-size:6pt;color:#667085">ورود با: ایمیل &nbsp;|&nbsp; موبایل &nbsp;|&nbsp; Google</div>""",
        foot=False,
    )
    w2 = wf(
        "W-02",
        "آزمون تعیین سطح CEFR",
        "FR-05",
        """<div class="ph-bar"><span>✕</span><span>سؤال ۷ از حدود ۲۰</span></div><div class="prog"><i style="width:35%"></i></div>
<div style="margin:2mm 0;font-weight:700">جملهٔ درست را انتخاب کنید:</div>
<div class="box"><span class="ltr">She don't like coffee.</span></div><div class="box sel"><span class="ltr">She doesn't like coffee.</span></div><div class="box"><span class="ltr">She not like coffee.</span></div>
<div class="box g" style="text-align:center">نمی‌دانم (بدون جریمه)</div>
<div class="btn">بررسی</div>
<div style="text-align:center;margin-top:2.5mm;font-size:6.1pt;color:var(--brand2)">رد کردن و انتخاب دستی سطح</div>
<div style="text-align:center;margin-top:2.8mm;font-size:5.9pt;color:#667085">آزمون تطبیقی: دشواری با پاسخ‌ها تغییر می‌کند</div>""",
        foot=False,
    )
    w3 = wf(
        "W-03",
        "خانه و مسیر یادگیری",
        "FR-06، FR-07، FR-18، FR-20",
        """<div class="ph-bar"><span><b>سطح B1</b></span><span class="pill">استریک: ۱۲ روز</span></div>
<div class="box ok">هدف امروز: ۸ از ۱۰ دقیقه<div class="prog"><i style="width:80%"></i></div></div>
<div class="box" style="border-style:solid">واحد ۱: معرفی و سلام <span class="pill">A1</span> ✓</div>
<div class="box sel"><b>واحد ۲: خانواده و خانه</b> <span class="pill">A1</span><div class="prog"><i style="width:60%"></i></div><span style="font-size:5.9pt">واژگان · گرامر · شنیداری · گفتاری</span></div>
<div class="box">واحد ۳: خرید و رستوران <span class="pill">A2</span></div>
<div class="box">واحد ۴: سفر و حمل‌ونقل <span class="pill">A2</span></div>
<div class="btn">ادامهٔ درس</div>""",
    )
    w4 = wf(
        "W-04",
        "درس: بازخورد بدون جریمه",
        "FR-10، FR-12، FR-14، FR-15، FR-27",
        """<div class="ph-bar"><span>✕</span><span class="pill">بدون محدودیت خطا</span></div><div class="prog"><i style="width:55%"></i></div>
<div style="margin:1mm 0;font-weight:700"><span class="ltr">I ___ to school every day.</span></div>
<div class="box">go</div><div class="box bad">goes ✗</div>
<div class="box ok" style="margin-top:1.8mm"><b>پاسخ درست: <span class="ltr">go</span></b><br>با ضمیر <span class="ltr">I</span> در زمان حال ساده، به فعل «s» اضافه نمی‌شود.<br><span style="color:var(--brand2)">چرا؟ راهنمای گرامر ←</span></div>
<div style="font-size:5.9pt;color:#475467">✓ به صف مرور SRS اضافه شد &nbsp;|&nbsp; گزارش خطای محتوا</div>
<div class="btn">ادامه</div>""",
        foot=False,
    )
    w5 = wf(
        "W-05",
        "مرور SRS و بانک واژگان",
        "FR-15، FR-16، FR-17",
        """<div class="ph-bar"><b>مرور امروز</b><span class="pill">۱۴ کارت</span></div>
<div class="box" style="height:24mm;text-align:center;padding-top:5.5mm"><div class="ltr" style="font-size:11.5pt"><b>reliable</b></div><div style="color:#667085">لمس برای نمایش معنی</div><div style="color:var(--brand2);font-weight:600;margin-top:1mm">▶ پخش تلفظ</div></div>
<div style="display:flex;gap:1mm;margin-top:1mm"><div class="btn o" style="flex:1">سخت<br><span style="font-size:5.4pt">۱ روز</span></div><div class="btn" style="flex:1">خوب<br><span style="font-size:5.4pt">۴ روز</span></div><div class="btn o" style="flex:1">آسان<br><span style="font-size:5.4pt">۹ روز</span></div></div>
<div class="box g" style="margin-top:2.5mm">بانک واژگان من (۳۱۲ واژه)<br><span style="color:#667085">جست‌وجو…</span></div>
<div style="text-align:center;font-size:6.1pt;color:var(--brand2)">خروجی به Anki / CSV</div>""",
    )
    w6 = wf(
        "W-06",
        "تمرین تلفظ (ASR)",
        "FR-24، FR-25",
        """<div class="ph-bar"><span>✕</span><span class="pill">گفتاری</span></div>
<div style="text-align:center;margin:2mm 0"><div class="ltr" style="font-size:8.8pt;font-weight:700">Where is the train station?</div><div style="color:#667085;font-size:5.9pt">پخش آهسته · پخش عادی</div></div>
<div style="text-align:center;margin:1mm 0"><span class="circle on" style="width:12mm;height:12mm;line-height:11.6mm;font-size:7.2pt">میکروفون</span></div>
<div style="text-align:center;height:6mm;margin:1mm 0"><span style="display:inline-block;width:1mm;height:3mm;background:#12766e;margin:0 .4mm"></span><span style="display:inline-block;width:1mm;height:5mm;background:#12766e;margin:0 .4mm"></span><span style="display:inline-block;width:1mm;height:2mm;background:#12766e;margin:0 .4mm"></span><span style="display:inline-block;width:1mm;height:6mm;background:#12766e;margin:0 .4mm"></span><span style="display:inline-block;width:1mm;height:4mm;background:#12766e;margin:0 .4mm"></span></div>
<div class="box ok"><b>امتیاز تلفظ: ۸۶٪</b><br>کلمهٔ <span class="ltr"><b>station</b></span> را شفاف‌تر بگویید (تکیه روی بخش اول).</div>
<div class="btn">دوباره بگو</div><div class="btn o">رد کردن (محیط عمومی)</div>""",
        foot=False,
    )
    w7 = wf(
        "W-07",
        "پروفایل، استریک و لیگ",
        "FR-18، FR-19، FR-22، FR-23",
        f"""<div class="ph-bar"><b>پروفایل من</b><span class="pill">B1</span></div>
<div class="box ok" style="text-align:center"><b style="font-size:8.8pt">۱۲ روز پیاپی</b><br><div style="margin-top:1mm">{circles(7, 5)}</div></div>
<div class="box">محافظ استریک: ۱ از ۱ این ماه<br><span style="font-size:5.7pt;color:#475467">در صورت خطای سیستم، استریک خودکار بازیابی می‌شود</span></div>
<div style="display:flex;gap:1mm"><div class="box g" style="flex:1;text-align:center">واژگان<br><b>312</b></div><div class="box g" style="flex:1;text-align:center">دقت<br><b>91٪</b></div></div>
<div class="box row"><span>لیگ هفتگی</span><span>خاموش ◐</span></div>
<div class="box">گروه مطالعه: ۳ دوست · چالش هفته</div>""",
    )
    w8 = wf(
        "W-08",
        "تنظیمات، حریم خصوصی و پشتیبانی",
        "FR-03، FR-04، FR-28",
        """<div class="ph-bar"><b>تنظیمات</b></div>
<div class="box row"><span>زبان رابط</span><span>فارسی ▾</span></div>
<div class="box row"><span>حالت تاریک</span><span>◐</span></div>
<div class="box row"><span>اندازهٔ متن</span><span>— ● —</span></div>
<div class="box row"><span>کاهش انیمیشن / تایپ آزاد</span><span>◐</span></div>
<div class="box g"><b>حریم خصوصی</b><br>صدای ضبط‌شده پس از ارزیابی حذف می‌شود</div>
<div class="box">دریافت داده‌های من</div><div class="box bad">حذف حساب</div>
<div class="box">پشتیبانی و پیگیری تیکت</div>""",
    )
    web = """<div class="web"><div class="top"><span><b>پنل مدرس و مدیر — زبان‌یار</b></span><span>نیلوفر (مدیر محتوا) ▾</span></div>
<div class="body"><div class="side"><div class="on">دروس و تمرین‌ها</div><div>گزارش خطای محتوا (۷)</div><div>تقلب لیگ (۳)</div><div>تیکت‌ها (۱۲)</div><div>کاربران و اشتراک</div><div>گزارش آماری</div><div>ممیزی (Audit Log)</div></div>
<div class="main"><div style="display:flex;gap:2mm;margin-bottom:2mm">
<div class="box g" style="flex:1;text-align:center">کاربر فعال روزانه<br><b>—</b></div><div class="box g" style="flex:1;text-align:center">خطای محتوای باز<br><b>7</b></div><div class="box g" style="flex:1;text-align:center">تیکت بدون پاسخ &gt; ۲۴ ساعت<br><b>2</b></div><div class="box g" style="flex:1;text-align:center">موارد مشکوک تقلب XP<br><b>3</b></div></div>
<div style="display:flex;justify-content:space-between;align-items:center"><b>مدیریت دروس</b><span><span class="btn" style="display:inline-block;padding:.6mm 3mm;margin-top:0">+ درس جدید</span></span></div>
<table><thead><tr><th>عنوان درس</th><th>سطح CEFR</th><th>وضعیت</th><th>نسخه</th><th>اقدام</th></tr></thead><tbody>
<tr><td>خانواده و خانه</td><td>A1</td><td>منتشرشده</td><td>v3</td><td>ویرایش</td></tr>
<tr><td>خرید و رستوران</td><td>A2</td><td>در انتظار تأیید زبان‌شناس</td><td>v1</td><td>تأیید / رد</td></tr>
<tr><td>سفر و حمل‌ونقل</td><td>A2</td><td>پیش‌نویس</td><td>v1</td><td>ارسال برای تأیید</td></tr></tbody></table>
<div style="font-size:6.5pt;color:#667085">انتشار درس بدون نیاز به نسخهٔ جدید اپ انجام می‌شود (FR-32). هر تغییر در Audit Log ثبت می‌شود.</div></div></div></div>"""
    return f"""
<h1>۹. وایرفریم‌ها</h1>
<p>وایرفریم‌های زیر، صفحه‌های اصلی نسخهٔ اول را در حد «طرح اولیهٔ بدون رنگ و تصویر» نشان می‌دهند تا ارتباط نیازمندی‌ها با رابط کاربری روشن شود. چیدمان کاملاً راست‌به‌چپ (RTL) است. زیر هر صفحه، شناسهٔ FRهای پوشش‌داده‌شده نوشته شده است. این طرح‌ها نهایی نیستند و در اسپرینت اول با طراح UX بازبینی می‌شوند.</p>
<div class="wf-row">{w1}{w2}{w3}</div>
<div class="wf-row">{w4}{w5}{w6}</div>
<div class="wf-row">{w7}{w8}<div class="wf" style="width:53mm;padding-top:6mm;font-size:7.6pt;color:#475467;line-height:1.85;text-align:right"><b style="color:var(--brand)">اصول طراحی برگرفته از داده‌ها</b><br>• خطا = فرصت یادگیری، نه تنبیه (<span class="ltr">W-04</span>)<br>• توضیح گرامر همیشه رایگان و یک لمس دورتر (<span class="ltr">W-04</span>)<br>• لیگ و تقلب‌پذیری قابل خاموش‌شدن (<span class="ltr">W-07</span>)<br>• حریم خصوصی صدا شفاف (<span class="ltr">W-06</span>، <span class="ltr">W-08</span>)<br>• بدون دیوار پرداخت وسط درس</div></div>
<h2>پنل وب مدرس و مدیر (<span class="ltr">W-09</span>)</h2>
<div class="fig">{web}<div class="cap">شکل ۵. وایرفریم پنل وب مدرس/مدیر — پوشش FR-32 و FR-33 و DR-05 و DR-06</div></div>
<h2>نگاشت وایرفریم‌ها به نیازمندی‌ها و تصمیم‌های طراحی</h2>
<table><thead><tr><th class="c" style="width:14mm">صفحه</th><th>نیازمندی‌های پوشش‌داده‌شده</th><th>تصمیم طراحی کلیدی (و دلیل آن در داده‌های ردیت)</th></tr></thead><tbody>
<tr><td class="c"><span class="ltr">W-01</span></td><td>FR-01، FR-05، FR-20 / REQ-07، REQ-13</td><td>انتخاب هدف و زمان روزانه پیش از هر چیز؛ سه روش ورود برای کاهش اصطکاک (NFR-05: شروع اولین تمرین ≤ ۹۰ ثانیه).</td></tr>
<tr><td class="c"><span class="ltr">W-02</span></td><td>FR-05 / REQ-07</td><td>آزمون تطبیقی با گزینهٔ «نمی‌دانم» بدون جریمه و امکان تعیین دستی سطح؛ جلوگیری از شروع در سطح نامناسب.</td></tr>
<tr><td class="c"><span class="ltr">W-03</span></td><td>FR-06، FR-07، FR-18، FR-20 / REQ-03، REQ-07</td><td>نمایش سطح CEFR و مهارت‌های هر واحد؛ استریک و هدف روزانه در بالای صفحه.</td></tr>
<tr><td class="c"><span class="ltr">W-04</span></td><td>FR-10، FR-12، FR-14، FR-15، FR-27 / REQ-01، REQ-02، REQ-08</td><td>بدون شمارندهٔ قلب/انرژی؛ توضیح قاعده بلافاصله و رایگان؛ خطا خودکار وارد صف SRS می‌شود.</td></tr>
<tr><td class="c"><span class="ltr">W-05</span></td><td>FR-15، FR-16، FR-17 / REQ-08</td><td>مرور فاصله‌دار با نمایش فاصلهٔ بعدی؛ خروجی به Anki چون کاربران برای همین کار از ابزار جانبی استفاده می‌کنند.</td></tr>
<tr><td class="c"><span class="ltr">W-06</span></td><td>FR-24، FR-25 / REQ-05</td><td>بازخورد دقیق روی کلمهٔ مشکل‌دار، پخش آهسته و دکمهٔ «رد کردن» برای محیط‌های عمومی.</td></tr>
<tr><td class="c"><span class="ltr">W-07</span></td><td>FR-18، FR-19، FR-22، FR-23 / REQ-03، REQ-09، REQ-14</td><td>محافظ استریک رایگان با بازیابی خودکار؛ لیگ با یک لمس قابل خاموش‌شدن؛ گروه مطالعه.</td></tr>
<tr><td class="c"><span class="ltr">W-08</span></td><td>FR-03، FR-04، FR-28 / REQ-10، REQ-13</td><td>حریم خصوصی صدا شفاف؛ حذف حساب و دریافت داده؛ تنظیمات دسترس‌پذیری.</td></tr>
<tr><td class="c"><span class="ltr">W-09</span></td><td>FR-32، FR-33 / REQ-09، REQ-13</td><td>گردش کار «پیش‌نویس ← تأیید زبان‌شناس ← انتشار» برای کنترل کیفیت محتوا؛ صف تقلب و تیکت‌ها.</td></tr>
</tbody></table>"""


def sec10() -> str:
    T = [
        ("REQ-04", "G-01", "FR-31", "NFR-01، 02، 03، 09، 11، 13", "همهٔ صفحه‌ها", "US-01"),
        ("REQ-07", "G-02", "FR-05 تا 08", "NFR-12", "W-01، W-02، W-03", "US-02"),
        ("REQ-03", "G-03", "FR-18 تا 20", "NFR-03", "W-03، W-07", "US-03"),
        ("REQ-01", "G-03", "FR-09 تا 11", "—", "W-04", "US-04"),
        ("REQ-08", "G-04", "FR-15 تا 17", "—", "W-05", "US-05"),
        ("REQ-13", "G-01", "FR-01 تا 04", "NFR-06، 07، 08", "W-01، W-08", "US-06"),
        ("REQ-02", "G-02", "FR-12 تا 14", "NFR-12", "W-04", "US-07"),
        ("REQ-09", "G-03†", "FR-21، 22، 33", "NFR-04", "W-07، W-09", "US-09"),
        ("REQ-05", "G-04", "FR-24، 25", "NFR-01، 04، 07", "W-06", "US-08"),
        ("REQ-14", "G-05", "FR-23", "—", "W-07", "US-11"),
        ("REQ-10", "G-05", "FR-28", "NFR-05", "W-08", "US-10"),
        ("REQ-06", "G-04†", "FR-26، 27", "NFR-12", "W-04", "US-12"),
        ("REQ-12", "G-05", "FR-29", "NFR-10", "همهٔ صفحه‌ها (RTL)", "US-13"),
        ("REQ-11", "G-05", "FR-30", "—", "نسخهٔ ۲", "US-14"),
    ]
    rows = ""
    for req, g, fr, nfr, w, us in T:
        r = BY[req]
        rows += (
            f'<tr><td class="c"><span class="id">{req}</span><br><span style="font-size:6.6pt">{SHORT[req]}</span></td>'
            f'<td class="c">{r["mentions"]}</td><td class="c">{r["weighted_score"]:.1f}</td>'
            f'<td class="c">{badge(r["moscow"])}</td><td class="c"><span class="ltr">{g}</span></td>'
            f'<td class="c"><span class="ltr">{fr}</span></td><td class="c"><span class="ltr">{nfr}</span></td>'
            f'<td class="c">{w}</td><td class="c"><span class="ltr">{us}</span></td></tr>'
        )
    chk = [
        ("کامل بودن", "✓", "تمام ۱۴ نیازمندی استخراج‌شده در FR/NFR، وایرفریم و بک‌لاگ پوشش داده شده‌اند."),
        ("سازگاری", "✓", "تعارض بالقوهٔ «تمرین بدون محدودیت (FR-10)» با «درآمدزایی (FR-11)» با قاعدهٔ «پریمیوم = امکانات بیشتر، نه تنبیه کمتر» حل شد."),
        ("آزمون‌پذیری", "✓", "برای هر FR معیار پذیرش و برای هر NFR آستانهٔ عددی تعریف شده است."),
        ("ردیابی‌پذیری", "✓", "REQ ← هدف ← FR/NFR ← وایرفریم ← Story در جدول بالا قابل پیگیری است."),
        ("واقع‌بینی", "!", "مقادیر پیشنهادی (۱۰٬۰۰۰ کاربر هم‌زمان، ۵٪ تبدیل به پریمیوم) باید با کارفرما نهایی شود."),
    ]
    ct = "".join(f'<tr><td><b>{a}</b></td><td class="c"><b>{b}</b></td><td>{c}</td></tr>' for a, b, c in chk)
    return f"""
<h1>۱۰. ماتریس ردیابی</h1>
<p>این ماتریس نشان می‌دهد هیچ نیازمندی «بی‌دلیل» نیست: هر کدام از یک الگوی واقعی در دادهٔ کاربران آمده، به یک هدف وصل است و به FR/NFR، صفحهٔ رابط و داستان کاربری تبدیل شده است.</p>
<table class="compact"><thead><tr><th class="c">نیازمندی</th><th class="c">پست ردیت</th><th class="c">امتیاز</th><th class="c">اولویت</th><th class="c">هدف</th><th class="c">FR</th><th class="c">NFR</th><th class="c">وایرفریم</th><th class="c">Story</th></tr></thead><tbody>{rows}</tbody></table>
<p class="small">† نگاشت اضافه‌شده در این سند (بخش ۴–۳). Story ها (US-01 تا US-14) همان داستان‌های کاربری بک‌لاگ مخزن پروژه‌اند.</p>
{h2('۱۰', '۱', 'چک‌لیست اعتبارسنجی نیازمندی‌ها')}
<table class="keep-together tight"><thead><tr><th style="width:26mm">معیار</th><th class="c" style="width:12mm">وضعیت</th><th>توضیح</th></tr></thead><tbody>{ct}</tbody></table>"""


def sec11() -> str:
    risks = [
        ("دولینگو خودش نقاط ضعف را رفع کند (توضیح پاسخ رایگان، دورهٔ آزمایشی طولانی‌تر)", "زیاد", "متوسط", "مزیت را روی عمق CEFR، پایداری و تجربهٔ بومی فارسی‌زبان بسازیم، نه فقط «بدون قلب»."),
        ("تولید محتوای A1–B1 با تأیید زبان‌شناس زمان‌بر است", "زیاد", "زیاد", "تولید محتوا از اسپرینت ۱؛ ابزار مدرس (FR-32) زودتر ساخته شود؛ الگوهای درس."),
        ("دقت ASR برای تلفظ فارسی‌زبانان کمتر از ۹۲٪ باشد", "متوسط", "متوسط", "محک‌زنی فروشنده در اسپرینت ۱؛ امکان رد تمرین؛ ASR «مهم» است نه «ضروری»."),
        ("درآمدزایی بدون تنبیه درآمد را کم کند", "متوسط", "زیاد", "آزمایش قیمت و ویژگی‌های پریمیوم (مکالمهٔ AI، آفلاین، آمار پیشرفته)؛ پایش تبدیل ≥ ۵٪."),
        ("سوگیری داده‌های ردیت (شاکی‌ها بلندتر صحبت می‌کنند، مخاطب انگلیسی‌زبان)", "متوسط", "متوسط", "مصاحبه با ۱۰ تا ۱۵ زبان‌آموز فارسی‌زبان و بازامتیازدهی پس از پایلوت."),
        ("گسترش دامنهٔ پروژه در ۴ ماه", "زیاد", "زیاد", "انجماد MoSCoW پس از اسپرینت ۲؛ هر تغییر از مسیر بک‌لاگ و مذاکره."),
        ("کیفیت محتوای تولیدشده با هوش مصنوعی", "متوسط", "زیاد", "تأیید زبان‌شناس پیش از انتشار؛ دکمهٔ گزارش خطا (FR-27)؛ معیار خطای < ۱٪."),
    ]
    rt = "".join(f'<tr><td>{a}</td><td class="c">{b}</td><td class="c">{c}</td><td>{d}</td></tr>' for a, b, c, d in risks)
    return f"""
<h1>۱۱. ریسک‌ها و جمع‌بندی</h1>
{h2('۱۱', '۱', 'ریسک‌های اصلی')}
<table class="keep-together"><thead><tr><th>ریسک</th><th class="c" style="width:16mm">احتمال</th><th class="c" style="width:16mm">اثر</th><th>راهکار</th></tr></thead><tbody>{rt}</tbody></table>
{h2('۱۱', '۲', 'جمع‌بندی')}
<p>در این سند، نیازمندی‌های نرم‌افزار آموزش زبان «زبان‌یار» به‌صورت داده‌محور استخراج و مستند شد. از ۱۸۰۰ پست ۴ ماه اخیر <span class="ltr">r/duolingo</span> ۱۴ نیازمندی اصلی به دست آمد و با مدل امتیازدهی وزن‌دار اولویت‌بندی شد. نتیجه این است:</p>
<ul>
<li><b>هستهٔ نسخهٔ اول (ضروری):</b> پایداری و همگام‌سازی، مسیر یادگیری CEFR، استریک منصفانه و تمرین بدون تنبیه.</li>
<li><b>موج دوم (مهم):</b> مرور فاصله‌دار، توضیح گرامر، امنیت و پشتیبانی، تشخیص گفتار، لیگ منصفانه، گروه مطالعه و دسترس‌پذیری.</li>
<li><b>بعداً:</b> مکالمهٔ AI و الفبای غیرلاتین (مطلوب) و حالت آفلاین (نسخهٔ ۲، چون تقاضای واقعی کمی دارد).</li>
<li>دولینگو به‌خاطر عادت‌سازی، درس‌های کوتاه، فریمیوم و آزمایش مداوم موفق است؛ ولی همین فشار درآمدزایی و تغییر سریع، منبع اصلی نارضایتی کاربران است. زبان‌یار می‌تواند با «یادگیری عمیق + تجربهٔ منصفانه + پایداری» جای متفاوتی بگیرد.</li>
</ul>
<p><b>گام‌های بعدی:</b> (۱) نهایی‌سازی وایرفریم با طراح UX؛ (۲) محک‌زنی فروشندهٔ ASR؛ (۳) برآورد دوبارهٔ SPها با Planning Poker؛ (۴) مصاحبه با کاربران فارسی‌زبان برای اعتبارسنجی؛ (۵) آغاز اسپرینت ۱.</p>

<h1>۱۲. منابع و پیوست</h1>
<h2>منابع</h2>
<ol>
<li>اسلایدهای درس تحلیل و طراحی نرم‌افزار (مهندسی نرم‌افزار)، دکتر علی طائی‌زاده — فصل مهندسی نیازمندی‌ها: هدف و S.M.A.R.T.، انواع نیازمندی، فرایند استخراج و تحلیل، QFD، Product Backlog.</li>
<li>مخزن پروژه: <span class="ltr">github.com/ebad84/language-learning-app-requirements</span> (دادهٔ ۱۸۰۰ پست، اسکریپت‌های تحلیل، جدول امتیازدهی و مستندات).</li>
<li>Duolingo Investor Relations: گزارش سه‌ماههٔ اول ۲۰۲۶ (۴ مه ۲۰۲۶)، سه‌ماههٔ سوم ۲۰۲۶ (۳ نوامبر ۲۰۲۶) و سال مالی ۲۰۲۵ — <span class="ltr">investors.duolingo.com</span>.</li>
<li>گزارش‌های خبری مالی دربارهٔ نتایج سه‌ماههٔ سوم ۲۰۲۶ دولینگو (The Motley Fool، ۴ نوامبر ۲۰۲۶؛ Earnings Whispers، ۳ نوامبر ۲۰۲۶) و سه‌ماههٔ اول و دوم ۲۰۲۶ (Zacks، Nasdaq، The Next Web، Yahoo Finance).</li>
<li>I. Sommerville, <i>Software Engineering</i> و <i>Engineering Software Products</i> (مرجع طبقه‌بندی نیازمندی‌ها و اهداف در اسلایدها).</li>
</ol>
<h2>پیوست: یادداشت‌های سازگاری داده</h2>
<div class="note">هنگام آماده‌سازی این سند چند ناسازگاری جزئی در مستندات مخزن پروژه دیده شد و به این شکل حل شد:
<ul style="margin-bottom:0;margin-top:1.5mm">
<li>اولویت REQ-09، REQ-10 و REQ-14 در سند Backlog «اختیاری» و در جدول امتیازدهی «مطلوب/مهم» (Should) آمده است. این سند از <b>جدول امتیازدهی</b> (که فرمول آن قابل بازتولید است) پیروی می‌کند.</li>
<li>تعداد پست‌های مرتبط در README مخزن ۱۲۳۶ و در خروجی تحلیل ۱۲۲۹ است؛ در اینجا ۱۲۲۹ (خروجی تحلیل نهایی) استفاده شد.</li>
<li>REQ-06 و REQ-09 در جدول اهداف مخزن به هیچ هدفی وصل نبودند؛ در بخش ۴–۳ به G-04 و G-03 نگاشت شدند.</li>
</ul></div>"""
