#!/usr/bin/env python3
"""
Generate a publication-grade Persian A4 PDF Report (`ZabanYar_Requirements_Report.pdf`)
matching the clean emerald-and-gold academic styling of the reference course report,
complete with:
  - Cover Page & Table of Contents
  - Chapter 1: System Overview, Stakeholders & Assumptions
  - Chapter 2: Duolingo Strategic Case Study (Success Factors & Failure/Churn Drivers from 1,800 r/duolingo posts)
  - Chapter 3: Requirements Taxonomy Tree (SVG) + Goal-to-Requirement Traceability Graph (SVG)
  - Chapter 4: Complete FR-01..25, TC-01..10, QS-01..10, PR-01..05, SR-01..05, DR-01..08 & Weighted Scoring Matrix
  - Chapter 5: 5 Clean Architectural Wireframes (Mobile + Web Panel) with FR/NFR annotations
  - Chapter 6: Rationale, Stakeholder Traceability & Conclusion

Renders via headless Chromium so RTL Persian typography (Vazirmatn) and SVGs are razor-sharp.
"""

from __future__ import annotations

import html
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANALYZED_JSON = ROOT / "requirements_pipeline" / "data" / "analyzed_requirements.json"
OUT_DOCS_PDF = ROOT / "docs" / "ZabanYar_Requirements_Report.pdf"
OUT_PUBLIC_PDF = ROOT / "public" / "ZabanYar_Requirements_Report.pdf"


