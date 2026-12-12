import re
import platform
from datetime import date

import pytesseract
from PIL import Image

# على ويندوز نحدد مسار البرنامج، وعلى لينكس (Docker/AWS) يكون في PATH
if platform.system() == "Windows":
    pytesseract.pytesseract.tesseract_cmd = (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )


def extract_text(image_file):
    img = Image.open(image_file).convert("L")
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
    """أول سطر غير فاضي كعنوان مقترح."""
    for line in text.splitlines():
        line = line.strip()
        if len(line) >= 3:
            return line[:100]
    return ""