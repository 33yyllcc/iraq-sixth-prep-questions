"""فحص كل البنك:  python3 tools/check.py
فحص ملف واحد:    python3 tools/check.py examples/example.txt
"""

import os
import sys
from pathlib import Path

from bank import READY, ROOT, check_text, read_all


def main(names: list[str]) -> int:
    if names:
        errors, pages = {}, {}
        for name in names:
            pages[name], found = check_text(Path(name).read_text("utf-8-sig"))
            if found:
                errors[name] = found
    else:
        pages, errors = read_all(ROOT / "questions")
    lines = []
    for name, found in errors.items():
        lines += [f"❌ {name}", *(f"- {error}" for error in found), ""]
    ready = [page for page in pages.values() if page["questions"]]
    total = sum(len(page["questions"]) for page in ready)
    if errors:
        lines.append(f"لازم تتصلح {len(errors)} من الملفات. عدّل نفس الملف، والفحص يشتغل من جديد وحده.")
    else:
        done = sum(page["status"] in READY for page in ready)
        lines.append(f"✅ شكل الملفات سليم. الأسئلة: {total}. الملفات: {done} مراجعة أو كتبها مساهم، "
                     f"{len(ready) - done} مسودة تنتظر مراجعة، {len(pages) - len(ready)} تنتظر كاتب")
        lines.append("الفاحص يشوف الشكل بس. صحة الجواب يتأكد منها المراجع من الكتاب.")
    report = "\n".join(lines)
    print(report)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as file:
            file.write(report + "\n")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
