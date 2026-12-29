# How many search results are enough?

Ahmadreza Samadi · 29 December 2026 · Version 1.0

Extract this folder. Open Compare.html to compare two result limits. Change the language in the header. Each line in the optional input has one question ID, a set of required source IDs and a list of returned IDs in rank order. Separate the three fields with vertical bars.

    Q1 | A B | A C D E B
    Q2 | X Y | X Y Z

Try three results and then five. Both questions already have a source at three. The first file gains B at rank five and becomes complete. E belongs to another file. Short lists have no more results. Keep the same ranking for both limits, settle ties before pasting, and use only made-up or anonymous identifiers. No document text, customer information or passwords are needed.

## Reproduce the sample

Run python3 -B compare.py from this directory with Python 3.10 or later. No third-party modules or model calls are required. The script checks the two inputs against the published release and rebuilds depth.csv. Use --csv to print the table.

The 15 rows cover every pair of increasing limits among 1, 2, 3, 4, 5 and 10. Only unfiltered results from the original SQLite BM25 search are used. Each query has a fixed set of source records in data/test.tsv and an ordered run in data/bm25.trec. The latter uses descending scores, then ascending document ID. Records outside a question’s source set count as other results. The same record can appear on multiple questions. Newly complete IDs follow the published tie order.

At three and five, the same 58 of 60 questions had at least one source. The complete file count rose from 35 to 44. Reversing document ID order within tied scores moves a weekly brief in P8891 outside the first three. Under that rule 34 files were complete at three and 44 at five. This follow-up comparison was selected after inspecting the results.

These are short fictional English questions prepared with AI assistance, without independent human review. Some evidence may be redundant. The test measures retrieval, without generating answers, checking access rights or estimating the time people need to review results.

[Online comparison](https://a-samadi.com/tools/rag-hit-rate/) · [فارسی](https://a-samadi.com/fa/tools/rag-hit-rate/) · [العربية](https://a-samadi.com/ar/tools/rag-hit-rate/) · [Source data and scoring rules](https://github.com/ahmadreza-smdi/ai-document-conflicts/releases/tag/retrieval-v1.0.0)

## فارسی

پس از استخراج فایل فشرده، Compare.html را باز کنید و زبان فارسی را انتخاب کنید. در مثال بالا، جست‌وجو در سه نتیجهٔ اول برای هر دو پرسش یک سند مرتبط یافته است. سند B با رتبهٔ پنجم پروندهٔ اول را کامل می‌کند. فقط از شناسه‌های ساختگی یا ناشناس استفاده کنید.

## العربية

فكّ الضغط وافتح Compare.html واختر العربية. في المثال أعلاه، ظهر مصدر لكل سؤال ضمن أول ثلاث نتائج. ويكتمل الملف الأول عند ظهور المستند B في المرتبة الخامسة. استخدم معرّفات افتراضية أو مجهولة فقط.
