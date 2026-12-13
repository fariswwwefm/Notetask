import re
import platform
from datetime import date

import pytesseract
from PIL import Image, ImageOps

# على ويندوز نحدد مسار البرنامج، وعلى لينكس (Docker/AWS) يكون في PATH
if platform.system() == "Windows":
    pytesseract.pytesseract.tesseract_cmd = (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )


def extract_text(image_file):
    img = Image.open(image_file)
    img = ImageOps.exif_transpose(img)
    img = img.convert("L")
    w, h = img.size
    if w < 1000:
        scale = 1000 / w
        img = img.resize((int(w * scale), int(h * scale)))

    eng = pytesseract.image_to_string(img, lang="eng")
    ara = pytesseract.image_to_string(img, lang="ara+eng")

    # إذا النسخة المختلطة فيها حروف عربية فعلاً، نعتمدها، غير كذا نعتمد الإنجليزي
    has_arabic = any("\u0600" <= c <= "\u06FF" for c in ara)
    return ara if has_arabic else eng


def _to_western_digits(text):
    table = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
    return text.translate(table)


def find_date(text):
    """يلتقط أول تاريخ في النص بصيغ شائعة، ويرجع date أو None."""
    text = _to_western_digits(text)

    # 2026-12-15 أو 2026/12/15
    m = re.search(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})", text)
    if m:
        y, mo, d = map(int, m.groups())
        try:
            return date(y, mo, d)
        except ValueError:
            pass

    # 15/12/2026 أو 15-12-2026
    m = re.search(r"(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})", text)
    if m:
        d, mo, y = map(int, m.groups())
        try:
            return date(y, mo, d)
        except ValueError:
            pass

# 12/15/26 أو 12/15/2026 (شهر/يوم/سنة، صيغة أمريكية)
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{2})\b", text)
    if m:
        a, b, yy = map(int, m.groups())
        y = 2000 + yy
        # إذا الأول أكبر من 12 فهو يوم، غير كذا نفترض شهر/يوم
        mo, d = (b, a) if a > 12 else (a, b)
        try:
            return date(y, mo, d)
        except ValueError:
            pass

    # 15 Dec 2026 أو Dec 15, 2026
    months = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
              "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}
    m = re.search(r"(\d{1,2})\s+([A-Za-z]{3})[a-z]*\.?,?\s+(\d{4})", text)
    if m and m.group(2).lower() in months:
        try:
            return date(int(m.group(3)), months[m.group(2).lower()], int(m.group(1)))
        except ValueError:
            pass
    m = re.search(r"([A-Za-z]{3})[a-z]*\.?\s+(\d{1,2}),?\s+(\d{4})", text)
    if m and m.group(1).lower() in months:
        try:
            return date(int(m.group(3)), months[m.group(1).lower()], int(m.group(2)))
        except ValueError:
            pass
    return None


def match_subject(text, subjects):
    """يطابق اسم أو رمز مادة مسجلة مع النص. يرجع id أو None."""
    low = text.lower()
    for s in subjects:
        if s["code"] and s["code"].lower() in low:
            return s["id"]
    for s in subjects:
        if s["name"].lower() in low:
            return s["id"]
    return None


def guess_title(text):
    """يختار أنسب سطر كعنوان: نظيف، بدون رموز كثيرة، وبطول معقول."""
    for line in text.splitlines():
        line = line.strip()
        if len(line) < 4 or len(line) > 60:
            continue
        # نتجاهل الأسطر اللي فيها رموز المتصفح أو المسارات
        if any(ch in line for ch in "_><|/\\"):
            continue
        letters = sum(c.isalpha() or c.isspace() for c in line)
        if letters / len(line) < 0.85:  # لازم أغلبه حروف
            continue
        # نتجاهل أسطر الواجهة
        low = line.lower()
        if any(w in low for w in ("due date", "attempts", "points", "word count",
                                  "contents", "details", "save and", "submit")):
            continue
        return line
    return ""
def guess_description(text, title=""):
    """يجمع الأسطر النظيفة (غير العنوان) كوصف مقترح."""
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if len(line) < 12 or line == title:
            continue
        if any(ch in line for ch in "_><|\\"):
            continue
        low = line.lower()
        if any(w in low for w in ("attempts", "word count", "save and",
                                  "submit", "contents", "details &",
                                  "due date", "points")):
            continue
        lines.append(line)
    return "\n".join(lines[:5])
def find_time(text):
    """يلتقط أول وقت مثل 5:00 PM أو 17:00. يرجع time أو None."""
    from datetime import time as dtime
    text = _to_western_digits(text)
    # 5:00 PM أو 5:00PM
    m = re.search(r"\b(\d{1,2}):(\d{2})\s*([AaPp])\.?[Mm]\b", text)
    if m:
        h, mi, ap = int(m.group(1)), int(m.group(2)), m.group(3).lower()
        if 1 <= h <= 12 and mi < 60:
            h = h % 12 + (12 if ap == "p" else 0)
            return dtime(h, mi)
    # 17:00 بنظام 24 ساعة
    m = re.search(r"\b([01]?\d|2[0-3]):([0-5]\d)\b", text)
    if m:
        return dtime(int(m.group(1)), int(m.group(2)))
    return None