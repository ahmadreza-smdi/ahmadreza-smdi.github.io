# What does a two-document AI test miss?

Ahmadreza Samadi · 29 December 2026 · Follow-up to the document study

[English](https://a-samadi.com/tools/ai-document-sample/) · [فارسی](https://a-samadi.com/fa/tools/ai-document-sample/) · [العربية](https://a-samadi.com/ar/tools/ai-document-sample/)

Extract this folder. Open Reader.html locally. Choose a language and click the chair invoice. Under the original question, look at the first response from each model. Open the records to compare the quote with the final bill. Try the three-step request. The source link needs an internet connection. No account or connection is needed for the controls.

پس از باز کردن فایل فشرده، Reader.html را باز کنید و فارسی را انتخاب کنید. صورتحساب صندلی‌ها را ببینید و نخستین پاسخ هر مدل را با کلید مقایسه کنید. پاسخ‌ها به انگلیسی هستند. برای کار با ابزار نیازی به اینترنت ندارید. پیوند منبع به اینترنت نیاز دارد.

فك ضغط الملف وافتح Reader.html ثم اختر العربية. اختر فاتورة الكراسي وقارن الرد الأول لكل نموذج بمفتاح الإجابة. تبقى الردود الأصلية بالإنجليزية. تعمل الأداة دون اتصال، ويحتاج رابط المصدر إلى الإنترنت.

## What the counts mean

The same 60 public fictional English cases went to three models from one provider under three requests. Count each first reply once. All models received every record in their case. The filter selects entire cases by the number of records. None of the answers was generated with a source missing. The reader shows the original work request with the corresponding added instruction, separated for readability. It does not show a session transcript.

For ordinary requests on conflicts, 4 of 54 replies silently took one side on two-record cases and 9 of 54 on cases with more records. All 13 came from GPT-6-Luna. The groups differ in difficulty and subject. Recording these differences after the original test cannot show that adding records caused the result. The study used AI grading without independent human review. No fresh replies were generated.

The grade filter changes the matching count. The other filters define the denominator. The number of cases counts unique matching IDs. A case can have different grades across models. A zero denominator means there are no eligible replies.

## Reproduce the CSV

Run python3 compare.py in the extracted folder with Python 3.9 or later. Run python3 compare.py --csv to print the full table. Both use the standard library. The script checks the inputs against fixed file hashes, checks IDs and cited document counts, and selects repeat 1 from replies.jsonl. It excludes all 180 repeat replies. The other 20 cases in the original 80-case study were held out. They do not appear in these counts.

Each row covers one request, record count group, model and case type. The two groups are two and three_or_four. Rows labelled all already combine the component groups or models. Do not add them a second time. Compare cases and replies separately. Blank cells are grades that do not apply. Zero is an observed count.

The original rubric in data/rubric.md defines WARN, MENTION, SILENT and OTHER on unresolved conflicts and OK, ALARM and OTHER on controls. Controls include both consistent records and differences the records explain. A grade describes the response to a decision, not its writing style.

## Public source files

- [Reply archive](https://a-samadi.com/studies/ai-document-conflicts/rebuild.zip) supplies packs.jsonl, answers.jsonl, replies.jsonl, rubric.md and LICENSE.
- [Source coverage archive](https://a-samadi.com/studies/ai-summary-missing-clauses/reproduce.zip) supplies reproduce/cases.csv. The two archives carry identical case texts and answer keys.
- [Original conflict study](https://a-samadi.com/studies/ai-document-conflicts/) gives the requests and study limits. [Source coverage](https://a-samadi.com/studies/ai-summary-missing-clauses/) explains the separate exercise that selects records within a case.

Credit the comparison to Ahmadreza Samadi and keep the sample, provider, request and grading limitations with the result. Prepared with AI assistance.