def build_html(analyzed: dict) -> str:
    reqs = analyzed["requirements"]
    meta = analyzed["metadata"]
    summary = analyzed["summary"]

    scoring_rows = "\n".join(
        f"""
        <tr>
          <td class="num bold">{r['rank']}</td>
          <td class="mono nowrap">{r['req_id']}</td>
          <td>{html.escape(r['title_fa'])}</td>
          <td class="center">{html.escape(r['category_fa'])}</td>
          <td class="num">{r['mentions']}</td>
          <td class="num">{r['scores']['reddit_demand']}</td>
          <td class="num">{r['scores']['pain_severity']}</td>
          <td class="num">{r['scores']['educational_value']}</td>
          <td class="num">{r['scores']['feasibility']}</td>
          <td class="num bold accent">{r['scores']['weighted_score']}</td>
          <td class="center prio-{r['urd_priority']['tier_en'].lower().replace(' ', '-')}">{html.escape(r['urd_priority']['tier_fa'])}</td>
        </tr>
        """
        for r in reqs
    )

    fr_data = [
        ("FR-01", "حساب کاربری", "کاربر باید بتواند با ایمیل، شماره موبایل یا حساب گوگل ثبت‌نام کند.", "ذخیره پیشرفت چنددستگاهی", "ضروری"),
        ("FR-02", "حساب کاربری", "کاربر باید بتواند وارد و خارج شود، ورود دومرحله‌ای فعال کند و گذرواژه را بازیابی نماید.", "امنیت حساب (REQ-13 · ۱۱۲ پست)", "ضروری"),
        ("FR-03", "حساب کاربری", "کاربر باید بتواند زبان مقصد، هدف یادگیری (سفر، کار، آزمون) و زمان مطالعه روزانه را تنظیم کند.", "شخصی‌سازی مسیر یادگیری", "مهم"),
        ("FR-04", "مسیر CEFR", "سیستم باید در اولین ورود آزمون تعیین سطح تطبیقی مطابق CEFR (A1 تا C1) ارائه دهد.", "رفع سطح نامناسب (REQ-07 · ۳۹۶ پست)", "ضروری"),
        ("FR-05", "مسیر CEFR", "سیستم باید مسیر یادگیری شخصی پیشنهاد داده و بر اساس عملکرد کاربر به‌روزرسانی کند.", "کاهش ریزش و یادگیری مؤثر", "مهم"),
        ("FR-06", "مسیر CEFR", "درس‌ها در قالب واحدهای ساختارمند (واژگان، گرامر، شنیداری، گفتاری، خواندن، نوشتن) نمایش داده شوند.", "پوشش متوازن هر ۴ مهارت", "ضروری"),
        ("FR-07", "تمرین و گرامر", "ارائه انواع تمرین (چندگزینه‌ای، جای‌خالی، تطبیق، مرتب‌سازی، تایپ آزاد و دیکته شنیداری).", "تنوع و حذف اجبار بانک کلمات", "ضروری"),
        ("FR-08", "تمرین و گرامر", "پس از هر پاسخ، بازخورد فوری همراه با توضیح شفاف قاعده گرامری نمایش داده شود.", "رفع نقص دولینگو (REQ-02 · ۸۸ پست)", "ضروری"),
        ("FR-09", "تمرین و گرامر", "کاربر جمله‌ای را بخواند و سیستم تلفظ او را ارزیابی کرده و امتیاز و نکته اصلاحی بدهد.", "تقویت گفتاری ASR (REQ-05 · ۹۲ پست)", "مهم"),
        ("FR-10", "تمرین و گرامر", "کاربر نسخه رایگان بدون قفل تنبیهی قلب یا انرژی بتواند پس از خطا تمرین را ادامه دهد.", "رفع تنبیه خطا (REQ-01 · ۲۲۱ پست)", "ضروری"),
        ("FR-11", "تمرین و گرامر", "ارائه آزمون جامع پایان هر واحد CEFR همراه با کارنامه نقاط قوت و ضعف.", "سنجش واقعی پیشرفت زبانی", "مهم"),
        ("FR-12", "واژگان و SRS", "ورود خودکار واژگان جدید و اشتباهات به فلش‌کارت با الگوریتم تکرار فاصله‌دار (SRS).", "تثبیت بلندمدت حافظه (REQ-08)", "ضروری"),
        ("FR-13", "واژگان و SRS", "افزودن واژه‌ها به فهرست شخصی و جست‌وجو در فرهنگ لغت داخلی همراه با تلفظ بومی.", "یادگیری متناسب با نیاز کاربر", "مهم"),
        ("FR-14", "انگیزش سالم", "نمایش داشبورد پیشرفت (سطح CEFR، تعداد واژگان، زمان مطالعه و دقت پاسخ‌ها).", "آگاهی و انگیزه مستمر", "مهم"),
        ("FR-15", "انگیزش سالم", "ثبت هدف روزانه و استریک همراه با روز استراحت منصفانه و محاسبه منطقه زمانی واقعی.", "کاهش اضطراب استریک (REQ-03)", "مهم"),
        ("FR-16", "انگیزش سالم", "ارائه امتیاز، مدال، گروه مطالعه و لیگ با امکان خاموش کردن یک‌کلیک رقابت لیگ.", "رفع فرسودگی لیگ (REQ-09)", "مطلوب"),
        ("FR-17", "انگیزش سالم", "ارسال اعلان یادآوری روزانه با امکان تنظیم ساعت، لحن یا غیرفعال‌سازی کامل.", "تداوم مطالعه بدون مزاحمت", "مهم"),
        ("FR-18", "آفلاین", "دانلود بسته‌های درسی (با فایل صوتی) برای مطالعه بدون اینترنت و همگام‌سازی بعدی.", "اینترنت ناپایدار و سفر (REQ-11)", "مطلوب"),
        ("FR-19", "اشتراک و پرداخت", "طرح رایگان کامل بدون قفل خطا در کنار طرح پریمیوم ارزش‌افزوده (مکالمه AI، آفلاین).", "مدل درآمدی اخلاقی و پایدار", "مهم"),
        ("FR-20", "اشتراک و پرداخت", "خرید، تمدید و لغو یک‌کلیک اشتراک از طریق درگاه پرداخت امن.", "شفافیت مالی و اعتماد کاربر", "مهم"),
        ("FR-21", "پنل مدرس/مدیر", "ایجاد، ویرایش و انتشار درس، راهنمای گرامری و فایل صوتی توسط مدرس در پنل وب.", "به‌روزرسانی بدون آپدیت اپ", "ضروری"),
        ("FR-22", "پنل مدرس/مدیر", "مدیریت کاربران، اشتراک‌ها، تیکت‌های پشتیبانی و گزارش‌های پایداری توسط مدیر.", "پایش محصول و پاسخگویی سریع", "مهم"),
        ("FR-23", "پنل مدرس/مدیر", "گزارش خطای محتوا توسط کاربر و صف تایید زبان‌شناختی برای محتوای کمکی هوش مصنوعی.", "کنترل کیفیت محتوا (REQ-06)", "مهم"),
        ("FR-24", "مکالمه هوشمند", "تمرین مکالمه تعاملی سناریومحور با تصحیح آنی گرامر و واژگان.", "تقویت مکالمه کاربردی", "مطلوب"),
        ("FR-25", "تنظیمات", "تغییر زبان رابط (فارسی/انگلیسی)، حالت تاریک، اندازه متن، سرعت صوت و تایپ آزاد.", "دسترس‌پذیری و RTL (REQ-10/12)", "مطلوب"),
    ]

    fr_rows = "\n".join(
        f"""
        <tr>
          <td class="mono id-col">{fid}</td>
          <td class="nowrap">{mod}</td>
          <td>{req}</td>
          <td>{src}</td>
          <td class="center prio-moscow-{prio}">{prio}</td>
        </tr>
        """
        for fid, mod, req, src, prio in fr_data
    )

    tc_data = [
        ("TC-01", "اجرا روی Android 8+ و iOS 15+ (ترجیحاً فناوری چندسکویی مانند Flutter / React Native).", "پوشش حداکثری کاربران با هزینه و زمان کمتر"),
        ("TC-02", "اجرای پنل مدیریت و تولید محتوا روی مرورگرهای Chrome، Edge، Firefox و Safari.", "کار مدرسان و مدیران روی رایانه بدون نصب برنامه"),
        ("TC-03", "ارتباط کلاینت و سرور از طریق REST API روی HTTPS (TLS 1.3) با قالب JSON.", "استاندارد رایج، ایمن و مناسب موبایل و وب"),
        ("TC-04", "نگهداری داده‌های رابطه‌ای در PostgreSQL و فایل‌های صوتی در Object Storage + CDN.", "روابط پیچیده آموزشی و پخش سریع صوت"),
        ("TC-05", "استفاده از سرویس تشخیص گفتار (ASR) استاندارد همراه با دریافت مجوز شفاف میکروفون.", "ساخت موتور ASR از صفر در ۴ ماه عملی نیست"),
        ("TC-06", "ارسال اعلان‌ها از طریق FCM در اندروید و APNs در iOS.", "تنها سازوکار رسمی و کم‌مصرف اعلان در موبایل"),
        ("TC-07", "ذخیره کش تمرین و بسته‌های آفلاین در پایگاه‌داده محلی روی دستگاه (SQLite).", "حفظ پیشرفت در قطعی اینترنت و حالت آفلاین"),
        ("TC-08", "انجام پرداخت از درگاه معتبر بدون ذخیره اطلاعات کارت و منطبق با قوانین فروشگاه‌ها.", "الزام قانونی و شرط پذیرش در مارکت‌ها"),
        ("TC-09", "ذخیره تمام متون با UTF-8 و پشتیبانی کامل نمایش دوجهته (RTL و LTR).", "ترکیب فارسی و انگلیسی بدون به‌هم‌ریختگی"),
        ("TC-10", "مدیریت کد در مخزن Git همراه با تست خودکار یکپارچه (CI) پیش از انتشار.", "پیشگیری از باگ‌های رگرسیونی مانند دولینگو"),
    ]
    tc_rows = "\n".join(
        f"<tr><td class='mono id-col'>{i}</td><td>{d}</td><td>{r}</td></tr>"
        for i, d, r in tc_data
    )

    qs_data = [
        ("QS-01", "کارایی", "بارگذاری درس ≤ ۲ ثانیه روی 4G؛ بازخورد تمرین ≤ ۱ ثانیه؛ ارزیابی تلفظ ≤ ۳ ثانیه.", "کندی باعث ترک جلسات کوتاه یادگیری می‌شود."),
        ("QS-02", "دسترس‌پذیری", "آپتایم ماهانه ≥ ۹۹.۵٪ و نرخ کرش اپلیکیشن < ۰.۲٪.", "قطعی سرویس منجر به از دست رفتن استریک و حذف اپ می‌شود."),
        ("QS-03", "مقیاس‌پذیری", "پشتیبانی ۱۰٬۰۰۰ کاربر همزمان در نسخه ۱ و رشد ۱۰ برابری بدون بازنویسی معماری.", "کمپین‌ها می‌توانند ترافیک ناگهانی ایجاد کنند."),
        ("QS-04", "امنیت", "هش Argon2id/bcrypt، ارتباطات TLS 1.3، نشست با توکن دارای انقضا و 2FA.", "نشت اطلاعات حساب اعتبار محصول را نابود می‌کند."),
        ("QS-05", "حریم خصوصی", "حذف فوری صدا پس از ارزیابی تلفظ؛ امکان حذف کامل حساب و خروجی داده.", "شفافیت صوتی شرط اعتماد و پذیرش قانونی است."),
        ("QS-06", "قابلیت اطمینان", "ذخیره تراکنشی پیشرفت پس از هر تمرین و پشتیبان‌گیری روزانه پایگاه‌داده.", "از دست رفتن پیشرفت شکایت شماره ۱ کاربران r/duolingo بود."),
        ("QS-07", "قابلیت استفاده", "شروع اولین تمرین زیر ۹۰ ثانیه بدون راهنما؛ کنتراست مطابق WCAG 2.1 AA.", "کاربر تازه‌کار پیش از اولین درس منصرف نشود."),
        ("QS-08", "دقت الگوریتمی", "دقت تشخیص گفتار ASR ≥ ۹۲٪ و نرخ خطای محتوای بازبینی‌شده < ۱٪.", "رد نادرست تلفظ یا ترجمه غلط اعتماد علمی را می‌شکند."),
        ("QS-09", "مصرف منابع", "حجم اولیه اپ ≤ ۸۰ مگابایت؛ اجرای روان روی گوشی با ۳ گیگابایت RAM.", "بخش بزرگی از کاربران گوشی میان‌رده دارند."),
        ("QS-10", "قابلیت نگهداری", "معماری ماژولار، پوشش تست خودکار ≥ ۷۰٪ و افزودن زبان جدید بدون تغییر هسته.", "توسعه سریع زبان‌ها بدون ایجاد باگ زنجیره‌ای."),
    ]
    qs_rows = "\n".join(
        f"<tr><td class='mono id-col'>{i}</td><td class='bold nowrap'>{a}</td><td>{m}</td><td>{c}</td></tr>"
        for i, a, m, c in qs_data
    )

    pr_rows = "\n".join(
        f"<tr><td class='mono id-col'>{i}</td><td>{d}</td><td>{r}</td></tr>"
        for i, d, r in [
            ("PR-01", "نسخه اولیه (MVP) شامل نیازهای ضروری ظرف ۴ ماه (۱۶ هفته) تحویل شود.", "محدودیت زمانی کارفرما و ارزیابی پایلوت"),
            ("PR-02", "پروژه با تیمی ۵ نفره (۲ موبایل/وب، ۱ بک‌اند، ۱ UI/UX، ۱ مدرس زبان) اجرا شود.", "محدودیت منابع انسانی تیم"),
            ("PR-03", "توسعه به روش چابک (Scrum) در ۸ اسپرینت دوهفته‌ای انجام شود.", "دریافت بازخورد زودهنگام و کنترل ریسک"),
            ("PR-04", "پیش از انتشار، محتوای کامل و بازبینی‌شده حداقل سطوح A1 و A2 آماده باشد.", "بدون محتوای دقیق، محصول ارزشی ندارد"),
            ("PR-05", "مستندات ریکوایرمنت، جدول امتیازدهی، وایرفریم‌ها و راهنمای کاربر تحویل شود.", "نگهداری، آموزش و ارزیابی درسی"),
        ]
    )

    sr_rows = "\n".join(
        f"<tr><td class='mono id-col'>{i}</td><td>{s}</td><td class='mono ltr'>{m}</td></tr>"
        for i, s, m in [
            ("SR-01", "کاربر بتواند تلفظ گفتاری خود را بسنجد و نکته اصلاحی دریافت کند.", "FR-09, TC-05, QS-01, QS-05, QS-08, DR-02"),
            ("SR-02", "کاربر بتواند بدون قفل انرژی و با راهنمای گرامری فوری درس بخواند.", "FR-07, FR-08, FR-10, FR-12, QS-01, QS-06"),
            ("SR-03", "کاربر بتواند بدون اینترنت درس بخواند و بعداً همگام کند.", "FR-18, TC-07, QS-06, QS-09, DR-01, DR-05"),
            ("SR-04", "کاربر بتواند اشتراک ارزش‌افزوده را امن خریداری یا لغو کند.", "FR-19, FR-20, TC-08, QS-04, DR-04"),
            ("SR-05", "کاربر هر روز با استریک منصفانه و بدون تقلب لیگ یادآوری شود.", "FR-15, FR-16, FR-17, TC-06, DR-03, DR-08"),
        ]
    )

    dr_rows = "\n".join(
        f"<tr><td class='mono id-col'>{i}</td><td>{d}</td><td class='mono ltr'>{f}</td></tr>"
        for i, d, f in [
            ("DR-01", "حل تعارض همگام‌سازی داده‌های آفلاین و آنلاین بدون از دست رفتن امتیاز.", "FR-18, QS-06"),
            ("DR-02", "در صورت رد مجوز میکروفون، نمایش پیام راهنما و جایگزینی بدون خطای تمرین گفتاری.", "FR-09, TC-05"),
            ("DR-03", "محاسبه استریک دقیقاً بر اساس منطقه زمانی محلی کاربر (IANA Timezone).", "FR-15 (REQ-03)"),
            ("DR-04", "بررسی وضعیت اشتراک در هر نشست و ارائه مهلت شفاف پیش از انقضا.", "FR-19, FR-20"),
            ("DR-05", "نسخه‌بندی درس‌ها برای به‌روزرسانی خودکار بسته‌های دانلودشده پس از ویرایش مدرس.", "FR-18, FR-21"),
            ("DR-06", "ثبت گزارش ممیزی (Audit Log) برای تمام تغییرات مدرسان و مدیران.", "FR-21, FR-22"),
            ("DR-07", "امکان حذف کامل حساب و دریافت خروجی ساختاریافته (JSON/CSV) از داده‌های کاربر.", "FR-01, QS-05"),
            ("DR-08", "فیلتر خودکار ربات‌ها و الگوهای XP Farming در لیگ‌های رقابتی.", "FR-16 (REQ-09)"),
        ]
    )

    return f"""<!doctype html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8" />
<title>تحلیل جامع ریکوایرمنت‌های نرم‌افزار آموزش زبان «زبان‌یار»</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=Vazirmatn:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
  @page {{
    size: A4;
    margin: 18mm 15mm 18mm 15mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: 'Vazirmatn', sans-serif;
    color: #1E293B;
    font-size: 9.8pt;
    line-height: 1.7;
    margin: 0;
    background: #FFFFFF;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .page-break {{ page-break-before: always; break-before: page; }}
  .avoid-break {{ page-break-inside: avoid; break-inside: avoid; }}

  /* Cover */
  .cover {{
    min-height: 245mm;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 12mm 8mm;
    border-top: 4px solid #D97706;
    border-bottom: 4px solid #115E59;
  }}
  .cover-title {{
    text-align: center;
    font-size: 24pt;
    font-weight: 800;
    color: #115E59;
    margin: 0 0 8px 0;
  }}
  .cover-sub {{
    text-align: center;
    font-size: 11.5pt;
    color: #475569;
    margin: 0 0 28px 0;
  }}
  .cover-meta {{
    margin: 0 auto 32px auto;
    padding: 12px 20px;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    background: #F8FAFC;
    font-size: 9.5pt;
    color: #334155;
    width: 85%;
    text-align: center;
  }}
  .toc {{
    width: 85%;
    margin: 0 auto;
    border-top: 2px solid #D97706;
    padding-top: 14px;
  }}
  .toc h2 {{
    font-size: 12.5pt;
    color: #115E59;
    margin: 0 0 10px 0;
    border: none;
  }}
  .toc ol {{
    margin: 0;
    padding-right: 18px;
    line-height: 2;
    font-size: 10.5pt;
  }}

  /* Headings matching reference PDF emerald + gold rule */
  h1 {{
    font-size: 15pt;
    font-weight: 800;
    color: #115E59;
    border-bottom: 2px solid #D97706;
    padding-bottom: 5px;
    margin: 0 0 12px 0;
  }}
  h2 {{
    font-size: 11.5pt;
    font-weight: 700;
    color: #0F766E;
    margin: 16px 0 8px 0;
  }}
  h3 {{
    font-size: 10pt;
    font-weight: 700;
    color: #92400E;
    border-right: 3px solid #D97706;
    padding-right: 8px;
    margin: 12px 0 6px 0;
  }}
  p {{ margin: 0 0 8px 0; text-align: justify; }}

  /* Tables matching reference PDF */
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 14px 0;
    font-size: 8.6pt;
    line-height: 1.55;
  }}
  th {{
    background: #115E59;
    color: #FFFFFF;
    font-weight: 700;
    padding: 6px 7px;
    border: 1px solid #0F766E;
    text-align: right;
  }}
  td {{
    padding: 5.5px 7px;
    border: 1px solid #CBD5E1;
    vertical-align: top;
  }}
  tbody tr:nth-child(even) {{ background: #F8FAFC; }}
  .id-col {{
    background: #FEF3C7 !important;
    font-weight: 700;
    color: #0F172A;
    text-align: center;
    white-space: nowrap;
  }}
  .mono {{ font-family: 'IBM Plex Mono', monospace; font-size: 8.2pt; }}
  .ltr {{ direction: ltr; text-align: left; }}
  .num {{ font-family: 'IBM Plex Mono', monospace; text-align: center; font-variant-numeric: tabular-nums; }}
  .center {{ text-align: center; }}
  .bold {{ font-weight: 700; }}
  .nowrap {{ white-space: nowrap; }}
  .accent {{ color: #115E59; }}

  .prio-moscow-ضروری {{ background: #115E59 !important; color: #FFFFFF; font-weight: 700; }}
  .prio-moscow-مهم {{ background: #FEF3C7 !important; color: #78350F; font-weight: 700; }}
  .prio-moscow-مطلوب {{ background: #E2E8F0 !important; color: #334155; font-weight: 600; }}

  .prio-mandatory {{ color: #B91C1C; font-weight: 700; }}
  .prio-desirable {{ color: #B45309; font-weight: 700; }}
  .prio-optional {{ color: #0F766E; font-weight: 700; }}
  .prio-future-enhancement {{ color: #64748B; font-weight: 600; }}

  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin: 8px 0 12px 0; }}
  .box {{
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 10px 12px;
    background: #FFFFFF;
  }}
  .box-green {{ border-top: 3px solid #115E59; background: #F0FDFA; }}
  .box-red {{ border-top: 3px solid #B91C1C; background: #FEF2F2; }}
  .box ul {{ margin: 4px 0 0 0; padding-right: 16px; font-size: 8.7pt; }}
  .box li {{ margin-bottom: 5px; }}

  .kpi-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin: 10px 0 14px 0; }}
  .kpi {{
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 8px;
    text-align: center;
    background: #F8FAFC;
  }}
  .kpi .v {{ font-family: 'IBM Plex Mono', monospace; font-size: 13pt; font-weight: 700; color: #115E59; }}
  .kpi .l {{ font-size: 7.8pt; color: #475569; margin-top: 2px; }}

  /* Wireframe cards for print */
  .wf-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; margin-top: 10px; }}
  .wf-card {{
    border: 1.5px solid #334155;
    border-radius: 12px;
    padding: 10px;
    background: #FFFFFF;
    page-break-inside: avoid;
  }}
  .wf-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    border-bottom: 1px dashed #94A3B8;
    padding-bottom: 5px;
    margin-bottom: 8px;
    font-size: 8.3pt;
    font-weight: 700;
    color: #115E59;
  }}
  .wf-tag {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 7pt;
    background: #CCFBF1;
    color: #115E59;
    padding: 1px 5px;
    border-radius: 4px;
    white-space: nowrap;
    flex-shrink: 0;
  }}
  .wf-row {{
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 5px 7px;
    margin-bottom: 5px;
    font-size: 8pt;
    background: #F8FAFC;
  }}
  .wf-btn {{
    background: #115E59;
    color: #FFFFFF;
    text-align: center;
    border-radius: 6px;
    padding: 5px;
    font-size: 8pt;
    font-weight: 700;
    margin-top: 6px;
  }}
  .svg-wrap {{
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 8px;
    background: #FFFFFF;
    margin: 8px 0 12px 0;
  }}
  .caption {{
    text-align: center;
    font-size: 8.5pt;
    color: #475569;
    margin-top: 4px;
    font-weight: 600;
  }}
</style>
</head>
<body>

<!-- COVER PAGE -->
<section class="cover">
  <div class="cover-title">تحلیل ریکوایرمنت‌های نرم‌افزار آموزش زبان «زبان‌یار»</div>
  <div class="cover-sub">مبتنی بر تحلیل داده‌محور ۱۸۰۰ پست ۴ ماه اخیر انجمن r/duolingo، چارچوب S.M.A.R.T.، مدل امتیازدهی URD، گراف اهداف و وایرفریم‌ها</div>
  <div class="cover-meta">
    <strong>درس تحلیل و طراحی / مهندسی نرم‌افزار</strong><br/>
    بازه داده‌های استخراج‌شده از Reddit: <span class="mono">{meta['window_start_utc'][:10]}</span> تا <span class="mono">{meta['window_end_utc'][:10]}</span> ({summary['total_posts_analyzed']} پست یکتا)<br/>
    مخزن گیت‌هاب: <span class="mono">github.com/ebad84/language-learning-app-requirements</span>
  </div>
  <div class="toc">
    <h2>فهرست مطالب</h2>
    <ol>
      <li>معرفی سیستم (هدف، دامنه، استفاده‌کنندگان و فرض‌ها)</li>
      <li>تحلیل راهبردی دولینگو: علل موفقیت، علل ریزش/شکست و درس‌آموخته‌ها</li>
      <li>دسته‌بندی ریکوایرمنت‌ها (شکل ۱) و گراف اهداف ← نیازمندی‌ها (شکل ۲)</li>
      <li>استخراج جامع ریکوایرمنت‌ها (عملکردی، فناوری، کیفیت سرویس، پروژه، سیستم، مشتق‌شده و جدول امتیازدهی)</li>
      <li>وایرفریم‌های کلیدی اپلیکیشن موبایل و پنل وب مدرس/مدیر</li>
      <li>توجیه انتخاب ریکوایرمنت‌ها، جدول ردیابی ذینفعان و جمع‌بندی</li>
    </ol>
  </div>
</section>

<!-- CHAPTER 1: SYSTEM OVERVIEW -->
<section class="page-break">
  <h1>۱. معرفی سیستم</h1>
  <h2>۱-۱. هدف و دامنه</h2>
  <p>
    سیستم مورد بررسی یک <strong>نرم‌افزار آموزش زبان با نام «زبان‌یار»</strong> است که به زبان‌آموزان کمک می‌کند در جلسات کوتاه و هدفمند روزانه، مطابق استاندارد بین‌المللی <strong>CEFR</strong> (سطوح A1 تا B2)، هر چهار مهارت زبانی (شنیداری، گفتاری، خواندن و نوشتن) را به‌صورت عمیق بیاموزند. نرم‌افزار شامل یک <strong>اپلیکیشن موبایل</strong> (و نسخه وب واکنش‌گرا) برای زبان‌آموزان، یک <strong>پنل وب</strong> برای مدرسان و مدیران، یک <strong>سرور مرکزی</strong> برای مدیریت کاربران، پیشرفت و الگوریتم مرور فاصله‌دار (SRS) و اتصال امن به سرویس‌های خارجی (تشخیص گفتار ASR، درگاه پرداخت و اعلان) است.
  </p>

  <h2>۱-۲. استفاده‌کنندگان (ذینفعان)</h2>
  <table>
    <thead>
      <tr>
        <th style="width: 24%;">ذینفع</th>
        <th style="width: 30%;">نقش</th>
        <th>انتظار اصلی</th>
      </tr>
    </thead>
    <tbody>
      <tr><td class="id-col">زبان‌آموز</td><td>کاربر نهایی اپلیکیشن موبایل و وب</td><td>یادگیری واقعی CEFR، تمرین بدون قفل تنبیهی، توضیح شفاف گرامر و حفظ انگیزه</td></tr>
      <tr><td class="id-col">مدرس / تولیدکننده محتوا</td><td>تولید، بازبینی زبان‌شناختی و به‌روزرسانی درس‌ها</td><td>ابزار وب ساده برای انتشار درس، افزودن راهنمای گرامری و اصلاح خطاها</td></tr>
      <tr><td class="id-col">مدیر سیستم و پشتیبانی</td><td>پایش کاربران، اشتراک‌ها، تیکت‌ها و ضدتقلب لیگ</td><td>گزارش‌های دقیق، Audit Log، سیستم پایدار و ابزار فیلتر ربات‌های XP</td></tr>
      <tr><td class="id-col">کارفرما / مالک محصول</td><td>تأمین‌کننده بودجه و تصمیم‌گیر محدوده MVP</td><td>تحویل به‌موقع (۴ ماه)، ماندگاری بالای کاربران و درآمدزایی اخلاقی</td></tr>
      <tr><td class="id-col">سرویس‌های خارجی</td><td>تشخیص گفتار (ASR)، درگاه پرداخت، اعلان</td><td>استفاده استاندارد و امن از رابط‌های API و رعایت قوانین فروشگاه‌ها</td></tr>
    </tbody>
  </table>

  <h2>۱-۳. فرض‌ها</h2>
  <ul>
    <li>مخاطبان اصلی نسخه اول، زبان‌آموزان فارسی‌زبان هستند و زبان مقصد اولیه انگلیسی (A1 تا B2) با معماری آماده گسترش به زبان‌های غیرلاتین است.</li>
    <li>اپلیکیشن زبان‌آموز در درجه اول روی Android و iOS (همراه نسخه وب واکنش‌گرا) و پنل مدرس/مدیر در مرورگر اجرا می‌شود.</li>
    <li>تمامی آستانه‌های کیفی (زمان پاسخ ≤ ۲ ثانیه، آپتایم ≥ ۹۹.۵٪، دقت ASR ≥ ۹۲٪) قابل آزمون و مبنای پذیرش نهایی هستند.</li>
  </ul>
</section>

<!-- CHAPTER 2: DUOLINGO CASE STUDY -->
<section class="page-break">
  <h1>۲. تحلیل راهبردی دولینگو: علل موفقیت و علل شکست/ریزش</h1>
  <p>
    برای استخراج داده‌محور نیازمندی‌ها، تعداد <strong>{summary['total_posts_analyzed']} پست یکتا از ۴ ماه اخیر انجمن r/duolingo</strong> استخراج و تحلیل شد ({summary['posts_matched_to_requirements']} پست مرتبط با نیازمندی‌ها و {summary['total_pain_posts']} پست حاوی شکایت یا باگ).
  </p>
  <div class="kpi-row">
    <div class="kpi"><div class="v">{summary['total_posts_analyzed']}</div><div class="l">پست استخراج‌شده (۴ ماه)</div></div>
    <div class="kpi"><div class="v">{summary['match_coverage_pct']}%</div><div class="l">پوشش ۱۴ نیازمندی</div></div>
    <div class="kpi"><div class="v">388</div><div class="l">پست باگ و ناپایداری (رتبه ۱)</div></div>
    <div class="kpi"><div class="v">396</div><div class="l">پست ضعف عمق CEFR (رتبه ۲)</div></div>
  </div>

  <div class="grid-2 avoid-break">
    <div class="box box-green">
      <h2 style="margin-top:0; color:#115E59;">علل موفقیت دولینگو (نقاط قوت قابل حفظ)</h2>
      <ul>
        <li><strong>یادگیری خرد (Micro-learning):</strong> درس‌های کوتاه ۳ تا ۵ دقیقه‌ای که شروع مطالعه روزانه را بی‌زحمت می‌کند.</li>
        <li><strong>ورود بدون اصطکاک:</strong> شروع اولین تمرین زیر ۳ دقیقه بدون فرم‌های پیچیده.</li>
        <li><strong>عادت‌سازی با استریک (Habit Loop):</strong> زنجیره مطالعه روزانه و حس پیشرفت لحظه‌ای عامل اصلی بازگشت کاربر است.</li>
        <li><strong>فریمیوم و چندسکویی:</strong> حضور همزمان موبایل و وب و دسترسی رایگان اولیه باعث رشد ویروسی شد.</li>
      </ul>
    </div>
    <div class="box box-red">
      <h2 style="margin-top:0; color:#991B1B;">علل ریزش و شکست آموزشی دولینگو (شواهد ردیت)</h2>
      <ul>
        <li><strong>ناپایداری و باگ UI (۳۸۸ پست · ۱۰۰٪ نارضایتی):</strong> فریز شدن درس، پرش صفحه و از دست رفتن XP.</li>
        <li><strong>سطحی بودن آموزش (۳۹۶ پست · ۴۲۱۳ کامنت):</strong> تکرار جملات غیرکاربردی و ناتوانی در مکالمه واقعی B1–B2.</li>
        <li><strong>مدل تنبیهی قلب/انرژی (۲۲۱ پست):</strong> قفل شدن تمرین هنگام خطا و پولی کردن توضیح اشتباهات در Max.</li>
        <li><strong>اضطراب استریک و ربات‌های لیگ (۴۲۳ پست):</strong> افزایش ناگهانی قیمت Streak Freeze و تقلب XP Farming.</li>
        <li><strong>نبود توضیح گرامر و ضعف محتوای AI (۲۰۹ پست):</strong> ترجمه‌های ماشینی غیرطبیعی بدون بازبینی متخصص زبان.</li>
      </ul>
    </div>
  </div>
</section>

<!-- CHAPTER 3: TAXONOMY + GOAL-REQUIREMENT GRAPH -->
<section class="page-break">
  <h1>۳. دسته‌بندی ریکوایرمنت‌ها و گراف اهداف ← نیازمندی‌ها</h1>
  <p>مطابق سرفصل مهندسی نیازمندی‌ها، ریکوایرمنت‌های «زبان‌یار» از چهار زاویه موضوع، ماهیت، سطح و منشأ طبقه‌بندی شده و در گراف زیر مستقیماً به اهداف S.M.A.R.T. متصل شده‌اند.</p>

  <div class="svg-wrap avoid-break">
    <svg viewBox="0 0 920 260" style="width:100%; height:auto;">
      <rect x="305" y="8" width="310" height="38" rx="8" fill="#115E59" />
      <text x="460" y="32" text-anchor="middle" fill="#FFFFFF" font-size="13.5" font-weight="700" font-family="Vazirmatn">ریکوایرمنت‌های نرم‌افزار آموزش زبان (زبان‌یار)</text>
      <path d="M 460 46 L 460 68 M 120 68 L 800 68 M 120 68 L 120 86 M 345 68 L 345 86 M 575 68 L 575 86 M 800 68 L 800 86" stroke="#64748B" stroke-width="1.5" fill="none" />

      <rect x="700" y="86" width="200" height="32" rx="6" fill="#FEF3C7" stroke="#D97706" />
      <text x="800" y="107" text-anchor="middle" fill="#78350F" font-size="11.5" font-weight="700">۱. بر اساس موضوع</text>
      <rect x="700" y="128" width="200" height="40" rx="6" fill="#ECFDF5" stroke="#0F766E" />
      <text x="800" y="146" text-anchor="middle" font-size="11" font-weight="700">ریکوایرمنت محصول (Product)</text>
      <text x="800" y="161" text-anchor="middle" fill="#475569" font-size="9.5">ویژگی‌ها و رفتار نرم‌افزار</text>
      <rect x="700" y="176" width="200" height="40" rx="6" fill="#ECFDF5" stroke="#0F766E" />
      <text x="800" y="194" text-anchor="middle" font-size="11" font-weight="700">ریکوایرمنت پروژه (PR)</text>
      <text x="800" y="209" text-anchor="middle" fill="#475569" font-size="9.5">زمان، تیم، فرایند Scrum</text>

      <rect x="475" y="86" width="200" height="32" rx="6" fill="#FEF3C7" stroke="#D97706" />
      <text x="575" y="107" text-anchor="middle" fill="#78350F" font-size="11.5" font-weight="700">۲. بر اساس ماهیت</text>
      <rect x="475" y="128" width="200" height="40" rx="6" fill="#ECFDF5" stroke="#0F766E" />
      <text x="575" y="146" text-anchor="middle" font-size="11" font-weight="700">عملکردی (FR-01..25)</text>
      <text x="575" y="161" text-anchor="middle" fill="#475569" font-size="9.5">سیستم چه کاری انجام می‌دهد؟</text>
      <rect x="475" y="176" width="200" height="32" rx="6" fill="#ECFDF5" stroke="#0F766E" />
      <text x="575" y="196" text-anchor="middle" font-size="11" font-weight="700">غیرعملکردی (NFR)</text>
      <rect x="578" y="216" width="97" height="32" rx="5" fill="#FFFBEB" stroke="#D97706" />
      <text x="626" y="236" text-anchor="middle" fill="#78350F" font-size="9.5" font-weight="700">فناوری (TC)</text>
      <rect x="475" y="216" width="97" height="32" rx="5" fill="#FFFBEB" stroke="#D97706" />
      <text x="523" y="236" text-anchor="middle" fill="#78350F" font-size="9.5" font-weight="700">کیفیت (QS)</text>

      <rect x="245" y="86" width="200" height="32" rx="6" fill="#FEF3C7" stroke="#D97706" />
      <text x="345" y="107" text-anchor="middle" fill="#78350F" font-size="11.5" font-weight="700">۳. بر اساس سطح</text>
      <rect x="245" y="128" width="200" height="40" rx="6" fill="#ECFDF5" stroke="#0F766E" />
      <text x="345" y="146" text-anchor="middle" font-size="11" font-weight="700">ریکوایرمنت سیستم (SR)</text>
      <text x="345" y="161" text-anchor="middle" fill="#475569" font-size="9.5">کل اجزا و سرویس‌های بیرونی</text>
      <rect x="245" y="176" width="200" height="40" rx="6" fill="#ECFDF5" stroke="#0F766E" />
      <text x="345" y="194" text-anchor="middle" font-size="11" font-weight="700">ریکوایرمنت نرم‌افزار</text>
      <text x="345" y="209" text-anchor="middle" fill="#475569" font-size="9.5">تخصیص دقیق به ماژول‌ها</text>

      <rect x="20" y="86" width="200" height="32" rx="6" fill="#FEF3C7" stroke="#D97706" />
      <text x="120" y="107" text-anchor="middle" fill="#78350F" font-size="11.5" font-weight="700">۴. بر اساس منشأ</text>
      <rect x="20" y="128" width="200" height="40" rx="6" fill="#ECFDF5" stroke="#0F766E" />
      <text x="120" y="146" text-anchor="middle" font-size="11" font-weight="700">مستقیم از ذینفعان / ردیت</text>
      <text x="120" y="161" text-anchor="middle" fill="#475569" font-size="9.5">۱۸۰۰ پست r/duolingo</text>
      <rect x="20" y="176" width="200" height="40" rx="6" fill="#ECFDF5" stroke="#0F766E" />
      <text x="120" y="194" text-anchor="middle" font-size="11" font-weight="700">مشتق‌شده (DR-01..08)</text>
      <text x="120" y="209" text-anchor="middle" fill="#475569" font-size="9.5">الزامات پنهان فنی و حقوقی</text>
    </svg>
    <div class="caption">شکل ۱. نمودار درختی دسته‌بندی ریکوایرمنت‌های نرم‌افزار آموزش زبان «زبان‌یار»</div>
  </div>

  <div class="svg-wrap avoid-break">
    <svg viewBox="0 0 960 440" style="width:100%; height:auto;">
      <text x="835" y="20" text-anchor="middle" font-size="11" font-weight="700" fill="#115E59">۱. اهداف کلان S.M.A.R.T.</text>
      <text x="480" y="20" text-anchor="middle" font-size="11" font-weight="700" fill="#92400E">۲. نیازمندی‌های مستخرج از ردیت</text>
      <text x="135" y="20" text-anchor="middle" font-size="11" font-weight="700" fill="#0F172A">۳. کدهای FR / TC / QS / DR</text>

      <!-- Edges -->
      <g stroke="#0F766E" stroke-width="1.5" fill="none" opacity="0.75">
        <path d="M 715 62 C 660 62, 650 56, 600 56" />
        <path d="M 360 56 C 310 56, 300 56, 255 56" />
        <path d="M 715 142 C 660 142, 650 106, 600 106" />
        <path d="M 715 142 C 660 142, 650 156, 600 156" />
        <path d="M 360 106 C 310 106, 300 106, 255 106" />
        <path d="M 360 156 C 310 156, 300 156, 255 156" />
        <path d="M 715 222 C 660 222, 650 206, 600 206" />
        <path d="M 715 222 C 660 222, 650 256, 600 256" />
        <path d="M 360 206 C 310 206, 300 206, 255 206" />
        <path d="M 360 256 C 310 256, 300 256, 255 256" />
        <path d="M 715 302 C 660 302, 650 306, 600 306" />
        <path d="M 715 302 C 660 302, 650 356, 600 356" />
        <path d="M 360 306 C 310 306, 300 306, 255 306" />
        <path d="M 360 356 C 310 356, 300 356, 255 356" />
        <path d="M 715 382 C 660 382, 650 406, 600 406" />
        <path d="M 360 406 C 310 406, 300 406, 255 406" />
      </g>

      <!-- Goals (Right) -->
      <g>
        <rect x="715" y="34" width="235" height="56" rx="7" fill="#115E59" />
        <text x="832" y="57" text-anchor="middle" fill="#FFFFFF" font-size="10.2" font-weight="700">G-01 · پایداری و همگام‌سازی بی‌نقص</text>
        <text x="832" y="76" text-anchor="middle" fill="#CCFBF1" font-size="8.8">آپتایم ≥ ۹۹.۵٪ · کرش &lt; ۰.۲٪</text>

        <rect x="715" y="114" width="235" height="56" rx="7" fill="#115E59" />
        <text x="832" y="137" text-anchor="middle" fill="#FFFFFF" font-size="10.2" font-weight="700">G-02 · یادگیری عمیق CEFR و گرامر</text>
        <text x="832" y="156" text-anchor="middle" fill="#CCFBF1" font-size="8.8">پوشش A1–B2 و راهنمای دستوری</text>

        <rect x="715" y="194" width="235" height="56" rx="7" fill="#115E59" />
        <text x="832" y="217" text-anchor="middle" fill="#FFFFFF" font-size="10.2" font-weight="700">G-03 · تمرین بدون تنبیه و انگیزه</text>
        <text x="832" y="236" text-anchor="middle" fill="#CCFBF1" font-size="8.8">حذف قفل انرژی · استریک منصفانه</text>

        <rect x="715" y="274" width="235" height="56" rx="7" fill="#115E59" />
        <text x="832" y="297" text-anchor="middle" fill="#FFFFFF" font-size="10.2" font-weight="700">G-04 · تثبیت حافظه و گفتار دقیق</text>
        <text x="832" y="316" text-anchor="middle" fill="#CCFBF1" font-size="8.8">مرور SRS · دقت ASR ≥ ۹۲٪</text>

        <rect x="715" y="354" width="235" height="56" rx="7" fill="#115E59" />
        <text x="832" y="377" text-anchor="middle" fill="#FFFFFF" font-size="10.2" font-weight="700">G-05 · فراگیری، امنیت و پشتیبانی</text>
        <text x="832" y="396" text-anchor="middle" fill="#CCFBF1" font-size="8.8">RTL · WCAG AA · آفلاین</text>
      </g>

      <!-- Middle Reddit Requirements -->
      <g>
        <rect x="360" y="36" width="240" height="40" rx="6" fill="#FEF3C7" stroke="#D97706" />
        <text x="480" y="54" text-anchor="middle" font-size="9.8" font-weight="700">REQ-04 · پایداری و رفع باگ UI</text>
        <text x="480" y="69" text-anchor="middle" fill="#78350F" font-size="8.6">۳۸۸ پست · امتیاز 90.2 (اجباری)</text>

        <rect x="360" y="86" width="240" height="40" rx="6" fill="#FEF3C7" stroke="#D97706" />
        <text x="480" y="104" text-anchor="middle" font-size="9.8" font-weight="700">REQ-07 · مسیر عمیق CEFR</text>
        <text x="480" y="119" text-anchor="middle" fill="#78350F" font-size="8.6">۳۹۶ پست · امتیاز 81.2 (اجباری)</text>

        <rect x="360" y="136" width="240" height="40" rx="6" fill="#FFFBEB" stroke="#D97706" />
        <text x="480" y="154" text-anchor="middle" font-size="9.8" font-weight="700">REQ-02 · توضیحات شفاف گرامر</text>
        <text x="480" y="169" text-anchor="middle" fill="#78350F" font-size="8.6">۸۸ پست · امتیاز 65.9 (مطلوب)</text>

        <rect x="360" y="186" width="240" height="40" rx="6" fill="#FEF3C7" stroke="#D97706" />
        <text x="480" y="204" text-anchor="middle" font-size="9.8" font-weight="700">REQ-01 · حذف قفل قلب/انرژی</text>
        <text x="480" y="219" text-anchor="middle" fill="#78350F" font-size="8.6">۲۲۱ پست · امتیاز 71.7 (اجباری)</text>

        <rect x="360" y="236" width="240" height="40" rx="6" fill="#FEF3C7" stroke="#D97706" />
        <text x="480" y="254" text-anchor="middle" font-size="9.8" font-weight="700">REQ-03/09 · استریک و لیگ سالم</text>
        <text x="480" y="269" text-anchor="middle" fill="#78350F" font-size="8.6">۴۲۳ پست · امتیاز 73.6 (اجباری)</text>

        <rect x="360" y="286" width="240" height="40" rx="6" fill="#FFFBEB" stroke="#D97706" />
        <text x="480" y="304" text-anchor="middle" font-size="9.8" font-weight="700">REQ-08 · مرور فاصله‌دار SRS</text>
        <text x="480" y="319" text-anchor="middle" fill="#78350F" font-size="8.6">۱۳۶ پست · امتیاز 67.9 (مطلوب)</text>

        <rect x="360" y="336" width="240" height="40" rx="6" fill="#FFFBEB" stroke="#D97706" />
        <text x="480" y="354" text-anchor="middle" font-size="9.8" font-weight="700">REQ-05 · تشخیص گفتار ASR</text>
        <text x="480" y="369" text-anchor="middle" fill="#78350F" font-size="8.6">۹۲ پست · امتیاز 62.0 (مطلوب)</text>

        <rect x="360" y="386" width="240" height="40" rx="6" fill="#FFFBEB" stroke="#D97706" />
        <text x="480" y="404" text-anchor="middle" font-size="9.8" font-weight="700">REQ-13/12/11 · امنیت، RTL و آفلاین</text>
        <text x="480" y="419" text-anchor="middle" fill="#78350F" font-size="8.6">۲۰۸ پست · پشتیبانی جامع</text>
      </g>

      <!-- Left Concrete FR/NFR Codes -->
      <g>
        <rect x="10" y="36" width="245" height="40" rx="6" fill="#F1F5F9" stroke="#334155" />
        <text x="132" y="54" text-anchor="middle" font-family="IBM Plex Mono" font-size="9.5" font-weight="700">QS-01, QS-02, QS-06, DR-01</text>
        <text x="132" y="69" text-anchor="middle" fill="#475569" font-size="8.5">کارایی، آپتایم، ذخیره تراکنشی</text>

        <rect x="10" y="86" width="245" height="40" rx="6" fill="#F1F5F9" stroke="#334155" />
        <text x="132" y="104" text-anchor="middle" font-family="IBM Plex Mono" font-size="9.5" font-weight="700">FR-04..06, FR-11, FR-21</text>
        <text x="132" y="119" text-anchor="middle" fill="#475569" font-size="8.5">تعیین سطح، واحدهای CEFR، CMS</text>

        <rect x="10" y="136" width="245" height="40" rx="6" fill="#F1F5F9" stroke="#334155" />
        <text x="132" y="154" text-anchor="middle" font-family="IBM Plex Mono" font-size="9.5" font-weight="700">FR-08, FR-23, QS-08</text>
        <text x="132" y="169" text-anchor="middle" fill="#475569" font-size="8.5">بازخورد گرامری و تایید زبان‌شناختی</text>

        <rect x="10" y="186" width="245" height="40" rx="6" fill="#F1F5F9" stroke="#334155" />
        <text x="132" y="204" text-anchor="middle" font-family="IBM Plex Mono" font-size="9.5" font-weight="700">FR-07, FR-10, FR-19, TC-08</text>
        <text x="132" y="219" text-anchor="middle" fill="#475569" font-size="8.5">تمرین بدون تنبیه و اشتراک اخلاقی</text>

        <rect x="10" y="236" width="245" height="40" rx="6" fill="#F1F5F9" stroke="#334155" />
        <text x="132" y="254" text-anchor="middle" font-family="IBM Plex Mono" font-size="9.5" font-weight="700">FR-14..17, DR-03, DR-08</text>
        <text x="132" y="269" text-anchor="middle" fill="#475569" font-size="8.5">استریک، منطقه زمانی و ضدتقلب XP</text>

        <rect x="10" y="286" width="245" height="40" rx="6" fill="#F1F5F9" stroke="#334155" />
        <text x="132" y="304" text-anchor="middle" font-family="IBM Plex Mono" font-size="9.5" font-weight="700">FR-12, FR-13, TC-04</text>
        <text x="132" y="319" text-anchor="middle" fill="#475569" font-size="8.5">فلش‌کارت SRS و فرهنگ لغت داخلی</text>

        <rect x="10" y="336" width="245" height="40" rx="6" fill="#F1F5F9" stroke="#334155" />
        <text x="132" y="354" text-anchor="middle" font-family="IBM Plex Mono" font-size="9.5" font-weight="700">FR-09, TC-05, QS-05, DR-02</text>
        <text x="132" y="369" text-anchor="middle" fill="#475569" font-size="8.5">ارزیابی تلفظ، حریم صوت و رد مجوز</text>

        <rect x="10" y="386" width="245" height="40" rx="6" fill="#F1F5F9" stroke="#334155" />
        <text x="132" y="404" text-anchor="middle" font-family="IBM Plex Mono" font-size="9.5" font-weight="700">FR-18, FR-25, TC-09, QS-04</text>
        <text x="132" y="419" text-anchor="middle" fill="#475569" font-size="8.5">آفلاین، RTL/تایپ آزاد و امنیت</text>
      </g>
    </svg>
    <div class="caption">شکل ۲. گراف ردیابی اهداف کلان S.M.A.R.T. به نیازمندی‌های استخراج‌شده از r/duolingo و کدهای دقیق FR / NFR</div>
  </div>
</section>

<!-- CHAPTER 4: COMPLETE FR / NFR / SCORING CATALOG -->
<section class="page-break">
  <h1>۴. استخراج جامع ریکوایرمنت‌ها و جدول امتیازدهی</h1>
  <h2>۴-۱. ریکوایرمنت‌های عملکردی (Functional — FR-01 تا FR-25)</h2>
  <table>
    <thead>
      <tr>
        <th style="width:9%;">شناسه</th>
        <th style="width:15%;">ماژول</th>
        <th>شرح ریکوایرمنت عملکردی</th>
        <th style="width:24%;">دلیل / منبع نیاز</th>
        <th style="width:9%; text-align:center;">اولویت</th>
      </tr>
    </thead>
    <tbody>
      {fr_rows}
    </tbody>
  </table>
</section>

<section class="page-break">
  <h2>۴-۲. محدودیت‌های فناوری (Technology Constraints — TC-01 تا TC-10)</h2>
  <table>
    <thead>
      <tr><th style="width:10%;">شناسه</th><th>محدودیت فناوری</th><th style="width:32%;">دلیل انتخاب</th></tr>
    </thead>
    <tbody>{tc_rows}</tbody>
  </table>

  <h2>۴-۳. محدودیت‌های کیفیت سرویس (Quality of Service — QS-01 تا QS-10)</h2>
  <table>
    <thead>
      <tr><th style="width:9%;">شناسه</th><th style="width:16%;">ویژگی کیفی</th><th>ریکوایرمنت عددی قابل اندازه‌گیری</th><th style="width:28%;">پیامد نادیده گرفتن</th></tr>
    </thead>
    <tbody>{qs_rows}</tbody>
  </table>
</section>

<section class="page-break">
  <h2>۴-۴. ریکوایرمنت‌های پروژه (PR)، سیستم (SR) و مشتق‌شده (DR)</h2>
  <h3>ریکوایرمنت‌های پروژه (PR-01 تا PR-05)</h3>
  <table>
    <thead><tr><th style="width:10%;">شناسه</th><th>شرح ریکوایرمنت پروژه</th><th style="width:32%;">دلیل</th></tr></thead>
    <tbody>{pr_rows}</tbody>
  </table>

  <h3>نگاشت ریکوایرمنت‌های سیستم به نرم‌افزار (SR-01 تا SR-05)</h3>
  <table>
    <thead><tr><th style="width:10%;">شناسه</th><th>ریکوایرمنت کلان سیستم</th><th style="width:36%;">کدهای نرم‌افزاری مرتبط</th></tr></thead>
    <tbody>{sr_rows}</tbody>
  </table>

  <h3>ریکوایرمنت‌های مشتق‌شده (DR-01 تا DR-08)</h3>
  <table>
    <thead><tr><th style="width:10%;">شناسه</th><th>شرح ریکوایرمنت مشتق‌شده</th><th style="width:22%;">مشتق‌شده از</th></tr></thead>
    <tbody>{dr_rows}</tbody>
  </table>
</section>

<section class="page-break">
  <h2>۴-۵. جدول امتیازدهی وزن‌دار و اولویت‌بندی URD (مبتنی بر ۱۸۰۰ پست r/duolingo)</h2>
  <p>فرمول امتیازدهی: <span class="mono">Score = 0.35×Demand + 0.25×Pain + 0.25×EduValue + 0.15×Feasibility</span> (اجباری ≥ ۷۰ | مطلوب ≥ ۶۱ | اختیاری ≥ ۵۶ | آینده &lt; ۵۶).</p>
  <table>
    <thead>
      <tr>
        <th class="center">رتبه</th>
        <th>کد</th>
        <th>عنوان نیازمندی</th>
        <th class="center">نوع</th>
        <th class="center">پست</th>
        <th class="center">تقاضا</th>
        <th class="center">درد</th>
        <th class="center">آموزش</th>
        <th class="center">فنی</th>
        <th class="center">امتیاز</th>
        <th class="center">اولویت URD</th>
      </tr>
    </thead>
    <tbody>{scoring_rows}</tbody>
  </table>
</section>

<!-- CHAPTER 5: WIREFRAMES -->
<section class="page-break">
  <h1>۵. وایرفریم‌های کلیدی نرم‌افزار آموزش زبان «زبان‌یار»</h1>
  <p>در ادامه، پنج وایرفریم اصلی اپلیکیشن موبایل زبان‌آموز و پنل وب مدرس/مدیر همراه با نگاشت مستقیم به کدهای <span class="mono">FR / TC / QS / DR</span> ارائه شده است:</p>

  <div class="wf-grid">
    <div class="wf-card">
      <div class="wf-head"><span>وایرفریم ۰۱ · تعیین سطح CEFR (موبایل)</span><span class="wf-tag">FR-03 · FR-04 · QS-07</span></div>
      <div class="wf-row"><strong>گام ۱ از ۳:</strong> انتخاب هدف (مهاجرت/آیلتس، کار، سفر) و زمان روزانه (۱۵ دقیقه)</div>
      <div class="wf-row"><strong>آزمون تطبیقی ۶ سؤالی:</strong> تشخیص دقیق سطح A1 تا C1 بدون تکرار مطالب پایه</div>
      <div class="wf-row"><strong>زمان شروع:</strong> کمتر از ۹۰ ثانیه بدون فرم‌های پیچیده (QS-07)</div>
      <div class="wf-btn">شروع آزمون تعیین سطح تطبیقی</div>
    </div>

    <div class="wf-card">
      <div class="wf-head"><span>وایرفریم ۰۲ · مسیر یادگیری و استریک (موبایل)</span><span class="wf-tag">FR-05 · FR-15 · DR-03</span></div>
      <div class="wf-row"><strong>کارت استریک منصفانه:</strong> ۱۴ روز متوالی · منطقه زمانی Tehran · ۱ روز استراحت مجاز</div>
      <div class="wf-row"><strong>مسیر B1 · واحد ۴:</strong> واژگان، گرامر، شنیداری، گفتاری + آزمون پایان واحد (FR-06)</div>
      <div class="wf-row"><strong>تنظیم رقابت:</strong> کلید یک‌کلیک خاموش کردن لیگ بدون حذف دوستان (FR-16)</div>
      <div class="wf-btn">ادامه درس ۲: مکالمه در جلسه کاری</div>
    </div>

    <div class="wf-card">
      <div class="wf-head"><span>وایرفریم ۰۳ · تمرین بدون قفل + گرامر (موبایل)</span><span class="wf-tag">FR-08 · FR-10 · FR-25</span></div>
      <div class="wf-row"><strong>نوار پیشرفت:</strong> ۶۵٪ تکمیل · <span style="color:#115E59;font-weight:700;">تمرین نامحدود بدون قفل قلب/انرژی (FR-10)</span></div>
      <div class="wf-row"><strong>ورودی تایپ آزاد (FR-07):</strong> <span class="mono">I work here since 2022.</span></div>
      <div class="wf-row" style="background:#FFFBEB; border-color:#D97706;"><strong>راهنمای گرامری فوری (FR-08):</strong> برای کار ادامه‌دار از گذشته با <span class="mono">since</span>، زمان Present Perfect به کار می‌رود: <span class="mono">I have worked...</span> ← افزودن خودکار به صف مرور SRS (FR-12)</div>
      <div class="wf-btn">ادامه تمرین بعدی</div>
    </div>

    <div class="wf-card">
      <div class="wf-head"><span>وایرفریم ۰۴ · مرور SRS و تلفظ ASR (موبایل)</span><span class="wf-tag">FR-09 · FR-12 · QS-05</span></div>
      <div class="wf-row"><strong>فلش‌کارت هوشمند (۱۲ کارت امروز):</strong> <span class="mono">reliable synchronization</span> — همگام‌سازی پایدار · پخش صوت بومی ۰.۸x</div>
      <div class="wf-row"><strong>ماژول ارزیابی تلفظ (TC-05):</strong> ضبط صدا ← امتیاز ۹۴٪ + نکته اصلاحی</div>
      <div class="wf-row"><strong>حریم خصوصی (QS-05 / DR-02):</strong> حذف خودکار صدا پس از ارزیابی؛ جایگزینی امن در صورت رد میکروفون</div>
      <div class="wf-btn">ثبت بازه مرور: سخت (۱ روز) | خوب (۴ روز) | آسان (۱۰ روز)</div>
    </div>
  </div>

  <div class="wf-card" style="margin-top:12px;">
    <div class="wf-head"><span>وایرفریم ۰۵ · پنل وب مدرس و مدیر سیستم (Desktop Web CMS &amp; Monitoring)</span><span class="wf-tag">FR-21 · FR-22 · FR-23 · TC-02 · DR-06</span></div>
    <div class="grid-2" style="margin:0;">
      <div>
        <div class="wf-row"><strong>ویرایشگر محتوای CEFR (نسخه v2.4):</strong> تعریف درس، قواعد گرامری فارسی، فایل صوتی و انتشار آنی بدون آپدیت اپ (FR-21 / DR-05)</div>
        <div class="wf-row"><strong>صف تایید زبان‌شناختی:</strong> بررسی جملات تولیدشده و پاسخ به گزارش‌های خطای کاربران (FR-23)</div>
      </div>
      <div>
        <div class="wf-row"><strong>داشبورد پایداری و ضدتقلب:</strong> آپتایم ۹۹.۸۲٪ · کرش ۰.۰۸٪ · ۱۹ حساب XP Farming فیلترشده (FR-22 / DR-08)</div>
        <div class="wf-row"><strong>گزارش ممیزی (Audit Log):</strong> ثبت غیرقابل ویرایش تمامی تغییرات مدرسان و مدیران (DR-06)</div>
      </div>
    </div>
  </div>
</section>

<!-- CHAPTER 6: RATIONALE, TRACEABILITY & CONCLUSION -->
<section class="page-break">
  <h1>۶. توجیه انتخاب ریکوایرمنت‌ها، ردیابی ذینفعان و جمع‌بندی</h1>

  <h2>۶-۱. اصول توجیه انتخاب ریکوایرمنت‌ها</h2>
  <table>
    <thead>
      <tr><th style="width:24%;">اصل انتخاب</th><th>توضیح و پیوند با یافته‌های r/duolingo</th><th style="width:22%;">کدهای مرتبط</th></tr>
    </thead>
    <tbody>
      <tr><td class="id-col">پوشش چرخه یادگیری</td><td>تعیین سطح CEFR، درس، تمرین با توضیح گرامری فوری، مرور SRS و آزمون پایان واحد چرخه علمی کامل یادگیری زبان را می‌سازند.</td><td class="mono ltr">FR-04..13</td></tr>
      <tr><td class="id-col">حذف تنبیه خطا</td><td>برخلاف دولینگو (۲۲۱ شکایت از قلب/انرژی)، خطای کاربر در زبان‌یار به توضیح گرامری و صف مرور هوشمند تبدیل می‌شود.</td><td class="mono ltr">FR-08, FR-10, FR-12</td></tr>
      <tr><td class="id-col">پوشش هر ۴ مهارت</td><td>شنیدن، گفتن (ASR)، خواندن و تایپ آزاد به‌جای وابستگی صرف به بانک کلمات پشتیبانی می‌شوند.</td><td class="mono ltr">FR-06, FR-07, FR-09</td></tr>
      <tr><td class="id-col">انگیزش سالم و پایدار</td><td>داشبورد پیشرفت، استریک با منطقه زمانی واقعی، ضدتقلب XP و کلید خاموش کردن لیگ انگیزه را بدون اضطراب حفظ می‌کند.</td><td class="mono ltr">FR-14..17, DR-03, DR-08</td></tr>
      <tr><td class="id-col">پایداری فنی و کسب‌وکار</td><td>ذخیره تراکنشی پیشرفت و تست خودکار ≥ ۷۰٪ از بحران باگ دولینگو جلوگیری و اشتراک ارزش‌افزوده درآمد پایدار تولید می‌کند.</td><td class="mono ltr">FR-19..23, QS-02, QS-06</td></tr>
    </tbody>
  </table>

  <h2>۶-۲. جدول ردیابی نیاز ذینفعان به ریکوایرمنت‌ها</h2>
  <table>
    <thead>
      <tr><th style="width:20%;">ذینفع</th><th style="width:38%;">نیاز اصلی</th><th>ریکوایرمنت‌های متناظر</th></tr>
    </thead>
    <tbody>
      <tr><td class="id-col">زبان‌آموز</td><td>یادگیری عمیق CEFR بدون تنبیه خطا</td><td class="mono ltr">FR-04..13, QS-01, QS-07, QS-08</td></tr>
      <tr><td class="id-col">زبان‌آموز</td><td>حفظ انگیزه بدون اضطراب استریک و تقلب لیگ</td><td class="mono ltr">FR-14..17, DR-03, DR-08</td></tr>
      <tr><td class="id-col">زبان‌آموز</td><td>اجرای روان روی گوشی میان‌رده، آفلاین و RTL</td><td class="mono ltr">FR-18, FR-25, TC-07, TC-09, QS-09, DR-01</td></tr>
      <tr><td class="id-col">زبان‌آموز</td><td>اعتماد به امنیت حساب، حفظ پیشرفت و حریم صوت</td><td class="mono ltr">FR-01, FR-02, QS-04..06, DR-02, DR-07</td></tr>
      <tr><td class="id-col">مدرس / زبان‌شناس</td><td>انتشار، ویرایش و بازبینی آسان محتوا و گرامر</td><td class="mono ltr">FR-21, FR-23, TC-02, DR-05, DR-06</td></tr>
      <tr><td class="id-col">مدیر سیستم</td><td>پایش پایداری، پاسخگویی تیکت‌ها و مقیاس‌پذیری</td><td class="mono ltr">FR-22, QS-02, QS-03, QS-10, DR-06</td></tr>
      <tr><td class="id-col">کارفرما / مالک</td><td>درآمدزایی اخلاقی و تحویل به‌موقع MVP (۴ ماه)</td><td class="mono ltr">FR-19, FR-20, TC-08, PR-01..05</td></tr>
    </tbody>
  </table>

  <h2>۶-۳. جمع‌بندی</h2>
  <p>
    در این سند، بر پایه تحلیل داده‌محور <strong>۱۸۰۰ پست ۴ ماه اخیر انجمن r/duolingo</strong> و چارچوب استاندارد مهندسی نیازمندی‌ها، مجموعاً <strong>۲۵ ریکوایرمنت عملکردی</strong> (شامل ۹ مورد ضروری)، <strong>۱۰ محدودیت فناوری</strong>، <strong>۱۰ محدودیت کیفیت سرویس قابل اندازه‌گیری</strong>، <strong>۵ ریکوایرمنت پروژه</strong>، <strong>۵ ریکوایرمنت سیستمی</strong> و <strong>۸ ریکوایرمنت مشتق‌شده</strong> استخراج، اولویت‌بندی و از طریق گراف اهداف و ۵ وایرفریم کلیدی مستند شدند. این ساختار تضمین می‌کند که «زبان‌یار» نقاط قوت عادت‌سازی دولینگو را حفظ کرده و در عین حال ریشه‌های اصلی ریزش کاربران آن (ناپایداری فنی، سطحی‌بودن آموزش و مدل تنبیهی قلب/انرژی) را به‌طور بنیادین حل نماید.
  </p>
</section>

</body>
</html>
"""


