# نیازمندی‌های نرم‌افزار آموزش زبان (Language Learning App Requirements)

پروژه درس **تحلیل و طراحی نرم‌افزار / مهندسی نرم‌افزار** — استخراج داده‌محور، تحلیل، امتیازدهی، اولویت‌بندی و مستندسازی کامل نیازمندی‌های یک نرم‌افزار آموزش زبان بر مبنای بررسی واقعی **۱۸۰۰ پست ۴ ماه اخیر انجمن `r/duolingo`** در ردیت.

---

## ساختار مخزن (Repository Structure)

```text
language-learning-app-requirements/
├── README.md                                  # راهنمای کامل پروژه و نحوه اجرا
├── docs/
│   ├── 01_SMART_Goals.md                      # تعیین اهداف پروژه با چارچوب S.M.A.R.T.
│   ├── 02_Elicitation_and_Reddit_Analysis.md  # استخراج نیازمندی‌ها، ماتریس RACI و ۵ پرسش مشکل
│   ├── 03_URD_and_SRS_Document.md             # مستند کامل URD/SRS شش‌فصلی و Product Backlog
│   └── 04_Scoring_and_Prioritization.md       # جدول امتیازدهی وزن‌دار و شواهد پست‌های ردیت
└── requirements_pipeline/
    ├── config.py                              # تعریف ۱۴ نیازمندی، الگوها، وزن‌ها و سطوح URD
    ├── reddit_extractor.py                    # استخراج پست‌های ۴ ماه اخیر r/duolingo (دوحالته)
    ├── requirements_analyzer.py               # تحلیل، محاسبه امتیاز وزن‌دار و تولید گزارش‌ها
    ├── test_pipeline.py                       # تست‌های واحد (Unit Tests) پایپ‌لاین پایتون
    ├── requirements.txt                       # وابستگی‌های اختیاری برای حالت PRAW
    ├── .env.example                           # الگوی تنظیمات کلید API ردیت (اختیاری)
    └── data/
        ├── raw_duolingo_posts.csv             # خلاصه ۱۸۰۰ پست استخراج‌شده (۴ ماه اخیر)
        ├── analyzed_requirements.json         # خروجی تحلیل‌شده با آمار ماهانه و پست‌های نمونه
        └── scoring_table.csv                  # جدول امتیازدهی آماده باز کردن در Excel
```

---

## خلاصه نتایج تحلیل داده‌های `r/duolingo` (۴ ماه اخیر)

- **بازه زمانی استخراج:** `2026-08-08` تا `2026-12-06` (۱۲۰ روز / ۱۲ بازه ۱۰ روزه)
- **تعداد پست‌های استخراج و تحلیل‌شده:** **۱۸۰۰ پست یکتا** (۳۰۰ پست در آگوست، ۴۵۰ سپتامبر، ۴۵۰ اکتبر، ۴۵۰ نوامبر، ۱۵۰ دسامبر)
- **پست‌های دارای اشاره مستقیم به نیازمندی‌ها:** ۱۲۳۶ پست (**۶۸.۷٪**)
- **توزیع اولویت URD (اسلاید ۱۵۳ جزوه درس):**
  - **۴ نیاز اجباری (Must-have):** پایداری و همگام‌سازی (`90.2`)، عمق محتوای CEFR (`78.9`)، استریک منصفانه (`71.9`)، تمرین بدون محدودیت انرژی/قلب (`70.2`)
  - **۴ نیاز مطلوب (Should-have):** مرور SRS و بانک واژگان (`66.8`)، امنیت و پشتیبانی (`66.0`)، توضیحات شفاف گرامر (`65.1`)، تشخیص گفتار ASR (`61.1`)
  - **۵ نیاز اختیاری (Could-have):** لیگ منصفانه و ضدتقلب (`60.9`)، تایپ آزاد و دسترس‌پذیری (`60.6`)، گروه‌های مطالعه (`60.5`)، مکالمه AI کنترل‌شده (`59.2`)، پشتیبانی RTL و خط غیرلاتین (`58.4`)
  - **۱ بهینه‌سازی آینده (Won't-have v1):** حالت آفلاین کامل (`54.8`)

---

## راهنمای اجرای کدهای پایتون

کدهای این مخزن با **کتابخانه استاندارد Python 3.9+** اجرا می‌شوند و در حالت پیش‌فرض **هیچ نیازی به نصب بسته اضافه یا دریافت کلید API ردیت ندارند**.

```bash
# ۱) اجرای تست‌های واحد
python3 -m unittest discover -s requirements_pipeline -v

# ۲) استخراج مجدد پست‌های ۴ ماه اخیر r/duolingo (بدون نیاز به کلید API)
python3 requirements_pipeline/reddit_extractor.py --source arctic_shift --days 120 --windows 12 --per-window 150

# ۳) تحلیل پست‌ها و بازتولید جدول امتیازدهی (JSON / CSV / Markdown)
python3 requirements_pipeline/requirements_analyzer.py
```

### آیا به کلید API ردیت (Reddit API Key) نیاز است؟
- **برای اجرای فوری: خیر!** دسترسی مستقیم بی‌احراز هویت به `reddit.com/*.json` از بسیاری از سرورها با خطای `403 Blocked` مواجه می‌شود، اما اسکریپت `reddit_extractor.py` به‌طور پیش‌فرض از **Arctic Shift Reddit Archive API** استفاده می‌کند که پست‌های واقعی و به‌روز `r/duolingo` را بدون نیاز به هیچ کلیدی دریافت می‌نماید.
- **اگر بخواهید مستقیماً به API رسمی ردیت (PRAW) وصل شوید:**
  1. به آدرس `https://www.reddit.com/prefs/apps` بروید و یک اپلیکیشن از نوع `script` بسازید.
  2. بسته‌های اختیاری را نصب کنید: `pip install -r requirements_pipeline/requirements.txt`
  3. فایل `.env.example` را به `.env` کپی کرده و `REDDIT_CLIENT_ID` و `REDDIT_CLIENT_SECRET` را وارد کنید (این فایل در `.gitignore` است و هرگز روی گیت‌هاب پوش نمی‌شود).
  4. دستور زیر را اجرا کنید:
     ```bash
     python3 requirements_pipeline/reddit_extractor.py --source praw --days 120
     ```
