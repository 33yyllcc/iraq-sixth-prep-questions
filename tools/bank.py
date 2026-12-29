"""يقرا ملفات الأسئلة ويفحصها. بايثون فقط، بدون أي مكتبة.

شكل الملف مشروح بـ CONTRIBUTING.md، ومثاله بـ examples/example.txt
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUESTION_MAX, OPTION_MAX, WHY_MAX, WHY_MIN = 900, 200, 600, 10
OPTIONS_MIN, OPTIONS_MAX = 2, 4
QUESTIONS_MIN, QUESTIONS_MAX = 5, 20
LETTERS = "أبجد"
TEMPLATE_QUESTION = "نص السؤال؟"
HEADERS = {"المادة": "subject", "الفصل": "chapter", "الموضوع": "topic", "المصدر": "source",
           "الحالة": "status", "راجعها": "reviewer", "الكاتب": "author"}
DRAFT, REVIEWED, WRITTEN = "مسودة", "مراجعة", "كتبها مساهم"
READY = REVIEWED, WRITTEN  # اللي تدخل بملفات json. المسودة ما تدخل

_INVISIBLE = re.compile("[\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff\u0640]")
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_HEADER = re.compile(rf"^({'|'.join(HEADERS)})\s*:\s*(.*)$")
_QUESTION = re.compile(r"^(?:س|السؤال)\s*\d*\s*[:).\-]\s*(.*)$")
_OPTION = re.compile(r"^([أاإآبجد])\s*[).\-:]\s*(.*)$")
_ANSWER = re.compile(r"^(?:الجواب|الاجابة|الإجابة|جواب)(?: الصحيح| الصحيحة)?\s*:\s*(.*)$")
_BY = re.compile(r"^كتبه\s*:\s*(.*)$")
_NOTE = re.compile(r"^#\s*للمراجع\s*:")
_WHY = re.compile(r"^(?:الشرح|شرح|السبب)\s*:\s*(.*)$")
_POINTS_ELSEWHERE = re.compile(
    r"^(?:كل|جميع)\s+(?:ما\s|مما\s|الخيارات|الإجابات|الاجابات|الأجوبة)|^لا\s*شيء\s+مما|^[أبجد]\s*و\s*[أبجد]$")


def tidy(line: str) -> str:
    return " ".join(_INVISIBLE.sub("", line).replace("：", ":").split())


def same(text: str) -> str:
    """نص السؤال بدون حركات ولا همزات ولا علامات: حتى نلگى المكرر."""
    text = re.sub("[\u064b-\u0652]", "", tidy(text).translate(_DIGITS)).lower()
    text = re.sub("[أإآ]", "ا", text).replace("ى", "ي").replace("ة", "ه")
    return re.sub(r"[^\w]+", "", text)


def letter_place(text: str) -> int | None:
    found = re.match(r"^[(\[]?\s*([أاإآبجد])\s*(?:[)\].\-:]|$)", text)
    return LETTERS.index("أ" if found[1] in "أاإآ" else found[1]) if found else None


def parse(text: str) -> dict:
    """يحول الملف إلى معلومات وأسئلة، ويحفظ رقم سطر كل سؤال حتى نگول وين الغلط."""
    page = {**dict.fromkeys(HEADERS.values(), ""), "questions": [], "loose": [], "hidden": [], "notes": []}
    question, field = None, None
    for number, raw in enumerate(text.splitlines(), 1):
        line = tidy(raw)
        if line.startswith("#"):
            if _NOTE.match(line):
                page["notes"].append(number)
            hidden = _QUESTION.match(line.lstrip("# "))
            if hidden and hidden[1] not in ("", TEMPLATE_QUESTION):
                page["hidden"].append(number)
            continue
        if not line:
            continue
        if question is None and (found := _HEADER.match(line)):
            page[HEADERS[found[1]]] = found[2]
        elif found := _QUESTION.match(line):
            question = {"line": number, "q": found[1], "options": [], "letters": [], "answer": "", "why": "",
                        "by": ""}
            page["questions"].append(question)
            field = "q"
        elif question is None:
            page["loose"].append(number)
        elif found := _ANSWER.match(line):
            question["answer"], field = found[1], "answer"
        elif found := _WHY.match(line):
            question["why"], field = found[1], "why"
        elif found := _BY.match(line):
            question["by"], field = found[1], "by"
        elif field in ("q", "option") and (found := _OPTION.match(line)):
            question["options"].append(found[2])
            question["letters"].append(letter_place(found[1]))
            field = "option"
        elif field == "option":
            question["options"][-1] += " " + line
        else:
            question[field] = f"{question[field]} {line}".strip()
    return page


def check_question(item: dict) -> list[str]:
    errors, options = [], item["options"]
    if not item["q"]:
        errors.append("ماكو نص سؤال بعد «س:»")
    if len(item["q"]) > QUESTION_MAX:
        errors.append(f"السؤال أطول من {QUESTION_MAX} حرف")
    if not OPTIONS_MIN <= len(options) <= OPTIONS_MAX:
        errors.append(f"عدد الخيارات {len(options)}، ولازم من {OPTIONS_MIN} إلى {OPTIONS_MAX}")
    elif item["letters"] != list(range(len(options))):
        errors.append("حروف الخيارات لازم بالترتيب: أ ثم ب ثم ج ثم د")
    if any(not option for option in options):
        errors.append("أكو خيار فارغ")
    if any(len(option) > OPTION_MAX for option in options):
        errors.append(f"أكو خيار أطول من {OPTION_MAX} حرف")
    filled = [" ".join(option.split()) for option in options if option]
    if len(set(filled)) != len(filled):
        errors.append("أكو خيارين متشابهين")
    if any(_POINTS_ELSEWHERE.search(option) for option in options):
        errors.append("لا تكتب «كل ما سبق» أو «أ و ب»: ترتيب الخيارات يتغير عند الطالب")
    right = letter_place(item["answer"])
    if right is None:
        errors.append("سطر «الجواب:» لازم بي حرف واحد: أ أو ب أو ج أو د")
    elif right >= len(options):
        errors.append(f"الجواب «{LETTERS[right]}» ما موجود بالخيارات")
    if len(item["why"]) < WHY_MIN:
        errors.append("اكتب «الشرح:» بجملة تبين ليش هذا الجواب صح")
    if len(item["why"]) > WHY_MAX:
        errors.append(f"الشرح أطول من {WHY_MAX} حرف")
    return errors


def curriculum() -> list[dict]:
    return json.loads((ROOT / "curriculum.json").read_text("utf-8"))["subjects"]


def check_place(page: dict, folder: str | None) -> list[str]:
    subject = next((one for one in curriculum() if one["name"] == page["subject"]), None)
    if not subject:
        return ["سطر «المادة:» ناقص أو متغير. رجعه مثل ما كان بأول الملف"]
    if folder is not None and subject["folder"] != folder:
        return [f"مادة الملف «{subject['name']}»، بس مكانه بمجلد {folder}"]
    chapter = next((one for one in subject["chapters"] if one["name"] == page["chapter"]), None)
    if not chapter:
        return ["سطر «الفصل:» ناقص أو متغير. رجعه مثل ما كان بأول الملف"]
    if page["topic"] not in [one["name"] for one in chapter["topics"]]:
        return ["سطر «الموضوع:» ناقص أو متغير. رجعه مثل ما كان بأول الملف"]
    return []


def check_state(page: dict) -> list[str]:
    """المسودة تبقى مسودة لحد ما يراجعها شخص ويكتب اسمه."""
    if not page["questions"]:
        return []
    if not page["status"] and not page["source"]:
        page["status"] = WRITTEN  # ملف كتبه مساهم من الصفر، بدون سطر «الحالة:»
        return []
    if page["status"] not in (DRAFT, REVIEWED, WRITTEN):
        return [f"سطر «الحالة:» لازم يكون «{DRAFT}» أو «{REVIEWED}» أو «{WRITTEN}»"]
    if page["status"] != WRITTEN and not page["source"]:
        return ["رجع سطر «المصدر:» مثل ما كان. لازم يبقى مكتوب منين جت المسودة"]
    if page["status"] == REVIEWED and not page["reviewer"]:
        return ["كتبت إنها مراجعة، فاكتب اسمك أو لقبك بسطر «راجعها:»"]
    if page["status"] == REVIEWED and page["notes"]:
        return [f"السطر {page['notes'][0]}: بعدها أكو ملاحظة للمراجع. تأكد منها وامسح سطرها"]
    return []


def check_text(text: str, folder: str | None = None) -> tuple[dict, list[str]]:
    page = parse(text)
    errors = check_place(page, folder) + check_state(page)
    if page["hidden"]:
        errors.append(f"السطر {page['hidden'][0]}: شيل علامة # من بداية أسطر السؤال، لأن السطر اللي يبدي بيها ما ينقرا")
    if page["loose"]:
        errors.append(f"السطر {page['loose'][0]}: كلام قبل أول سؤال. كل سؤال يبدي بـ «س:»")
    total = len(page["questions"])
    if total and not QUESTIONS_MIN <= total <= QUESTIONS_MAX:
        errors.append(f"بالملف {total} سؤال، ولازم من {QUESTIONS_MIN} إلى {QUESTIONS_MAX}")
    for place, item in enumerate(page["questions"], 1):
        errors += [f"السؤال {place} (السطر {item['line']}): {error}" for error in check_question(item)]
    return page, errors


def read_all(folder: Path) -> tuple[dict[str, dict], dict[str, list[str]]]:
    """كل ملفات البنك: صفحاتها، وأخطاء كل ملف. الملف اللي بعده بدون أسئلة سليم وينتظر كاتبه."""
    pages, errors, seen = {}, {}, {}
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        name = path.relative_to(folder).as_posix()
        if path.suffix != ".txt":
            errors[name] = ["ملفات الأسئلة لازم تنتهي بـ .txt"]
            continue
        try:
            page, found = check_text(path.read_text("utf-8-sig"), path.relative_to(folder).parts[0])
        except UnicodeDecodeError:
            errors[name] = ["الملف مو نص UTF-8. انسخ النص والصقه من جديد"]
            continue
        for place, item in enumerate(page["questions"], 1):
            key = same(item["q"])
            if key and key in seen:
                found.append(f"السؤال {place} (السطر {item['line']}): مكرر، موجود بـ {seen[key]}")
            elif key:
                seen[key] = f"{name} السؤال {place}"
        pages[name] = page
        if found:
            errors[name] = found
    return pages, errors