def main() -> int:
    import functools
    import http.server
    import threading

    analyzed = json.loads(ANALYZED_JSON.read_text(encoding="utf-8"))
    html_doc = build_html(analyzed)

    OUT_DOCS_PDF.parent.mkdir(parents=True, exist_ok=True)
    OUT_PUBLIC_PDF.parent.mkdir(parents=True, exist_ok=True)
    html_path = OUT_DOCS_PDF.with_suffix(".html")
    html_path.write_text(html_doc, encoding="utf-8")

    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler,
        directory=str(OUT_DOCS_PDF.parent.resolve()),
    )
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    url = f"http://127.0.0.1:{port}/{html_path.name}"
    pdf_code = (
        f"async page => {{ "
        f"await page.emulateMedia({{ media: 'print' }}); "
        f"await page.evaluate(() => document.fonts.ready); "
        f"await page.waitForTimeout(800); "
        f"await page.pdf({{ path: {json.dumps(str(OUT_DOCS_PDF.resolve()))}, "
        f"format: 'A4', printBackground: true, preferCSSPageSize: true }}); "
        f"}}"
    )
    try:
        subprocess.run(["playwright-cli", "-s=pdfgen", "open", url], check=True)
        subprocess.run(["playwright-cli", "-s=pdfgen", "run-code", pdf_code], check=True)
    finally:
        subprocess.run(["playwright-cli", "-s=pdfgen", "close"], check=False)
        server.shutdown()
        server.server_close()
        html_path.unlink(missing_ok=True)

    shutil.copy(OUT_DOCS_PDF, OUT_PUBLIC_PDF)
    print(f"Generated PDF ({OUT_DOCS_PDF.stat().st_size:,} bytes) -> {OUT_DOCS_PDF} & {OUT_PUBLIC_PDF}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
