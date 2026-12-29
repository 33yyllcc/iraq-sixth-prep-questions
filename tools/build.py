"""يجمع الأسئلة السليمة بملف json لكل مادة:  python3 tools/build.py
الناتج بمجلد packs، بصيغة bait-pack-1 اللي يقراها بوت «جنطة السادس الاعدادي».
بس المواضيع المتراجعة تدخل، حسب reviews.json.
"""

import json
from pathlib import Path

from bank import ROOT, curriculum, letter_place, read_all, reviews


def build(folder: Path, reviewed) -> dict[str, dict]:
    pages, errors = read_all(folder)
    if errors:
        raise SystemExit("❌ أكو ملفات بيها أخطاء. شغّل tools/check.py أول")
    packs = {}
    for subject in curriculum():
        chapters = []
        for chapter in subject["chapters"]:
            topics = []
            for topic in chapter["topics"]:
                place = (subject["name"], chapter["name"], topic["name"])
                written = [page for name, page in pages.items()
                           if name in reviewed and page["questions"]
                           and (page["subject"], page["chapter"], page["topic"]) == place]
                exams = [{"name": f"{topic['name']} ({number})", "questions": [
                    {"q": item["q"], "options": item["options"], "answer": letter_place(item["answer"]),
                     "why": item["why"]} for item in page["questions"]]} for number, page in enumerate(written, 1)]
                if exams:
                    topics.append({"name": topic["name"], "exams": exams})
            if topics:
                chapters.append({"name": chapter["name"], "exams": [], "topics": topics})
        if chapters:
            packs[subject["folder"]] = {"format": "bait-pack-1", "subject": subject["name"], "exams": [],
                                        "chapters": chapters}
    return packs


if __name__ == "__main__":
    out = ROOT / "packs"
    out.mkdir(exist_ok=True)
    ready = build(ROOT / "questions", reviews()["reviewed"])
    for folder, pack in ready.items():
        (out / f"{folder}.json").write_text(json.dumps(pack, ensure_ascii=False, indent=2) + "\n", "utf-8")
    print("✅ انكتب: " + ("، ".join(f"packs/{name}.json" for name in ready) or "ولا ملف، لأن بعد ماكو مواضيع متراجعة"))
