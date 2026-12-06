"""
Configuration and Requirement Taxonomy for r/duolingo 4-Month Requirements Elicitation.

Aligned with Software Engineering Course Slides (Dr. Ali Taei Zadeh, University of Qom):
- Data-driven Software Engineering (Slide 26)
- QFD Classification: Normal / Expected / Exciting (Slide 36)
- Requirement Types: Functional / Non-Functional / Domain (Slides 135-139)
- URD Priority Tiers: Mandatory / Desirable / Optional / Future Enhancement (Slide 153)
"""

from dataclasses import dataclass, field
from typing import Dict, List

SUBREDDIT = "duolingo"
LOOKBACK_DAYS = 120  # 4 months (4 * 30 days)
ARCTIC_SHIFT_ENDPOINT = "https://arctic-shift.photon-reddit.com/api/posts/search"
DEFAULT_USER_AGENT = (
    "LanguageLearningRequirementsResearch/1.0 (Academic SE Assignment; r/duolingo analysis)"
)

# Default Weighted Scoring Formula (must sum to 1.0)
SCORING_WEIGHTS: Dict[str, float] = {
    "reddit_demand": 0.35,      # Empirical frequency & engagement in r/duolingo (4 months)
    "pain_severity": 0.25,      # Intensity of user frustration, bugs, or churn signals
    "educational_value": 0.25,  # Pedagogical & business impact for language learners
    "feasibility": 0.15,        # Technical feasibility & effort efficiency
}

# Negative sentiment / pain-point lexical cues (used to measure urgency & churn risk)
PAIN_KEYWORDS: List[str] = [
    "bug", "broken", "glitch", "crash", "annoying", "hate", "worst", "terrible",
    "frustrat", "useless", "unusable", "cancel", "unsubscribe", "quit", "delete",
    "greedy", "paywall", "scam", "ruined", "wrong", "error", "issue", "problem",
    "stuck", "freeze", "lost", "missing", "removed", "bring back", "please fix",
    "why did they", "doesn't work", "doesnt work", "not working", "can't", "cant",
    "unfair", "garbage", "awful", "horrible", "stupid", "complaint", "angry",
    "disappointed", "stopped working", "misleading", "inaccurate", "mistranslat",
]

# Feature-request / explicit demand lexical cues
REQUEST_KEYWORDS: List[str] = [
    "wish", "should add", "please add", "would love", "need a", "needs a",
    "bring back", "feature request", "suggestion", "idea", "option to",
    "toggle", "allow us", "want to be able", "if only", "why isn't there",
    "why is there no", "should have", "better if", "alternative",
]


@dataclass(frozen=True)
class RequirementDefinition:
    req_id: str
    title_fa: str
    title_en: str
    category: str          # Functional | Non-Functional | Domain
    category_fa: str       # عملکردی | غیرعملکردی | دامنه
    qfd_type: str          # Normal | Expected | Exciting
    qfd_type_fa: str       # عادی | مورد انتظار | هیجان‌انگیز
    epic_fa: str
    description_fa: str
    user_story_fa: str
    story_points: int
    estimated_hours: int
    educational_value: int  # 0-100 expert pedagogical & product score
    feasibility: int        # 0-100 technical feasibility (higher = easier to deliver reliably)
    sla_metric_fa: str
    patterns: List[str] = field(default_factory=list)


