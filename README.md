<div dir="rtl">

# بنك أسئلة السادس المفتوح

أسئلة اختيارات لطلاب السادس العلمي بالعراق، كل سؤال وياه شرحه، ومجانية للكل.

## شنو بيه

- **الأسئلة:** بمجلد `questions`، ملف لكل موضوع بالأحياء والكيمياء والفيزياء.
- **الفاحص:** برنامج يقرا كل ملف ويگول وين الغلط بالضبط، بالعربي.
- **المحوّل:** يجمع الأسئلة بملف `json` لكل مادة، حتى أي بوت أو تطبيق يستعملها. بس المواضيع المتراجعة تدخل بيه، وقائمتها بملف [reviews.json](reviews.json).

**طالب؟** أغلب المواضيع بعدها ما انراجعت، وممكن بيها غلط. خلي كتابك هو المرجع.

## تريد تساهم؟

اختار موضوع من صفحة [المهام](../../issues)، واقرا أسئلته، وصلح اللي يحتاج تصليح. ما تحتاج برمجة، والتلفون يكفي. الخطوات بـ [دليل المساهمة](CONTRIBUTING.md).

لگيت سؤال غلط؟ [بلّغ عنه](../../issues/new/choose).

## تريد تستعمل الأسئلة؟

خذها وانشرها وعدّل عليها، حتى بمشروع تجاري، بشرط تبقي نص الرخصة. الأسئلة والبرامج كلها برخصة [MIT](LICENSE).

للمبرمجين، بايثون 3.10 أو أحدث وبدون أي مكتبة:

</div>

```bash
python3 tools/check.py          # check every question file
python3 tools/build.py          # write packs/<subject>.json
python3 tests/test_bank.py      # run the tests
```

<div dir="rtl">

## أسئلة تتكرر

**منو ورا المشروع؟** طالب طب، وهو نفسه صاحب بوت «جنطة السادس الاعدادي» على تليگرام. البوت ممكن يستعمل هاي الأسئلة، وأي أحد غيره يگدر يستعملها.

**شنو يستفاد صاحب المشروع؟** أسئلة أحسن للبوت. وإذا كبر المشروع، ممكن يقدم بيه على برامج تدعم المشاريع المفتوحة.

**الأسئلة رسمية؟** لا. المشروع ما إله علاقة بوزارة التربية. المرجع دايماً كتابك ومدرّسك.

الأسئلة الأولى تحضرت بمساعدة الذكاء الاصطناعي، والمساهمين يراجعوها هسه.

</div>

## In English

An open bank of multiple-choice questions, each with an explanation, for Iraq's final year of secondary school (biology, chemistry, physics), plus dependency-free Python tools that validate the question files and convert them to JSON.

The first questions were prepared with AI help and contributors are reviewing them. The JSON export contains only topics that a person has reviewed. MIT licensed. Not affiliated with the Iraqi Ministry of Education.
