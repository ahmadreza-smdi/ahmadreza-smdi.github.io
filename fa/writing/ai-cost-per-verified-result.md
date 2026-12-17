---
canonical: "https://a-samadi.com/fa/writing/ai-cost-per-verified-result.html"
language: "fa"
title: "هزینه ساخت ایجنت هوش مصنوعی چقدر است؟"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & Technical Lead, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/fa/writing/ai-cost-per-verified-result.html#article", "datePublished": "2026-09-24", "dateModified": "2026-12-17T14:38:20+03:30"}, {"entity": "https://a-samadi.com/fa/writing/ai-cost-per-verified-result.html", "dateModified": "2026-12-17T14:38:20+03:30"}]
---

تحلیل · اقتصاد محصولات هوش مصنوعی

# هزینه ساخت ایجنت هوش مصنوعی چقدر است؟

برای برآورد هزینه ساخت ایجنت هوش مصنوعی، هزینهٔ یک‌بارهٔ آماده‌سازی داده، اتصال و آزمون را از هزینهٔ ماهانهٔ استفاده، پشتیبانی و بازبینی جدا کنید. برای مقایسهٔ دو پیشنهاد، سهم راه‌اندازی و تمام هزینه‌های همان ماه را بر تعداد کارهای قابل قبول تقسیم کنید. [[منبع ۱]](https://github.com/ahmadreza-smdi/ai-workflow-cost) [[منبع ۲]](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/tag/v0.1.0)

نوشته [احمدرضا صمدی](https://a-samadi.com/fa/about.html) · ۲۴ سپتامبر ۲۰۲۶ · به‌روزرسانی ۱۷ دسامبر ۲۰۲۶ · [نسخه انگلیسی مقاله](https://a-samadi.com/writing/ai-cost-per-verified-result.html)

## در یک نگاه

هزینه کل فرایند، شامل فراخوانی مدل، ابزارها، تلاش‌های دوباره و بازبینی انسانی، را بر تعداد نتایجی تقسیم کنید که معیار مشخص بازبینی را برآورده می‌کنند. درخواست ارزان‌تر لزوماً به نتیجه پذیرفته‌شده ارزان‌تر نمی‌انجامد. مثال پژوهش درباره ملک در ادامه، آزمایشی پیشنهادی است، نه نتیجه گزارش‌شده یک شرکت.

## هزینهٔ هر نتیجهٔ پذیرفته‌شده را بسنجید

همهٔ هزینه‌های ثبت‌شدهٔ فرایند را بر تعداد نتایج متمایز پذیرفته‌شده طبق معیار تعیین‌شده پیش از آزمایش تقسیم کنید. هزینهٔ تلاش‌های تکراری و ردشده را حساب کنید؛ تلاش تکراری، نتیجهٔ پذیرفته‌شدهٔ جدید نیست.

هزینهٔ همهٔ تلاش‌ها

معیار پذیرش

هزینهٔ هر نتیجهٔ پذیرفته‌شده

کل هزینهٔ ثبت‌شده ÷ نتایج متمایز پذیرفته‌شده؛ با پذیرش صفر، هزینهٔ واحد تعریف‌نشده است.

در این راهنما «نتیجهٔ پذیرفته‌شده» خروجی‌ای است که همهٔ شرط‌های پذیرشِ ثبت‌شده پیش از آزمایش را برآورده می‌کند. «نتیجهٔ تأییدشده» در نشانی و عنوان پیشین به همان معیار اشاره دارد؛ هیچ‌کدام گواهی مستقل نیست. هزینهٔ نامشخص را از صفر صریح جدا کنید. مجموعهٔ نتایج موردنظر و واحد پول در مقایسه یکسان باشند و تعداد پذیرفته‌شده‌ها کنار هزینهٔ واحد گزارش شود. هزینهٔ کمتر با معیار پذیرش ضعیف‌تر، بهبود قابل‌مقایسه نیست.

### چک‌لیست آزمایش بعدی

- کار، شناسهٔ نتایج موردنظر و معیار پذیرش را پیش از آزمون ثابت کنید.

- هزینهٔ مدل، ابزار، نیروی انسانی و سایر هزینه‌ها را برای همهٔ تلاش‌ها یکسان ثبت کنید.

- تلاش‌های ردشده و تکرارها را در صورت کسر نگه دارید.

- هر نتیجهٔ پذیرفته‌شده را یک‌بار بشمارید؛ هزینهٔ نامشخص را نامشخص گزارش کنید.

- با پذیرش صفر، کل هزینه و صفر نتیجهٔ پذیرفته‌شده را گزارش کنید؛ هزینهٔ واحد تعریف‌نشده است.

[استفاده از راهنمای تصمیم یا ابزار](https://github.com/ahmadreza-smdi/ai-workflow-cost) · [سه ایدهٔ اصلی را بخوانید](https://a-samadi.com/ideas.html)

### منابع اصلی

- [Holistic Evaluation of Language Models (2022)](https://arxiv.org/abs/2211.09110)

- [NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework)

- [AI workflow cost ledger: source and measurement limits](https://github.com/ahmadreza-smdi/ai-workflow-cost)

این منابع به اصول ارزیابی و تعامل کمک می‌کنند. فرایند بالا جمع‌بندی تحریریه است، نه استاندارد مورد تأیید این منابع یا نتیجهٔ گزارش‌شدهٔ یک شرکت.

## از سازنده چه پیش‌فاکتوری بگیرم؟

برای ایجنت (عامل) هوش مصنوعی یک قیمت ثابت نمی‌شود گفت. دستیار پاسخ‌گو به چند سؤال آماده با دستیاری که باید موجودی سه شعبه را بخواند، مرجوعی را تشخیص دهد و تأیید مدیر را بگیرد، کار یکسانی ندارد. از هر دو فروشنده بخواهید برای یک سناریو و تعداد سفارش یکسان قیمت بدهند.

پاک‌سازی فهرست کالا، اتصال به انبار، تعریف سطح دسترسی و آزمون را با تعداد ساعت و نرخ هر ساعت بنویسند. بپرسید اگر نرم‌افزار انبار تغییر کرد چه کسی اتصال را اصلاح می‌کند و تا چند ساعت پشتیبانی در قرارداد هست. اگر بهای مدل ارزی است، تاریخ و نرخ تبدیل را هم ثبت کنید. در [جدول بهای مدل‌ها](https://developers.openai.com/api/docs/pricing) ممکن است متن ورودی و خروجی تعرفه‌های جداگانه داشته باشند. تعداد واحدهای مصرفی هر کدام را در نرخ متناظر ضرب کنید و واحد درج‌شده در جدول را در نظر بگیرید.

## مثال فرضی از برآورد به تومان

فرض کنید آماده‌سازی ۲۰ ساعت، اتصال ۳۰ ساعت و آزمون ۱۰ ساعت کار می‌برد. با نرخ فرضی ساعتی ۵۰۰ هزار تومان، هزینهٔ ساخت ۳۰ میلیون تومان می‌شود. اگر قرار است یک سال از ابزار استفاده کنید، سهم هر ماه دو میلیون و نیم است. مبلغ نقدی شروع کار همچنان همان ۳۰ میلیون است.

ماهانه یک میلیون برای نگهداری و یک میلیون و نیم برای هزار تلاش کنار بگذارید. ده ساعت بازبینی با نرخ ساعتی ۲۰۰ هزار تومان هم دو میلیون هزینه دارد. در نتیجه کل هزینهٔ ماهانه با سهم راه‌اندازی هفت میلیون تومان است. اگر ۷۰۰ سفارش متفاوت تأیید شده‌اند، بهای هر نتیجه ۱۰ هزار تومان است. اگر با همین هزینه فقط ۵۰۰ سفارش آماده شود، این عدد به ۱۴ هزار تومان می‌رسد.

در [ماشین حساب هزینه](https://a-samadi.com/fa/tools/ai-agent-cost-calculator/) به‌ترتیب ۱۰۰۰، ۵۰۰۰، ۶۰۰، ۲۰۰۰۰۰ و ۷۰۰ را وارد کنید. عدد دوم مجموع سهم ساخت، نگهداری و مصرف مدل تقسیم بر هزار تلاش است. بازبینی را جدا وارد کرده‌ایم.

قاعدهٔ احمدرضا صمدی برای مقایسهٔ هزینهٔ دو ایجنت این است که هزینهٔ دوباره‌کاری را هم حساب کنید و برای هر سفارش فقط یک نتیجهٔ پذیرفته‌شده بشمارید. اگر همکار شما همان کار را با همان کیفیت و هزینهٔ کمتر انجام می‌دهد، پیش از خرید دلیل دیگری برای تغییر روش لازم دارید.

## چطور این روش را با دفتر هزینه خودم امتحان کنم؟

[ابزار ثبت هزینه فرایند هوش مصنوعی، نسخه 0.1.0](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/tag/v0.1.0) · [راهنمای انگلیسی](https://github.com/ahmadreza-smdi/ai-workflow-cost#try-the-fictional-example)

[فایل نمونهٔ ثبت هزینه‌ها](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/v0.1.0/examples/fictional-attempts.csv)

[فایل تمرین مقایسه فرایند دستی و هوش مصنوعی (XLSX، به زبان انگلیسی)](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/v0.1.1/AI-Workflow-Experiment.xlsx)

[راهنمای کار با فایل Excel (به زبان انگلیسی)](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/b26e9759dec443e265df6e4d08f5b411ebb3c635/docs/workbook-start.md)

[راهنمای مقایسهٔ دو دفتر هزینه (به زبان انگلیسی)](https://github.com/ahmadreza-smdi/ai-workflow-cost/tree/5eb52dc449cda3b3af6a14881a8801b31002fd94#compare-two-ledgers-for-the-same-recorded-results) · [بستهٔ مقایسهٔ دو دفتر هزینه را دریافت کنید (به زبان انگلیسی)](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/11d627b9ddb0d1d778373c9bb6537b74c9e1c467/examples/AI-Cost-Paired-Ledgers.zip) · [راهنمای رفع خطای ورودی (به زبان انگلیسی)](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/050e51d437cc38c7616be1acb63958ea58e32e54/docs/input-errors.md#the-comparison-has-unmatched-result-ids)

[بستهٔ مثال‌های هزینهٔ هوش مصنوعی (ZIP، به زبان انگلیسی)](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/v0.1.2/AI-Cost-Worked-Examples.zip)

[برگهٔ فارسی طراحی آزمایش را پر کنید](https://a-samadi.com/fa/tools/before-you-build-ai.html) تا معیار پذیرش هر نتیجه را پیش از مقایسه مشخص کنید.

## آیا عبور از بازبینی یعنی کار پذیرفته شده است؟

[راهنمای منتشرشدهٔ پذیرش را بخوانید (انگلیسی)](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/df7ed996e3d1520a7a365bc697a276903b1d4386/README.md)

پیش از ثبت یک اجرا، [یادداشت‌های خالی آزمایش (انگلیسی)](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/63bd930f33bf102f4b634f73eb364c181edadb6c/templates/experiment-notes.txt) را تکمیل کنید یا [نمونهٔ فرضی تکمیل‌شده (انگلیسی)](https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/63bd930f33bf102f4b634f73eb364c181edadb6c/examples/fictional-experiment-notes.txt) را بخوانید. کاربر مورد نظر، محل استفادهٔ نتیجه و شواهد لازم برای پذیرش را مشخص کنید و بررسی و دوباره‌کاری را طبق قاعدهٔ اعلام‌شدهٔ خود ثبت کنید. نمونه فقط فایل دادهٔ فرضی اولیه را توضیح می‌دهد؛ ارزیابیِ خروجی واقعی یا آزمونِ محل استفاده در آن ارائه نشده است.

برای نمونه‌ای فرضی از بررسی‌های متناسب با وظیفه، [موارد ارزیابی هوش مصنوعی در کسب‌وکار](https://a-samadi.com/fa/writing/business-ai-evaluation-cases.html) را بخوانید و [فیلم همراه (انگلیسی)](https://a-samadi.com/watch/business-ai-evaluation-cases.html) را تماشا کنید.

[یک مدل کوچک‌تر هوش مصنوعی چگونه می‌تواند برای یک کار مفید مناسب باشد؟](https://a-samadi.com/fa/writing/small-ai-models-task-routing-explained.html)

بازنگری با کمک هوش مصنوعی انجام شد.

[مقایسهٔ دو فایل](https://a-samadi.com/fa/writing/compare-two-documents/) · [خطای هوش مصنوعی](https://a-samadi.com/fa/writing/why-ai-sounds-confident.html) · [اختیار ایجنت](https://a-samadi.com/fa/writing/ai-agent-safety-boundaries.html) · [انتخاب اولین پروژه](https://a-samadi.com/fa/writing/start-with-the-decision.html) · [دربارهٔ احمدرضا صمدی](https://a-samadi.com/fa/about.html)
