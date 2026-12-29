"""فحص كل البنك:  python3 tools/check.py
فحص ملف واحد:    python3 tools/check.py examples/example.txt
"""

import os
import sys
from pathlib import Path

from bank import ROOT, check_reviews, check_text, read_all, reviews


def main(names: list[str]) -> int:
    record = reviews()
    if names:
        errors, pages = {}, {}
        for name in names:
            pages[name], found = check_text(Path(name).read_text("utf-8-sig"))
            if found:
                errors[name] = found
    else:
        pages, errors = read_all(ROOT / "questions")
        if found := check_reviews(record, pages):
            errors["reviews.json"] = found
    lines = []
    for name, found in errors.items():
        lines += [f"❌ {name}", *(f"- {error}" for error in found), ""]
    ready = [name for name, page in pages.items() if page["questions"]]
    total = sum(len(pages[name]["questions"]) for name in ready)
    if errors:
        lines.append(f"لازم تتصلح {len(errors)} من الملفات. عدّل نفس الملف، والفحص يشتغل من جديد وحده.")
    else:
        done = sum(name in record["reviewed"] for name in ready)
        lines.append(f"✅ شكل الملفات سليم. الأسئلة: {total}. الملفات: {done} متراجعة، "
                     f"{len(ready) - done} تنتظر مراجعة، {len(pages) - len(ready)} تنتظر كاتب")
        lines.append("الفاحص يشوف الشكل بس. صحة الجواب يتأكد منها المراجع من الكتاب.")
    report = "\n".join(lines)
    print(report)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as file:
            file.write(report + "\n")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
