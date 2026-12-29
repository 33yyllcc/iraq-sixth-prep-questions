import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import bank  # noqa: E402
import build  # noqa: E402

GOOD = (ROOT / "examples" / "example.txt").read_text("utf-8")


def errors(text, folder=None):
    return bank.check_text(text, folder)[1]


class Good(unittest.TestCase):
    def test_example(self):
        page, found = bank.check_text(GOOD, "biology")
        self.assertEqual(found, [])
        self.assertEqual(len(page["questions"]), 5)
        self.assertEqual([bank.letter_place(q["answer"]) for q in page["questions"]], [1, 3, 1, 1, 2])

    def test_waiting_file(self):
        self.assertEqual(errors(GOOD.split("س:")[0]), [])

    def test_phone_typing(self):
        """أرقام عربية، ألف بدون همزة، شرطة بدل القوس، وعلامات اتجاه مخفية."""
        text = GOOD.replace("س:", "\u200fس١:", 1).replace("أ) ", "ا- ").replace("الجواب: ب", "الجواب: ب)")
        self.assertEqual(errors(text), [])

    def test_two_line_question(self):
        page, found = bank.check_text(GOOD.replace("انقساماً خيطياً. كم", "انقساماً خيطياً.\nكم", 1))
        self.assertEqual(found, [])
        self.assertIn("خيطياً. كم", page["questions"][0]["q"])

    def test_shipped_bank(self):
        self.assertEqual(bank.read_all(ROOT / "questions")[1], {})

    def test_every_topic_has_a_file(self):
        for subject in bank.curriculum():
            for chapter in subject["chapters"]:
                for topic in chapter["topics"]:
                    self.assertTrue((ROOT / "questions" / subject["folder"] / f"{topic['slug']}.txt").exists())
                    self.assertLessEqual(len(f"{topic['name']} (10)"), 60)
                    self.assertLessEqual(len(chapter["name"]), 60)


class Bad(unittest.TestCase):
    def one(self, old, new, message, folder=None):
        self.assertIn(old, GOOD)
        self.assertTrue(any(message in error for error in errors(GOOD.replace(old, new, 1), folder)),
                        errors(GOOD.replace(old, new, 1), folder))

    def test_missing_answer(self):
        self.one("الجواب: ب\n", "", "سطر «الجواب:»")

    def test_answer_not_in_options(self):
        self.one("د) 12\nالجواب: ب", "الجواب: د", "ما موجود بالخيارات")

    def test_answer_is_words(self):
        self.one("الجواب: ب", "الجواب: 46", "سطر «الجواب:»")

    def test_no_why(self):
        self.one("الشرح: كرية الدم الحمراء تفقد نواتها عند النضج، فلا تبقى فيها كروموسومات تتضاعف وتنقسم.",
                 "", "الشرح")

    def test_same_options(self):
        self.one("ج) 92", "ج) 46", "متشابهين")

    def test_one_option(self):
        self.one("ب) 46\nج) 92\nد) 12\nالجواب: ب", "الجواب: أ", "عدد الخيارات 1")

    def test_five_options(self):
        self.one("د) 12", "د) 12\nد) 13", "عدد الخيارات 5")

    def test_letters_out_of_order(self):
        self.one("ج) 92\nد) 12", "د) 92\nج) 12", "بالترتيب")

    def test_all_of_the_above(self):
        self.one("د) 12", "د) كل ما سبق", "كل ما سبق")

    def test_long_option(self):
        self.one("د) 12", "د) " + "ا" * 201, "أطول من 200")

    def test_changed_header(self):
        self.one("الموضوع: انقسام الخلية", "الموضوع: شي ثاني", "سطر «الموضوع:»")

    def test_missing_subject(self):
        self.one("المادة: الأحياء\n", "", "سطر «المادة:»")

    def test_wrong_folder(self):
        self.one("راجعها: مثال", "راجعها: مثال", "مكانه بمجلد physics", folder="physics")

    def test_hash_left_in(self):
        self.one("س: لماذا لا", "# س: لماذا لا", "شيل علامة #")

    def test_reviewed_without_name(self):
        self.one("راجعها: مثال", "راجعها:", "اكتب اسمك أو لقبك بسطر «راجعها:»")

    def test_unknown_state(self):
        self.one("الحالة: مراجعة", "الحالة: خلصت", "سطر «الحالة:»")

    def test_source_removed(self):
        self.one("المصدر: مسودة مكتوبة بمساعدة الذكاء الاصطناعي\n", "", "سطر «المصدر:»")

    def test_note_left_after_review(self):
        self.one("س: لماذا لا", "# للمراجع: تأكد من المصطلح\nس: لماذا لا", "ملاحظة للمراجع")

    def test_too_few(self):
        self.one(GOOD[GOOD.rindex("س:"):], "", "بالملف 4 سؤال")

    def test_loose_words(self):
        self.one("راجعها: مثال", "راجعها: مثال\nهلو هاي أسئلتي", "كلام قبل أول سؤال")


class Whole(unittest.TestCase):
    def folder(self, **files):
        place = Path(tempfile.mkdtemp())
        (place / "biology").mkdir()
        for name, text in files.items():
            (place / "biology" / name.replace("__", ".")).write_text(text, "utf-8")
        return place

    def test_repeated_across_files(self):
        found = bank.read_all(self.folder(a__txt=GOOD, b__txt=GOOD.replace("كروموسوماً", "كروموسوما")))[1]
        self.assertEqual(len(found["biology/b.txt"]), 5)
        self.assertIn("مكرر", found["biology/b.txt"][0])

    def test_wrong_ending(self):
        self.assertIn("biology/a.docx", bank.read_all(self.folder(a__docx=GOOD))[1])

    def test_draft_is_valid_but_stays_out(self):
        text = GOOD.replace("الحالة: مراجعة\nراجعها: مثال", "الحالة: مسودة\nراجعها:\n# للمراجع: تأكد")
        self.assertEqual(errors(text), [])
        self.assertEqual(build.build(self.folder(a__txt=text)), {})

    def test_written_by_a_contributor(self):
        """ملف كتبه شخص من الصفر: ما بيه «المصدر:» ولا «الحالة:»، ويدخل بالبنك."""
        text = GOOD.replace("المصدر: مسودة مكتوبة بمساعدة الذكاء الاصطناعي\nالحالة: مراجعة\nراجعها: مثال", "الكاتب: زينب")
        self.assertEqual(errors(text), [])
        self.assertIn("biology", build.build(self.folder(a__txt=text)))

    def test_status_removed_from_draft(self):
        text = GOOD.replace("الحالة: مراجعة\n", "")
        self.assertTrue(any("سطر «الحالة:»" in error for error in errors(text)))

    def test_added_question_keeps_its_writer(self):
        page, found = bank.check_text(GOOD.rstrip() + "\nكتبه: زينب\n")
        self.assertEqual(found, [])
        self.assertEqual([q["by"] for q in page["questions"]], ["", "", "", "", "زينب"])
        self.assertTrue(page["questions"][-1]["why"].endswith("وتنقسم."))

    def test_pack(self):
        pack = build.build(self.folder(a__txt=GOOD))["biology"]
        exam = pack["chapters"][0]["topics"][0]["exams"][0]
        self.assertEqual((pack["format"], exam["name"], len(exam["questions"])),
                         ("bait-pack-1", "انقسام الخلية (1)", 5))
        self.assertEqual(exam["questions"][0]["options"][exam["questions"][0]["answer"]], "46")
        json.dumps(pack, ensure_ascii=False)


if __name__ == "__main__":
    unittest.main()