REQUIREMENT_CATALOG: List[RequirementDefinition] = [
    RequirementDefinition(
        req_id="REQ-01",
        title_fa="مدل تمرین بدون محدودیت تنبیهی (حذف سیستم انرژی/قلب محدودکننده)",
        title_en="Fair Practice Model Without Punitive Energy/Hearts Lockout",
        category="Functional",
        category_fa="عملکردی",
        qfd_type="Normal",
        qfd_type_fa="عادی",
        epic_fa="مدل دسترسی و یادگیری مستمر",
        description_fa=(
            "کاربران نسخه رایگان در حین یادگیری نباید به دلیل خطاهای طبیعی آموزشی از ادامه "
            "تمرین محروم شوند؛ سیستم باید تمرین نامحدود با بازخورد اصلاحی ارائه دهد و اشتراک "
            "پولی بر ارزش افزوده واقعی (نه تنبیه خطا) متمرکز باشد."
        ),
        user_story_fa=(
            "به‌عنوان یک زبان‌آموز، می‌خواهم بدون ترس از تمام شدن قلب یا انرژی بتوانم خطا کنم "
            "و تمرین‌هایم را ادامه دهم تا انگیزه یادگیری‌ام حفظ شود."
        ),
        story_points=5,
        estimated_hours=24,
        educational_value=95,
        feasibility=92,
        sla_metric_fa="دسترسی ۱۰۰٪ به تمرین پایه روزانه بدون قفل شدن پس از خطا",
        patterns=[
            r"\bhearts?\b", r"\benergy\b", r"\bbattery\b", r"\bpaywall\b",
            r"\bsuper\b", r"\bfree\s+version\b", r"\bsubscription\b",
            r"\bads?\b", r"\bmonetiz", r"\bgreedy\b", r"\bcharge[ds]?\b",
            r"\brefund\b", r"\bfamily\s+plan\b", r"\bmax\b.*\bprice\b",
        ],
    ),
    RequirementDefinition(
        req_id="REQ-02",
        title_fa="توضیحات شفاف گرامر و یادداشت‌های آموزشی ساختاریافته",
        title_en="Structured Grammar Explanations & Lesson Guidebooks",
        category="Domain",
        category_fa="دامنه",
        qfd_type="Normal",
        qfd_type_fa="عادی",
        epic_fa="عمق آموزشی و استانداردهای زبانی",
        description_fa=(
            "پیش از شروع هر درس و هنگام بروز خطا، سیستم باید توضیح دقیق و بومی‌سازی‌شده درباره "
            "قواعد دستوری، صرف افعال و تفاوت‌های کاربردی ارائه دهد تا کاربر صرفاً حفظ نکند بلکه "
            "ساختار زبان را درک کند."
        ),
        user_story_fa=(
            "به‌عنوان یک زبان‌آموز، می‌خواهم برای هر درس راهنمای گرامری شفاف و توضیح دلیل غلط "
            "بودن پاسخ‌هایم را ببینم تا اشتباهات مشابه را تکرار نکنم."
        ),
        story_points=8,
        estimated_hours=40,
        educational_value=96,
        feasibility=78,
        sla_metric_fa="پوشش ۱۰۰٪ قواعد گرامری برای هر واحد درسی سطح A1 تا B2",
        patterns=[
            r"\bgrammar\b", r"\bexplain\b", r"\bexplanation", r"\bwhy\s+is\s+(this|it)\s+wrong",
            r"\bguidebook", r"\bconjugat", r"\btense[s]?\b", r"\bgender\b",
            r"\bsentence\s+discussion", r"\bforums?\b", r"\bnotes?\b", r"\bwrong\s+answer",
            r"\btranslation\b", r"\bmistranslat", r"\bcorrect\s+answer",
        ],
    ),
    RequirementDefinition(
        req_id="REQ-03",
        title_fa="مکانیزم منصفانه استریک (Streak) و محافظت در برابر از دست رفتن تصادفی",
        title_en="Fair Streak Mechanics & Anti-Anxiety Progress Protection",
        category="Functional",
        category_fa="عملکردی",
        qfd_type="Normal",
        qfd_type_fa="عادی",
        epic_fa="بازی‌وارسازی سالم و حفظ انگیزه",
        description_fa=(
            "ثبت پیشرفت روزانه باید با در نظر گرفتن منطقه زمانی کاربر، امکان استراحت هفتگی "
            "برنامه‌ریزی‌شده، و جلوگیری از باگ‌های صفر شدن ناگهانی استریک یا Friend Streak طراحی شود."
        ),
        user_story_fa=(
            "به‌عنوان یک زبان‌آموز پیوسته، می‌خواهم استریک من با در نظر گرفتن منطقه زمانی واقعی "
            "و امکان بازیابی خطای سیستمی ثبت شود تا دچار اضطراب و دلسردی نشوم."
        ),
        story_points=5,
        estimated_hours=20,
        educational_value=76,
        feasibility=90,
        sla_metric_fa="دقت ۹۹.۹٪ همگام‌سازی منطقه زمانی و ثبت روزانه بدون از دست رفتن داده",
        patterns=[
            r"\bstreak\b", r"\bstreak\s+freeze", r"\bfriend\s+streak", r"\blost\s+my\s+streak",
            r"\bday\s+streak", r"\brestore\s+streak", r"\btimezone\b", r"\bquest[s]?\b",
            r"\bmonthly\s+badge", r"\bmidnight\b",
        ],
    ),
    RequirementDefinition(
        req_id="REQ-04",
        title_fa="پایداری نرم‌افزار، رفع باگ‌های رابط کاربری و همگام‌سازی مطمئن",
        title_en="Application Stability, UI Layout Integrity & Reliable Sync",
        category="Non-Functional",
        category_fa="غیرعملکردی",
        qfd_type="Expected",
        qfd_type_fa="مورد انتظار",
        epic_fa="کیفیت فنی، کارایی و قابلیت اطمینان",
        description_fa=(
            "اپلیکیشن باید بدون کرش، فریز شدن صفحه، به‌هم‌ریختگی ابعاد در دستگاه‌های مختلف "
            "و خطای همگام‌سازی پیشرفت بین وب و موبایل عمل کند."
        ),
        user_story_fa=(
            "به‌عنوان یک کاربر موبایل و وب، می‌خواهم درس‌ها بدون خطای بارگذاری، پرش صفحه یا از "
            "بین رفتن امتیاز پایان درس اجرا و همگام‌سازی شوند."
        ),
        story_points=8,
        estimated_hours=44,
        educational_value=88,
        feasibility=74,
        sla_metric_fa="دسترس‌پذیری >= 99.5%، نرخ کرش < 0.2% و زمان پاسخ‌دهی <= 2 ثانیه",
        patterns=[
            r"\bbug[s]?\b", r"\bglitch", r"\bcrash", r"(?<!streak\s)\bfreez(ing|es|ed)\b",
            r"\bstuck\b", r"\bnot\s+loading\b", r"\bnot\s+working\b", r"\bdoesn't\s+work\b",
            r"\bbroken\b", r"\bsizing\s+issue", r"\b(blank|white|black|frozen)\s+screen\b",
            r"\bsync\b", r"\bupdate\b.*\bbroke", r"\berror\b", r"\blag(ging|gy)?\b",
        ],
    ),
    RequirementDefinition(
        req_id="REQ-05",
        title_fa="تشخیص دقیق گفتار (ASR) و کیفیت بالای تلفظ صوتی بومی",
        title_en="Accurate Speech Recognition (ASR) & Natural Native Audio",
        category="Non-Functional",
        category_fa="غیرعملکردی",
        qfd_type="Expected",
        qfd_type_fa="مورد انتظار",
        epic_fa="مهارت‌های شنیداری و گفتاری",
        description_fa=(
            "موتور تشخیص گفتار باید لهجه‌های مختلف زبان‌آموزان را به‌درستی تشخیص دهد، بدون خطای "
            "کاذب در تلفظ اعداد یا کلمات کوتاه، و فایل‌های صوتی درس‌ها باید با صدای طبیعی و واضح "
            "گویندگان بومی یا TTS باکیفیت همراه با حالت آهسته باشد."
        ),
        user_story_fa=(
            "به‌عنوان یک زبان‌آموز، می‌خواهم تمرین‌های گفتاری صدای مرا دقیق تشخیص دهند و تلفظ "
            "کلمات را با صدای طبیعی و قابل تنظیم سرعت بشنوم."
        ),
        story_points=13,
        estimated_hours=64,
        educational_value=94,
        feasibility=58,
        sla_metric_fa="دقت تشخیص گفتار (ASR Accuracy) >= 92% و تاخیر ارزیابی صوت <= 1.5 ثانیه",
        patterns=[
            r"\bspeaking\b", r"\bmicrophone\b", r"\bmic\b", r"\bpronunciat",
            r"\baudio\b", r"\bvoice\b", r"\blistening\b", r"\bspeech\b",
            r"\bhear\b", r"\bsound\b", r"\btts\b", r"\baccent\b", r"\brobot(ic)?\s+voice",
        ],
    ),
    RequirementDefinition(
        req_id="REQ-06",
        title_fa="کنترل کیفیت محتوای هوش مصنوعی و تمرین مکالمه تعاملی دقیق",
        title_en="Quality-Assured AI Content & Interactive Conversation Practice",
        category="Functional",
        category_fa="عملکردی",
        qfd_type="Exciting",
        qfd_type_fa="هیجان‌انگیز",
        epic_fa="یادگیری هوشمند و مکالمه تعاملی",
        description_fa=(
            "تولید محتوای آموزشی یا مکالمه با هوش مصنوعی باید از فیلتر اعتبارسنجی زبان‌شناسی "
            "عبور کند تا جملات غیرطبیعی یا ترجمه‌های غلط به کاربر نشان داده نشود، و امکان مکالمه "
            "سناریومحور با تصحیح آنی در دسترس باشد."
        ),
        user_story_fa=(
            "به‌عنوان یک زبان‌آموز سطح متوسط، می‌خواهم در سناریوهای واقعی با یک هم‌صحبت هوشمند "
            "تمرین کنم که جملات طبیعی تولید کرده و اشتباهاتم را دقیق اصلاح کند."
        ),
        story_points=13,
        estimated_hours=72,
        educational_value=90,
        feasibility=55,
        sla_metric_fa="نرخ خطای محتوایی بازبینی‌شده < 1% و زمان پاسخ مکالمه <= 3 ثانیه",
        patterns=[
            r"\bai\b", r"\bai[- ]generated", r"\bvideo\s+call", r"\blily\b",
            r"\broleplay\b", r"\bduolingo\s+max\b", r"\bexplain\s+my\s+answer",
            r"\bchatbot\b", r"\bconversation\b", r"\bhuman\s+teacher", r"\bslop\b",
        ],
    ),
    RequirementDefinition(
        req_id="REQ-07",
        title_fa="مسیر یادگیری استاندارد CEFR و عمق محتوا برای سطوح پیشرفته",
        title_en="CEFR-Aligned Curriculum Depth & Advanced Language Tracks",
        category="Domain",
        category_fa="دامنه",
        qfd_type="Normal",
        qfd_type_fa="عادی",
        epic_fa="عمق آموزشی و استانداردهای زبانی",
        description_fa=(
            "سرفصل‌های آموزشی باید منطبق با استاندارد بین‌المللی CEFR (از A1 تا C1) طراحی شوند، "
            "تعیین سطح دقیق در شروع داشته باشند و برای زبان‌های کمتر رایج نیز محتوای عمیق و "
            "غیرتکراری فراهم کنند."
        ),
        user_story_fa=(
            "به‌عنوان یک زبان‌آموز هدفمند، می‌خواهم بدانم دقیقاً در چه سطحی از استاندارد CEFR "
            "هستم و درس‌هایم به‌جای تکرار جملات بی‌معنی، مرا به تسلط واقعی نزدیک کنند."
        ),
        story_points=13,
        estimated_hours=80,
        educational_value=95,
        feasibility=62,
        sla_metric_fa="انطباق ۱۰۰٪ سرفصل‌ها با سطوح CEFR و آزمون تعیین سطح با دقت >= 90%",
        patterns=[
            r"\bcefr\b", r"\bscore\b.*\b(a1|a2|b1|b2|c1)\b", r"\bfluent\b", r"\bfluency\b",
            r"\bcourse\b", r"\bcurriculum\b", r"\btree\b", r"\bpath\b", r"\bunit[s]?\b",
            r"\bsection[s]?\b", r"\badvanced\b", r"\bintermediate\b", r"\brepetitive\b",
            r"\bspanish\b", r"\bfrench\b", r"\bjapanese\b", r"\bgerman\b", r"\bkorean\b",
            r"\bchinese\b", r"\barabic\b", r"\brussian\b", r"\bchess\b", r"\bmusic\b",
        ],
    ),
    RequirementDefinition(
        req_id="REQ-08",
        title_fa="مرور هوشمند با تکرار فاصله‌دار (SRS) و بانک واژگان شخصی",
        title_en="Spaced Repetition System (SRS), Mistake Review & Personal Vocab Bank",
        category="Functional",
        category_fa="عملکردی",
        qfd_type="Exciting",
        qfd_type_fa="هیجان‌انگیز",
        epic_fa="تثبیت حافظه و یادگیری تطبیقی",
        description_fa=(
            "سیستم باید واژگان و اشتباهات هر کاربر را ذخیره کرده و با الگوریتم تکرار فاصله‌دار "
            "(Spaced Repetition) در زمان بهینه یادآوری کند و امکان مشاهده فهرست لغات آموخته‌شده "
            "و فلش‌کارت اختصاصی را بدهد."
        ),
        user_story_fa=(
            "به‌عنوان یک زبان‌آموز، می‌خواهم تمام لغات جدید و اشتباهاتم در یک بانک شخصی ذخیره "
            "شوند و سیستم بر اساس منحنی فراموشی آن‌ها را برایم مرور کند."
        ),
        story_points=8,
        estimated_hours=42,
        educational_value=93,
        feasibility=82,
        sla_metric_fa="بهبود نرخ یادآوری واژگان پس از ۳۰ روز به >= 80%",
        patterns=[
            r"\bvocab(ulary)?\b", r"\bwords?\b.*\blearn", r"\bflashcard", r"\banki\b",
            r"\breview\b", r"\bmistake[s]?\b", r"\bpractice\s+hub", r"\bspaced\s+repetition",
            r"\bmemory\b", r"\bforget", r"\bretain", r"\bword\s+list", r"\bdictionary\b",
        ],
    ),
    RequirementDefinition(
        req_id="REQ-09",
        title_fa="رقابت سالم در لیگ‌ها، مقابله با تقلب (XP Farming) و امکان خصوصی‌سازی",
        title_en="Fair Leagues, Anti-Bot XP Integrity & Opt-Out Privacy Toggle",
        category="Functional",
        category_fa="عملکردی",
        qfd_type="Normal",
        qfd_type_fa="عادی",
        epic_fa="بازی‌وارسازی سالم و حفظ انگیزه",
        description_fa=(
            "جدول امتیازات (Leaderboard) باید مکانیزم تشخیص ربات و تقلب XP داشته باشد و کاربر "
            "بتواند با یک کلیک بدون از دست دادن ویژگی‌های اجتماعی، رقابت لیگ را غیرفعال کند."
        ),
        user_story_fa=(
            "به‌عنوان یک زبان‌آموز، می‌خواهم در لیگ‌ها فقط با کاربران واقعی رقابت کنم و هر زمان "
            "تمایل داشتم بتوانم حالت رقابتی را خاموش کنم تا تمرکزم روی یادگیری باشد."
        ),
        story_points=5,
        estimated_hours=24,
        educational_value=70,
        feasibility=86,
        sla_metric_fa="تشخیص و فیلتر >= 95% الگوی کسب امتیاز غیرعادی (Bot/Farming)",
        patterns=[
            r"\bleague[s]?\b", r"\bleaderboard", r"\bdiamond\b", r"\bxp\b",
            r"\bcheat", r"\bbot[s]?\b", r"\bfarming\b", r"\bprivate\b",
            r"\btournament\b", r"\bmatch\s+madness", r"\bdouble\s+xp", r"\bboost\b",
        ],
    ),
    RequirementDefinition(
        req_id="REQ-10",
        title_fa="حالت تایپ آزاد پاسخ، دسترسی‌پذیری و سفارشی‌سازی رابط کاربری",
        title_en="Free-Typing Mode, Accessibility & Customizable UX Controls",
        category="Non-Functional",
        category_fa="غیرعملکردی",
        qfd_type="Normal",
        qfd_type_fa="عادی",
        epic_fa="کاربردپذیری و تجربه کاربری (UX)",
        description_fa=(
            "کاربر باید بتواند به‌جای انتخاب اجباری از بانک کلمات (Word Bank)، پاسخ را با صفحه‌کلید "
            "تایپ کند، انیمیشن‌های اضافه را غیرفعال کند و حالت تاریک یا اندازه فونت مناسب را انتخاب نماید."
        ),
        user_story_fa=(
            "به‌عنوان یک کاربر پیشرفته یا دارای نیازهای دسترس‌پذیری، می‌خواهم پاسخ‌ها را خودم "
            "تایپ کنم و اندازه فونت، تم رنگی و انیمیشن‌های صفحه را تنظیم کنم."
        ),
        story_points=5,
        estimated_hours=26,
        educational_value=84,
        feasibility=88,
        sla_metric_fa="انطباق کامل با WCAG 2.1 AA و نرخ تکمیل کار بدون راهنما >= 95%",
        patterns=[
            r"\bword\s+bank\b", r"\btyping\b", r"\bkeyboard\b", r"\bdark\s+mode\b",
            r"\bfont\b", r"\banimation", r"\bui\b", r"\bux\b", r"\bdesign\b",
            r"\binterface\b", r"\baccessibility\b", r"\bwidget\b", r"\bnotification",
        ],
    ),
    RequirementDefinition(
        req_id="REQ-11",
        title_fa="پشتیبانی واقعی از حالت آفلاین و دانلود بسته‌های درسی",
        title_en="True Offline Learning Mode & Downloadable Lesson Packs",
        category="Non-Functional",
        category_fa="غیرعملکردی",
        qfd_type="Exciting",
        qfd_type_fa="هیجان‌انگیز",
        epic_fa="کیفیت فنی، کارایی و قابلیت اطمینان",
        description_fa=(
            "امکان دانلود یک واحد کامل یا مجموعه درس‌ها (شامل فایل صوتی) برای مطالعه در سفر، "
            "مترو یا محیط‌های بدون اینترنت و همگام‌سازی خودکار پیشرفت پس از اتصال مجدد."
        ),
        user_story_fa=(
            "به‌عنوان کاربری که در مسیر رفت‌وآمد بدون اینترنت مطالعه می‌کنم، می‌خواهم درس‌ها را "
            "از قبل دانلود کنم و به‌صورت آفلاین تمرین انجام دهم."
        ),
        story_points=8,
        estimated_hours=48,
        educational_value=85,
        feasibility=68,
        sla_metric_fa="اجرای ۱۰۰٪ درس‌های دانلودشده بدون اینترنت و همگام‌سازی خودکار زیر ۵ ثانیه پس از اتصال",
        patterns=[
            r"\boffline\b", r"\bdownload\b", r"\bflight\b", r"\bairplane\b",
            r"\bno\s+internet\b", r"\bwithout\s+internet\b", r"\bwifi\b", r"\bconnection\b",
        ],
    ),
    RequirementDefinition(
        req_id="REQ-12",
        title_fa="پشتیبانی از خط‌های غیرلاتین، راست‌به‌چپ (RTL) و تمرین نوشتاری الفبا",
        title_en="Non-Latin Scripts, RTL Support & Interactive Writing/Alphabet Drills",
        category="Domain",
        category_fa="دامنه",
        qfd_type="Expected",
        qfd_type_fa="مورد انتظار",
        epic_fa="عمق آموزشی و استانداردهای زبانی",
        description_fa=(
            "پشتیبانی بومی از نگارش راست‌به‌چپ (مانند فارسی و عربی) و خط‌های غیرلاتین (کانجی، "
            "هانگول، سیریلیک) همراه با تمرین ترسیم حروف، تفکیک اعراب/تلفظ و نمایش بدون خطای کاراکتر."
        ),
        user_story_fa=(
            "به‌عنوان یک زبان‌آموز خط‌های غیرلاتین یا کاربر فارسی‌زبان، می‌خواهم آموزش الفبا، "
            "تمرین نوشتن کاراکترها و چیدمان راست‌به‌چپ بدون به‌هم‌ریختگی در برنامه وجود داشته باشد."
        ),
        story_points=8,
        estimated_hours=45,
        educational_value=89,
        feasibility=76,
        sla_metric_fa="پشتیبانی ۱۰۰٪ Unicode BiDi/RTL و صفر خطای رندر کاراکتر در خط‌های غیرلاتین",
        patterns=[
            r"\bkanji\b", r"\bhiragana\b", r"\bkatakana\b", r"\bhanzi\b", r"\bhangul\b",
            r"\balphabet\b", r"\bscript\b", r"\bcharacter[s]?\b", r"\bwriting\b",
            r"\bpersian\b", r"\bfarsi\b", r"\barabic\b", r"\bhebrew\b", r"\brtl\b",
            r"\bcyrillic\b", r"\bpinyin\b", r"\bromaji\b",
        ],
    ),
    RequirementDefinition(
        req_id="REQ-13",
        title_fa="امنیت حساب کاربری، پشتیبانی پاسخگو و بازیابی اطلاعات",
        title_en="Account Security, Responsive Support & Data Recovery",
        category="Non-Functional",
        category_fa="غیرعملکردی",
        qfd_type="Expected",
        qfd_type_fa="مورد انتظار",
        epic_fa="امنیت، حریم خصوصی و پشتیبانی",
        description_fa=(
            "احراز هویت امن (۲ مرحله‌ای)، رمزنگاری داده‌های کاربر، حفاظت در برابر حذف یا سرقت "
            "حساب و سیستم تیکتینگ شفاف با زمان پاسخ‌دهی مشخص برای حل مشکلات اشتراک و پیشرفت."
        ),
        user_story_fa=(
            "به‌عنوان یک کاربر، می‌خواهم حساب کاربری من امن باشد و در صورت بروز مشکل در پرداخت "
            "یا از دست رفتن اطلاعات، پشتیبانی پاسخگو و پیگیری‌شدنی در دسترس باشد."
        ),
        story_points=5,
        estimated_hours=28,
        educational_value=82,
        feasibility=84,
        sla_metric_fa="رمزنگاری TLS 1.3 / AES-256 و زمان پاسخ اولیه تیکت پشتیبانی <= 24 ساعت",
        patterns=[
            r"\bsupport\b", r"\bticket\b", r"\baccount\b", r"\blogin\b", r"\blog\s*in\b",
            r"\bhacked\b", r"\bbanned\b", r"\bdeleted\b", r"\bemail\b", r"\bpassword\b",
            r"\bcustomer\s+service\b", r"\bprivacy\b", r"\bsecurity\b", r"\bdata\b",
        ],
    ),
    RequirementDefinition(
        req_id="REQ-14",
        title_fa="تعامل اجتماعی هدفمند (گروه‌های مطالعه و تمرین با دوستان)",
        title_en="Purposeful Social Learning (Study Groups & Collaborative Quests)",
        category="Functional",
        category_fa="عملکردی",
        qfd_type="Exciting",
        qfd_type_fa="هیجان‌انگیز",
        epic_fa="بازی‌وارسازی سالم و حفظ انگیزه",
        description_fa=(
            "ایجاد امکان تشکیل گروه‌های مطالعه کوچک، تبادل یادداشت آموزشی و چالش‌های تیمی "
            "مبتنی بر یادگیری واقعی (نه صرفاً ارسال نوتیفیکیشن تبلیغاتی)."
        ),
        user_story_fa=(
            "به‌عنوان یک زبان‌آموز، می‌خواهم با دوستانم در چالش‌های یادگیری مشترک شرکت کنم "
            "و پیشرفت واقعی هم را تشویق کنیم."
        ),
        story_points=5,
        estimated_hours=30,
        educational_value=68,
        feasibility=80,
        sla_metric_fa="افزایش نرخ ماندگاری ۳۰ روزه (Retention) کاربران عضو گروه مطالعه >= 20%",
        patterns=[
            r"\bfriend[s]?\b", r"\bfollow\b", r"\bclassroom\b", r"\bteacher\b",
            r"\bgroup\b", r"\bcommunity\b", r"\bclub[s]?\b", r"\bsocial\b",
            r"\bshare\b", r"\bstudy\s+buddy",
        ],
    ),
]


def classify_urd_priority(weighted_score: float) -> Dict[str, str]:
    """Map weighted score (0-100) to URD Priority Tiers from Slide 153."""
    if weighted_score >= 70.0:
        return {
            "tier_en": "Mandatory",
            "tier_fa": "نیاز اجباری",
            "moscow": "Must-have",
            "definition_fa": "این امکان باید در سیستم نهایی وجود داشته باشد.",
        }
    if weighted_score >= 61.0:
        return {
            "tier_en": "Desirable",
            "tier_fa": "نیاز مطلوب",
            "moscow": "Should-have",
            "definition_fa": "این امکان بهتر است در سیستم نهایی وجود داشته باشد مگر آنکه هزینه آن بسیار بالا باشد.",
        }
    if weighted_score >= 56.0:
        return {
            "tier_en": "Optional",
            "tier_fa": "نیاز اختیاری",
            "moscow": "Could-have",
            "definition_fa": "این امکان می‌تواند در سیستم وجود داشته باشد.",
        }
    return {
        "tier_en": "Future Enhancement",
        "tier_fa": "بهینه‌سازی آینده",
        "moscow": "Won't-have (v1)",
        "definition_fa": "بهینه‌سازی احتمالی برای نسخه‌های آتی محصول.",
    }
