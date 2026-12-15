---
canonical: "https://a-samadi.com/fa/writing/how-contactless-cards-work.html"
language: "fa"
title: "کارت بانکی بدون تماس چطور بدون باتری کار می‌کند؟"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi"}
dates: [{"entity": "https://a-samadi.com/fa/writing/how-contactless-cards-work.html#article", "datePublished": "2026-10-10T03:05:36+03:30", "dateModified": "2026-12-07T17:30:16+03:30"}, {"entity": "https://a-samadi.com/fa/writing/how-contactless-cards-work.html", "dateModified": "2026-12-07T17:30:16+03:30"}]
---

فناوری روزمره به زبان ساده

# کارت بدون تماس چطور بدون باتری کار می‌کند؟

کارت بانکی بدون تماس هنگام نزدیک شدن به دستگاه پرداخت انرژی می‌گیرد. میدان رادیویی دستگاه از راه آنتن کارت به تراشه توان می‌رساند و تراشه اطلاعات را به دستگاه برمی‌گرداند. به همین دلیل کارت بانکی معمولی برای این ارتباط کوتاه به باتری جداگانه نیاز ندارد. [[منبع 1]](https://nfc-forum.org/learn/what-nfc-does) [[منبع 2]](https://www.emvco.com/emv-technologies/emv-contactless-chip/)

نویسنده: [احمدرضا صمدی](https://a-samadi.com/fa/about.html) · ۱۰ اکتبر ۲۰۲۶ · [نسخه انگلیسی](https://a-samadi.com/writing/how-contactless-cards-work.html)

به‌روزرسانی ۷ دسامبر ۲۰۲۶

## در یک نگاه

کاروسل اصلی با رنگ صورتی پاستلی. نمودارها ساده‌شده‌اند، نه تصویر واقعی محصول.

## انرژی

دستگاه یک میدان مغناطیسی متغیر می‌سازد.

## پاسخ

سیم‌پیچ داخل کارت، تراشه را روشن می‌کند.

## پرداخت

تراشه داده تراکنش را با دستگاه ردوبدل می‌کند.

## کارت بدون تماس انرژی‌اش را از کجا می‌گیرد؟

پایانه روشن یک میدان الکترومغناطیسی با برد کوتاه می‌سازد. وقتی کارت غیرفعال را نزدیک می‌کنید، کارت می‌تواند از این میدان انرژی بگیرد. این بخشی از ارتباط میدان نزدیک در پرداخت بدون تماس است.

منبع: [NFC Forum: What NFC does](https://nfc-forum.org/learn/what-nfc-does)

## داخل پلاستیک یک مدار کوچک وجود دارد

سیم‌پیچ آنتن داخل کارت میدان متغیر را دریافت می‌کند. کارت این انرژی را به برق اندکی تبدیل می‌کند که تراشه برای کار کردن نیاز دارد. تصویرها یک برش ساده‌شده از آنتن و تراشه‌اند، نه طرح واقعی کارت یک بانک مشخص.

منبع: [NFC Forum: What NFC does](https://nfc-forum.org/learn/what-nfc-does) · [STMicroelectronics: ST25 NFC guide](https://www.st.com/resource/en/technical_note/dm00190233-st25-nfc-guide-stmicroelectronics.pdf)

## همان ارتباط نزدیک، داده را هم منتقل می‌کند

دستگاه و تراشه اطلاعات پرداخت را ردوبدل می‌کنند. تراشه غیرفعال معمولی با تغییر بار الکتریکی خود در میدان دستگاه پاسخ می‌دهد. دستگاه این تغییرات کوچک را به صورت داده تشخیص می‌دهد. انرژی تراشه را روشن می‌کند؛ داده، گفت‌وگوی پرداخت است. این توضیح ساده‌شده مدولاسیون بار است.

منبع: [EMVCo: Communication enhancement of contactless payment devices](https://www.emvco.com/knowledge-hub/emvco-announces-communication-enhancement-of-emv-contactless-payment-devices/) · [STMicroelectronics: ST25 NFC guide](https://www.st.com/resource/en/technical_note/dm00190233-st25-nfc-guide-stmicroelectronics.pdf)

## آیا نزدیک کردن کارت به معنی تأیید پرداخت است؟

انرژی دریافت‌شده مدار را روشن می‌کند. خود پرداخت، تراکنشی است که سیستم پرداخت پردازش می‌کند. نزدیک کردن کارت راه ارتباط را فراهم می‌کند؛ به معنی تأیید خودکار پرداخت نیست.

منبع: [EMVCo: EMV Contactless Chip](https://www.emvco.com/emv-technologies/emv-contactless-chip/) · [EMVCo: Communication enhancement of contactless payment devices](https://www.emvco.com/knowledge-hub/emvco-announces-communication-enhancement-of-emv-contactless-payment-devices/)

## هر ضربه فقط تکرار یک پیام ثابت نیست

پرداخت بدون تماس EMV برای هر تراکنش یک کد امنیتی یک‌بارمصرف تولید می‌کند. این به سیستم کمک می‌کند پرداخت را بررسی کند و تنها به پیام ثابت قابل استفاده مجدد تکیه نکند. این یک لایه امنیتی است، نه تضمین غیرممکن بودن تقلب.

منبع: [EMVCo: EMV Contactless Chip](https://www.emvco.com/emv-technologies/emv-contactless-chip/)

## چرا باید کارت را نزدیک نگه دارید؟

این ارتباط برای فاصله کوتاه طراحی شده، نه از آن سوی اتاق. یک کارت را روی محل مشخص‌شده دستگاه نگه دارید و منتظر نتیجه بمانید. درخواست رمز، قانون تأیید یا نیاز به وارد کردن کارت می‌تواند به بانک، دستگاه و تراکنش بستگی داشته باشد. توضیح بدون باتری مربوط به کارت‌های غیرفعال معمولی است؛ گوشی و ساعت دستگاه‌های متفاوتی هستند.

منبع: [NFC Forum: What NFC does](https://nfc-forum.org/learn/what-nfc-does) · [EMVCo: EMV Contactless Chip](https://www.emvco.com/emv-technologies/emv-contactless-chip/)

## توضیح در اسلایدها

این نمودارهای اصلی سازوکار را توضیح می‌دهند. متن کاروسل به انگلیسی است.

نمایش هر 9 اسلاید انگلیسی

اسلاید 1 / 9

اسلاید 2 / 9

اسلاید 3 / 9

اسلاید 4 / 9

اسلاید 5 / 9

اسلاید 6 / 9

اسلاید 7 / 9

اسلاید 8 / 9

اسلاید 9 / 9

[دانلود کاروسل انگلیسی به صورت PDF](https://a-samadi.com/assets/writing/how-contactless-cards-work/how-contactless-cards-work-carousel.pdf)

## منابع

منابع اصلی در ۱۰ اکتبر ۲۰۲۶ بررسی شدند. پشتیبانی و رفتار محصولات می‌تواند متفاوت باشد.

- [NFC Forum: What NFC does](https://nfc-forum.org/learn/what-nfc-does)

- [EMVCo: EMV Contactless Chip](https://www.emvco.com/emv-technologies/emv-contactless-chip/)

- [EMVCo: Communication enhancement of contactless payment devices](https://www.emvco.com/knowledge-hub/emvco-announces-communication-enhancement-of-emv-contactless-payment-devices/)

- [NFC Forum: NFC Technology](https://nfc-forum.org/learn/nfc-technology/)

- [STMicroelectronics: ST25 NFC guide](https://www.st.com/resource/en/technical_note/dm00190233-st25-nfc-guide-stmicroelectronics.pdf)
