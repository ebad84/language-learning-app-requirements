# جدول امتیازدهی و اولویت‌بندی نیازمندی‌های نرم‌افزار آموزش زبان

> این سند به‌صورت خودکار از تحلیل داده‌های واقعی ۴ ماه اخیر انجمن `r/duolingo` در ردیت توسط اسکریپت `requirements_analyzer.py` تولید شده است.

## ۱. خلاصه آماری استخراج داده‌ها (مهندسی نرم‌افزار داده‌محور)

- **بازه زمانی استخراج:** `2026-08-08` تا `2026-12-06` (120 روز / ۴ ماه اخیر)
- **منبع داده:** Reddit `r/duolingo` (`arctic_shift_reddit_archive`)
- **تعداد کل پست‌های استخراج و تحلیل‌شده:** 1800 پست یکتا
- **پست‌های مرتبط با نیازمندی‌های شناسایی‌شده:** 1236 پست (68.7٪ پوشش)
- **تعداد نیازمندی‌های استخراج‌شده:** 14 نیازمندی (اجباری: 4 | مطلوب: 4 | اختیاری: 5 | آینده: 1)

## ۲. فرمول امتیازدهی وزن‌دار (Weighted Scoring Model)

برای پرهیز از اولویت‌بندی سلیقه‌ای، امتیاز نهایی هر نیازمندی در مقیاس **۰ تا ۱۰۰** با ترکیب چهار معیار کمی محاسبه می‌شود:

$$\text{Weighted Score} = 0.35 \times \text{Reddit Demand} + 0.25 \times \text{Pain Severity} + 0.25 \times \text{Educational Value} + 0.15 \times \text{Feasibility}$$

| معیار | وزن | نحوه محاسبه |
| :--- | :---: | :--- |
| **تقاضای کاربران ردیت (Reddit Demand)** | 35% | نرمال‌سازی فراوانی تکرار موضوع و نرخ تعامل (Upvotes + Comments) در پست‌های ۴ ماه اخیر `r/duolingo` |
| **شدت مشکل و نارضایتی (Pain Severity)** | 25% | نسبت پست‌های حاوی شکایت، باگ، خطا یا ریسک ترک اپلیکیشن (Churn) و درخواست تغییر |
| **ارزش آموزشی و کسب‌وکار (Educational Value)** | 25% | ارزیابی اثرگذاری مستقیم بر یادگیری واقعی زبان و ماندگاری کاربر |
| **سهولت و امکان‌پذیری پیاده‌سازی (Feasibility)** | 15% | امکان‌پذیری فنی، هزینه توسعه و ریسک پیاده‌سازی در نسخه اول (MVP) |

