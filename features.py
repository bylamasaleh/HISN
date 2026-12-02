import re
from urllib.parse import urlparse

SUSPICIOUS_WORDS = [
    "login", "verify", "update", "secure", "account", "bank", "confirm",
    "signin", "password", "paypal", "wallet", "free", "bonus", "absher",
]
SHORTENERS = ["bit.ly", "tinyurl", "t.co", "goo.gl", "is.gd", "cutt.ly", "rb.gy"]
RISKY_TLDS = [".xyz", ".top", ".tk", ".ml", ".ga", ".cf", ".click", ".work", ".gq"]

FEATURE_NAMES = [
    "url_length", "host_length", "path_length", "num_dots", "num_hyphens",
    "num_digits", "num_special", "has_ip", "has_at",
    "num_subdomains", "suspicious_words", "is_shortener", "risky_tld",
    "has_double_slash_in_path", "digit_ratio",
]


TRUSTED_SUFFIXES = (".edu.sa", ".gov.sa", ".edu", ".gov")


def normalize(url: str) -> str:
    """نشيل http/https وwww عشان الصيغة تطابق الداتا اللي تدرّب عليها النموذج"""
    url = str(url).strip()
    url = re.sub(r"^\w+://", "", url)
    url = re.sub(r"^www\.", "", url, flags=re.I)
    return url


def get_host(url: str) -> str:
    clean = normalize(url)
    try:
        return (urlparse("http://" + clean).netloc or "").lower().split(":")[0]
    except ValueError:
        return ""


def is_trusted(url: str) -> bool:
    """دومينات تعليمية وحكومية (تسجيلها مقيّد، فنعتبرها موثوقة)"""
    host = get_host(url)
    return host.endswith(TRUSTED_SUFFIXES)


def extract_features(url: str) -> list:
    url = normalize(url)
    try:
        p = urlparse("http://" + url)
        host = (p.netloc or "").lower()
        path = p.path or ""
    except ValueError:
        host, path = "", ""

    host_no_port = host.split(":")[0]
    has_ip = int(bool(re.fullmatch(r"(\d{1,3}\.){3}\d{1,3}", host_no_port)))
    parts = host_no_port.split(".")
    low = url.lower()
    digits = sum(c.isdigit() for c in url)

    return [
        len(url),
        len(host),
        len(path),
        url.count("."),
        url.count("-"),
        digits,
        sum(not c.isalnum() for c in url),
        has_ip,
        int("@" in url),
        max(len(parts) - 2, 0),
        sum(w in low for w in SUSPICIOUS_WORDS),
        int(any(sh in host_no_port for sh in SHORTENERS)),
        int(any(host_no_port.endswith(t) for t in RISKY_TLDS)),
        int("//" in path),
        digits / max(len(url), 1),
    ]


# ---------- فحص الرسائل العربية (قواعد + استخراج الروابط) ----------
AR_PATTERNS = {
    "استعجال وتهديد": [r"خلال\s*\d+\s*ساع", r"سيتم\s*(إيقاف|تعليق|حظر|إلغاء)", r"آخر\s*تحذير", r"فوراً|فورا|عاجل"],
    "طلب بيانات حساسة": [r"رمز\s*التحقق", r"الرقم\s*السري", r"بيانات\s*(البطاقة|الحساب)", r"كلمة\s*المرور", r"رقم\s*الهوية"],
    "انتحال جهة": [r"أبشر|ابشر", r"نفاذ", r"البنك|مصرف", r"الراجحي|الأهلي|الرياض|الإنماء", r"سمسا|أرامكس|ناقل|البريد\s*السعودي", r"توصيل|شحنة|طرد"],
    "إغراء مالي": [r"ربحت|فزت", r"جائزة", r"استرداد\s*(مبلغ|المبلغ)", r"مبلغ\s*مستحق"],
    "طلب نقر على رابط": [r"اضغط|انقر|ادخل", r"عبر\s*الرابط|الرابط\s*التالي"],
}
URL_RE = re.compile(r"(https?://[^\s]+|www\.[^\s]+|\b[\w-]+(\.[\w-]+)+/[^\s]*)", re.I)


def analyze_message(text: str):
    """يرجع (قائمة الإشارات المكتشفة، الروابط الموجودة)"""
    hits = []
    for label, pats in AR_PATTERNS.items():
        if any(re.search(p, text) for p in pats):
            hits.append(label)
    urls = [m.group(0).rstrip(".,،؛)") for m in URL_RE.finditer(text)]
    return hits, urls


def explain_url(url: str):
    """مؤشرات مقروءة تشرح للمستخدم ليش الرابط مشبوه: (الاسم، هل رُصد، السبب)"""
    clean = normalize(url)
    host = get_host(url)
    low = clean.lower()
    words = [w for w in SUSPICIOUS_WORDS if w in low]
    subs = max(len(host.split(".")) - 2, 0)
    is_ip = bool(re.fullmatch(r"(\d{1,3}\.){3}\d{1,3}", host))
    return [
        ("عنوان IP بدل اسم الموقع", is_ip, "المواقع الرسمية تستخدم أسماء نطاق وليس أرقاماً."),
        ("رمز @ داخل الرابط", "@" in clean, "يُستخدم لإخفاء الوجهة الحقيقية للرابط."),
        ("كلمات خداع شائعة", bool(words), "وُجد في الرابط: " + "، ".join(words)),
        ("امتداد نطاق شائع في الاحتيال", any(host.endswith(t) for t in RISKY_TLDS), "امتدادات رخيصة يكثر استخدامها في التصيّد."),
        ("رابط مختصر", any(s in host for s in SHORTENERS), "الاختصار يخفي الوجهة الحقيقية."),
        ("نطاقات فرعية كثيرة", subs >= 3, "تُستخدم لتقليد اسم موقع معروف."),
        ("شرطات كثيرة في اسم الموقع", host.count("-") >= 3, "نمط شائع في المواقع المقلّدة."),
        ("رابط طويل جداً", len(clean) > 75, "الطول الزائد يخفي الجزء المهم من الرابط."),
    ]
