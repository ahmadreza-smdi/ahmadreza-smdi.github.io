# EU AI use by firm size, 2024 to 2026

Ahmadreza Samadi · 29 December 2026 · Version 1.0 · AI-assisted exploratory comparison

Extract the ZIP, then open Compare.html in a browser. Choose two places and a period. Each bar starts at zero and represents the share of firms using at least one listed AI technology in the sectors surveyed. Compare the same size group across years. Large firms can have the highest use while another group has the largest annual increase.

A star marks a break in the Dutch small-firm series in 2025. The Portuguese 2026 rate for medium firms is unavailable. A dash in a change field means there is no comparable pair. We exclude these two countries from the two counts of leaders, including the earlier period when Portugal has data. The EU figure is a separate weighted estimate. It is never counted as a country.

## فارسی

پس از استخراج بسته، فایل Compare.html را در مرورگر باز کنید. زبان فارسی، دو منطقه و دوره را انتخاب کنید. طول نوارها سهم شرکت‌هایی را نشان می‌دهد که از دست‌کم یک فناوری هوش مصنوعی استفاده کرده‌اند. تغییر به واحد درصد برابر است با سهم سال دوم منهای سهم سال اول. ستاره کنار نرخ شرکت‌های کوچک هلند نشان‌دهندهٔ گسست سری آماری است. خط تیره یعنی تغییر قابل محاسبه نیست. برای پرتغال نرخ شرکت‌های متوسط در سال ۲۰۲۶ در دسترس نیست.

## العربية

فك الضغط وافتح ملف Compare.html في المتصفح. اختر العربية ومنطقتين وفترة المقارنة. يعرض كل شريط نسبة الشركات التي استخدمت تقنية واحدة على الأقل من تقنيات الذكاء الاصطناعي. لحساب التغير بالنقاط المئوية اطرح النسبة السابقة من النسبة اللاحقة. تشير النجمة إلى انقطاع سلسلة الشركات الصغيرة في هولندا. تعني الشرطة تعذر حساب التغير. لا تتوافر نسبة الشركات المتوسطة في البرتغال لعام ٢٠٢٦.

## Reproduce the comparison

Run `python3 compare.py` in the extracted folder with Python 3.10 or later. No installation or network connection is needed. It verifies the source digest, reconstructs the table and compares it byte for byte with ai-by-size.csv. For each gap cutoff it counts only leads strictly greater than the cutoff. The one-point example is a sensitivity check, not a significance threshold.

Each row represents one geography. The size bands count 10–49, 50–249 and at least 250 employees and self-employed people. The fields ending in pct are shares of firms. Flags b and u refer to a break in series and low reliability respectively. The u cell has no value. A gain in 2026 subtracts the 2025 rate from the 2026 rate. The lead subtracts the second largest gain from the largest. Both are in percentage points (pp). Blank cells are unavailable, excluded or unflagged according to the column. Never substitute zero for a missing rate.

[English](https://a-samadi.com/tools/ai-use-by-firm-size/) · [فارسی](https://a-samadi.com/fa/tools/ai-use-by-firm-size/) · [العربية](https://a-samadi.com/ar/tools/ai-use-by-firm-size/)

Suggested credit — Ahmadreza Samadi (2026), AI use by firm size in 27 EU countries, v1.0. Calculations from [Eurostat isoc_e_aits](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/isoc_e_aits?format=JSON&lang=EN), A · C10-T951_X_L · ANY · PC_ENT. December 2026 data. [Survey methods](https://ec.europa.eu/eurostat/cache/metadata/en/isoc_e_esms.htm).

Source data © European Union, Eurostat. The unmodified JSON is included for replication. Eurostat does not endorse this analysis or its translations and bears no responsibility for them. The estimates cannot establish changes within the same firms, effects on productivity, or return on investment.