### نگاشت امتیاز به سطوح اولویت URD (اسلاید ۱۵۳ جزوه درس)
- **امتیاز ≥ 70:** `نیاز اجباری` (Must-have) — این امکان **باید** در سیستم نهایی وجود داشته باشد.
- **امتیاز 61 تا 69.9:** `نیاز مطلوب` (Should-have) — بهتر است در سیستم وجود داشته باشد مگر آنکه هزینه آن بسیار بالا باشد.
- **امتیاز 56 تا 60.9:** `نیاز اختیاری` (Could-have) — می‌تواند در سیستم وجود داشته باشد.
- **امتیاز < 56:** `بهینه‌سازی آینده` (Won't-have v1) — برای نسخه‌های آتی برنامه‌ریزی می‌شود.

## ۳. جدول کامل امتیازدهی و اولویت‌بندی نیازمندی‌ها

| رتبه | کد | عنوان نیازمندی | نوع | QFD | تعداد پست | تقاضا (۳۵٪) | شدت درد (۲۵٪) | ارزش آموزشی (۲۵٪) | امکان‌پذیری (۱۵٪) | **امتیاز نهایی** | اولویت URD | Story Points |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `REQ-04` | پایداری نرم‌افزار، رفع باگ‌های رابط کاربری و همگام‌سازی مطمئن | غیرعملکردی | مورد انتظار | 436 | 100.0 | 88.6 | 88 | 74 | **90.25** | نیاز اجباری | 8 |
| 2 | `REQ-07` | مسیر یادگیری استاندارد CEFR و عمق محتوا برای سطوح پیشرفته | دامنه | عادی | 396 | 93.6 | 52.5 | 95 | 62 | **78.93** | نیاز اجباری | 13 |
| 3 | `REQ-03` | مکانیزم منصفانه استریک (Streak) و محافظت در برابر از دست رفتن تصادفی | عملکردی | عادی | 266 | 70.9 | 58.5 | 76 | 90 | **71.94** | نیاز اجباری | 5 |
| 4 | `REQ-01` | مدل تمرین بدون محدودیت تنبیهی (حذف سیستم انرژی/قلب محدودکننده) | عملکردی | عادی | 221 | 62.1 | 43.6 | 95 | 92 | **70.19** | نیاز اجباری | 5 |
| 5 | `REQ-08` | مرور هوشمند با تکرار فاصله‌دار (SRS) و بانک واژگان شخصی | عملکردی | هیجان‌انگیز | 136 | 45.4 | 61.3 | 93 | 82 | **66.77** | نیاز مطلوب | 8 |
| 6 | `REQ-13` | امنیت حساب کاربری، پشتیبانی پاسخگو و بازیابی اطلاعات | غیرعملکردی | مورد انتظار | 112 | 39.7 | 75.9 | 82 | 84 | **65.97** | نیاز مطلوب | 5 |
| 7 | `REQ-02` | توضیحات شفاف گرامر و یادداشت‌های آموزشی ساختاریافته | دامنه | عادی | 88 | 35.0 | 68.6 | 96 | 78 | **65.1** | نیاز مطلوب | 8 |
| 8 | `REQ-05` | تشخیص دقیق گفتار (ASR) و کیفیت بالای تلفظ صوتی بومی | غیرعملکردی | مورد انتظار | 92 | 35.6 | 65.9 | 94 | 58 | **61.14** | نیاز مطلوب | 13 |
| 9 | `REQ-09` | رقابت سالم در لیگ‌ها، مقابله با تقلب (XP Farming) و امکان خصوصی‌سازی | عملکردی | عادی | 157 | 49.6 | 52.7 | 70 | 86 | **60.93** | نیاز اختیاری | 5 |
| 10 | `REQ-10` | حالت تایپ آزاد پاسخ، دسترسی‌پذیری و سفارشی‌سازی رابط کاربری | غیرعملکردی | عادی | 84 | 33.4 | 58.8 | 84 | 88 | **60.59** | نیاز اختیاری | 5 |
| 11 | `REQ-14` | تعامل اجتماعی هدفمند (گروه‌های مطالعه و تمرین با دوستان) | عملکردی | هیجان‌انگیز | 164 | 51.1 | 54.4 | 68 | 80 | **60.48** | نیاز اختیاری | 5 |
| 12 | `REQ-06` | کنترل کیفیت محتوای هوش مصنوعی و تمرین مکالمه تعاملی دقیق | عملکردی | هیجان‌انگیز | 121 | 42.5 | 54.3 | 90 | 55 | **59.2** | نیاز اختیاری | 13 |
| 13 | `REQ-12` | پشتیبانی از خط‌های غیرلاتین، راست‌به‌چپ (RTL) و تمرین نوشتاری الفبا | دامنه | مورد انتظار | 81 | 33.1 | 52.5 | 89 | 76 | **58.36** | نیاز اختیاری | 8 |
| 14 | `REQ-11` | پشتیبانی واقعی از حالت آفلاین و دانلود بسته‌های درسی | غیرعملکردی | هیجان‌انگیز | 15 | 15.8 | 71.3 | 85 | 68 | **54.81** | بهینه‌سازی آینده | 8 |

## ۴. شواهد نمونه از پست‌های واقعی کاربران `r/duolingo`

### 1. REQ-04 — پایداری نرم‌افزار، رفع باگ‌های رابط کاربری و همگام‌سازی مطمئن (امتیاز: 90.25)
- **تعداد پست مرتبط:** 436 | **نسبت نارضایتی/باگ:** 96.8٪ | **مجموع نظرات:** 3516
  - [2026-11-24] «NINE HUNDRED GEMS FOR A STREAK FREEZE?? SINCE WHEN?!» (Score: 1117, Comments: 163) — [مشاهده پست](https://www.reddit.com/r/duolingo/comments/1y4qf2t/nine_hundred_gems_for_a_streak_freeze_since_when/)
  - [2026-09-15] «All 39 of these at the same time, every day, for 2+ years. Ranked by how much I actually learned.» (Score: 438, Comments: 150) — [مشاهده پست](https://www.reddit.com/r/duolingo/comments/1wgzv2m/all_39_of_these_at_the_same_time_every_day_for_2/)

### 2. REQ-07 — مسیر یادگیری استاندارد CEFR و عمق محتوا برای سطوح پیشرفته (امتیاز: 78.93)
- **تعداد پست مرتبط:** 396 | **نسبت نارضایتی/باگ:** 50.0٪ | **مجموع نظرات:** 4213
  - [2026-09-15] «All 39 of these at the same time, every day, for 2+ years. Ranked by how much I actually learned.» (Score: 438, Comments: 150) — [مشاهده پست](https://www.reddit.com/r/duolingo/comments/1wgzv2m/all_39_of_these_at_the_same_time_every_day_for_2/)
  - [2026-10-06] «People who think Duolingo alone will help them become fluent in a language are fools, and those who don't use Duolingo because they think it won't help them learn a language are even bigger fools.» (Score: 448, Comments: 125) — [مشاهده پست](https://www.reddit.com/r/duolingo/comments/1wz3v8o/people_who_think_duolingo_alone_will_help_them/)

### 3. REQ-03 — مکانیزم منصفانه استریک (Streak) و محافظت در برابر از دست رفتن تصادفی (امتیاز: 71.94)
- **تعداد پست مرتبط:** 266 | **نسبت نارضایتی/باگ:** 58.6٪ | **مجموع نظرات:** 3408
  - [2026-11-24] «NINE HUNDRED GEMS FOR A STREAK FREEZE?? SINCE WHEN?!» (Score: 1117, Comments: 163) — [مشاهده پست](https://www.reddit.com/r/duolingo/comments/1y4qf2t/nine_hundred_gems_for_a_streak_freeze_since_when/)
  - [2026-10-06] «People who think Duolingo alone will help them become fluent in a language are fools, and those who don't use Duolingo because they think it won't help them learn a language are even bigger fools.» (Score: 448, Comments: 125) — [مشاهده پست](https://www.reddit.com/r/duolingo/comments/1wz3v8o/people_who_think_duolingo_alone_will_help_them/)

### 4. REQ-01 — مدل تمرین بدون محدودیت تنبیهی (حذف سیستم انرژی/قلب محدودکننده) (امتیاز: 70.19)
- **تعداد پست مرتبط:** 221 | **نسبت نارضایتی/باگ:** 39.8٪ | **مجموع نظرات:** 1880
  - [2026-11-24] «Obligatory “I’ve had enough now” post» (Score: 362, Comments: 112) — [مشاهده پست](https://www.reddit.com/r/duolingo/comments/1y4ip51/obligatory_ive_had_enough_now_post/)
  - [2026-09-16] «Ready to cancel super family - Junior's Ducking Toy Hunt» (Score: 230, Comments: 55) — [مشاهده پست](https://www.reddit.com/r/duolingo/comments/1widw6w/ready_to_cancel_super_family_juniors_ducking_toy/)

### 5. REQ-08 — مرور هوشمند با تکرار فاصله‌دار (SRS) و بانک واژگان شخصی (امتیاز: 66.77)
- **تعداد پست مرتبط:** 136 | **نسبت نارضایتی/باگ:** 59.6٪ | **مجموع نظرات:** 1866
  - [2026-09-15] «All 39 of these at the same time, every day, for 2+ years. Ranked by how much I actually learned.» (Score: 438, Comments: 150) — [مشاهده پست](https://www.reddit.com/r/duolingo/comments/1wgzv2m/all_39_of_these_at_the_same_time_every_day_for_2/)
  - [2026-10-06] «People who think Duolingo alone will help them become fluent in a language are fools, and those who don't use Duolingo because they think it won't help them learn a language are even bigger fools.» (Score: 448, Comments: 125) — [مشاهده پست](https://www.reddit.com/r/duolingo/comments/1wz3v8o/people_who_think_duolingo_alone_will_help_them/)

### 6. REQ-13 — امنیت حساب کاربری، پشتیبانی پاسخگو و بازیابی اطلاعات (امتیاز: 65.97)
- **تعداد پست مرتبط:** 112 | **نسبت نارضایتی/باگ:** 79.5٪ | **مجموع نظرات:** 894
  - [2026-11-24] «Obligatory “I’ve had enough now” post» (Score: 362, Comments: 112) — [مشاهده پست](https://www.reddit.com/r/duolingo/comments/1y4ip51/obligatory_ive_had_enough_now_post/)
  - [2026-10-25] «Duolingo impersonating users (after uninstalling the app)» (Score: 249, Comments: 13) — [مشاهده پست](https://www.reddit.com/r/duolingo/comments/1xfdfgw/duolingo_impersonating_users_after_uninstalling/)

### 7. REQ-02 — توضیحات شفاف گرامر و یادداشت‌های آموزشی ساختاریافته (امتیاز: 65.1)
- **تعداد پست مرتبط:** 88 | **نسبت نارضایتی/باگ:** 69.3٪ | **مجموع نظرات:** 1166
  - [2026-09-15] «All 39 of these at the same time, every day, for 2+ years. Ranked by how much I actually learned.» (Score: 438, Comments: 150) — [مشاهده پست](https://www.reddit.com/r/duolingo/comments/1wgzv2m/all_39_of_these_at_the_same_time_every_day_for_2/)
  - [2026-11-24] «One Issue Is Ruining Duolingo for German Learners» (Score: 429, Comments: 93) — [مشاهده پست](https://www.reddit.com/r/duolingo/comments/1y4f7ty/one_issue_is_ruining_duolingo_for_german_learners/)

### 8. REQ-05 — تشخیص دقیق گفتار (ASR) و کیفیت بالای تلفظ صوتی بومی (امتیاز: 61.14)
- **تعداد پست مرتبط:** 92 | **نسبت نارضایتی/باگ:** 65.2٪ | **مجموع نظرات:** 1020
  - [2026-09-15] «All 39 of these at the same time, every day, for 2+ years. Ranked by how much I actually learned.» (Score: 438, Comments: 150) — [مشاهده پست](https://www.reddit.com/r/duolingo/comments/1wgzv2m/all_39_of_these_at_the_same_time_every_day_for_2/)
  - [2026-11-24] «Obligatory “I’ve had enough now” post» (Score: 362, Comments: 112) — [مشاهده پست](https://www.reddit.com/r/duolingo/comments/1y4ip51/obligatory_ive_had_enough_now_post/)
