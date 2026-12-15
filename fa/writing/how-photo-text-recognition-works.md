---
canonical: "https://a-samadi.com/fa/writing/how-photo-text-recognition-works.html"
language: "fa"
title: "گوشی چطور متن داخل عکس را تشخیص می‌دهد و کپی می‌کند؟"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi"}
dates: [{"entity": "https://a-samadi.com/fa/writing/how-photo-text-recognition-works.html#article", "datePublished": "2026-10-10T03:05:36+03:30", "dateModified": "2026-12-15T02:44:12+03:30"}, {"entity": "https://a-samadi.com/fa/writing/how-photo-text-recognition-works.html", "dateModified": "2026-12-15T02:44:12+03:30"}]
---

فناوری روزمره به زبان ساده

# گوشی چطور نوشته عکس را به کلمات قابل کپی تبدیل می‌کند؟

گوشی با تشخیص نوری نویسه‌ها یا OCR ابتدا قسمت‌هایی از عکس را پیدا می‌کند که شبیه نوشته‌اند. سپس شکل حروف و رقم‌ها را تشخیص می‌دهد و می‌توانید متن را انتخاب و کپی کنید. اگر مبلغ روی رسید مهم است، رقم‌ها را با عکس اصلی تطبیق دهید. [[منبع ۱]](https://developers.google.com/ml-kit/vision/text-recognition/v2) [[منبع ۲]](https://developers.google.com/ml-kit/vision/text-recognition/v2/android) [[منبع ۳]](https://support.apple.com/en-ie/guide/iphone/iph37fdd714b/ios)

نویسنده: [احمدرضا صمدی](https://a-samadi.com/fa/about.html) · ۱۰ اکتبر ۲۰۲۶ · [نسخه انگلیسی](https://a-samadi.com/writing/how-photo-text-recognition-works.html)

به‌روزرسانی ۱۵ دسامبر ۲۰۲۶

## در یک نگاه

کاروسل اصلی با رنگ صورتی پاستلی. نمودارها ساده‌شده‌اند، نه تصویر واقعی محصول.

## پیدا کردن

بخش‌هایی را پیدا می‌کند که شبیه نوشته‌اند.

## تشخیص

الگوهای تصویری را به نویسه تبدیل می‌کند.

## استفاده

کلمات را برای انتخاب و کپی برمی‌گرداند.

## عکس از ابتدا متن قابل ویرایش نیست

دوربین نور و رنگ را ثبت می‌کند، نه حروفی که برنامه نوشتن نگه می‌دارد. OCR نقش پل را دارد: تشخیص نوری نویسه‌ها نوشته قابل مشاهده در تصویر را به نویسه‌های شناخته‌شده تبدیل می‌کند.

منبع: [Google ML Kit: Text recognition v2](https://developers.google.com/ml-kit/vision/text-recognition/v2)

## سیستم چطور نوشته را در عکس پیدا می‌کند؟

سیستم ناحیه‌های احتمالی نوشته و جای آن‌ها را تشخیص می‌دهد. نتیجه می‌تواند به بلوک، خط، کلمه و نویسه تقسیم شود. کادرهای کاروسل تصویرسازی این مرحله‌اند، نه ضبط فرایند داخلی یک گوشی مشخص.

منبع: [Google ML Kit: Text recognition v2](https://developers.google.com/ml-kit/vision/text-recognition/v2)

## بعد الگوها را می‌شناسد

تشخیص‌دهنده‌های جدید متن از مدل‌های آموزش‌دیده برای شناخت الگوهای حرف و کلمه در تصویر استفاده می‌کنند. نتیجه داده متنی و اطلاعاتی مثل محل آن است. ابزارها می‌توانند مراحل، زبان‌ها و مدل‌های متفاوت داشته باشند. این ترتیب ساده ایده را توضیح می‌دهد، نه یک الگوریتم ثابت برای همه.

منبع: [Google ML Kit: Text recognition v2](https://developers.google.com/ml-kit/vision/text-recognition/v2) · [Google ML Kit: Recognize text in images on Android](https://developers.google.com/ml-kit/vision/text-recognition/v2/android)

## حالا انتخاب، کپی یا ترجمه ممکن می‌شود

رابط گوشی می‌تواند نشانه‌های انتخاب را روی متن تشخیص‌داده‌شده بگذارد و اجازه دهد آن را در برنامه دیگری کپی کنید. Live Text اپل یک نمونه است. ترجمه، باز کردن پیوند یا کار دیگر می‌تواند بعد از تشخیص رخ دهد؛ این‌ها قابلیت‌های اضافه‌اند، نه همان خواندن حروف.

منبع: [Apple: Interact with text in a photo or video on iPhone](https://support.apple.com/en-ie/guide/iphone/iph37fdd714b/ios)

## عکس واضح شانس تشخیص را بیشتر می‌کند

تاری، حروف خیلی کوچک، انعکاس و زاویه نامناسب می‌تواند تشخیص را سخت کند. نور کافی داشته باشید، نوشته را در فوکوس بگذارید و واضح عکس بگیرید. خط‌ها و زبان‌های پشتیبانی‌شده به ابزار بستگی دارند؛ همه تشخیص‌دهنده‌ها همه زبان‌ها را نمی‌خوانند.

منبع: [Google ML Kit: Text recognition v2](https://developers.google.com/ml-kit/vision/text-recognition/v2) · [Google ML Kit: Recognize text in images on Android](https://developers.google.com/ml-kit/vision/text-recognition/v2/android)

## آیا کپی شدن متن به معنی درست بودن آن است؟

OCR ممکن است حروف مشابه را اشتباه بگیرد یا جزئیات کوچک را از دست بدهد. نام، تاریخ، مبلغ و شماره مرجع را پیش از استفاده با اصل مقایسه کنید. تشخیص متن ثابت نمی‌کند ادعای سند درست است. پردازش هم به برنامه بستگی دارد: بعضی تشخیص‌ها روی دستگاه انجام می‌شود و بعضی خدمات می‌توانند تصویر را به سرور بفرستند. پیش از اسکن اطلاعات حساس، حریم خصوصی برنامه را بررسی کنید.

منبع: [Google ML Kit: Recognize text in images on Android](https://developers.google.com/ml-kit/vision/text-recognition/v2/android) · [Apple: Interact with text in a photo or video on iPhone](https://support.apple.com/en-ie/guide/iphone/iph37fdd714b/ios) · [Microsoft Learn: Call the Azure Vision Read API](https://learn.microsoft.com/en-us/azure/cognitive-services/Computer-vision/how-to/call-read-api)

## توضیح در اسلایدها

این نمودارهای اصلی سازوکار را توضیح می‌دهند. متن کاروسل به انگلیسی است.

نمایش هر ۱۰ اسلاید انگلیسی

اسلاید 1 / 10

اسلاید 2 / 10

اسلاید 3 / 10

اسلاید 4 / 10

اسلاید 5 / 10

اسلاید 6 / 10

اسلاید 7 / 10

اسلاید 8 / 10

اسلاید 9 / 10

اسلاید 10 / 10

[دانلود کاروسل انگلیسی به صورت PDF](https://a-samadi.com/assets/writing/how-photo-text-recognition-works/how-photo-text-recognition-works-carousel.pdf)

## منابع

منابع اصلی در ۱۰ اکتبر ۲۰۲۶ بررسی شدند. پشتیبانی و رفتار محصولات می‌تواند متفاوت باشد.

- [Google ML Kit: Text recognition v2](https://developers.google.com/ml-kit/vision/text-recognition/v2)

- [Google ML Kit: Recognize text in images on Android](https://developers.google.com/ml-kit/vision/text-recognition/v2/android)

- [Apple: Interact with text in a photo or video on iPhone](https://support.apple.com/en-ie/guide/iphone/iph37fdd714b/ios)

- [Apple Support: Copy and translate text from photos](https://support.apple.com/en-us/120004)

- [Apple Newsroom: iOS 15 is available today](https://www.apple.com/newsroom/2021/09/ios-15-is-available-today/)

- [Google: ML Kit guides](https://developers.google.com/ml-kit/guides)

- [Microsoft Learn: Call the Azure Vision Read API](https://learn.microsoft.com/en-us/azure/cognitive-services/Computer-vision/how-to/call-read-api)

[چگونه ادعای همراه یک عکس را بررسی کنیم؟](https://a-samadi.com/fa/writing/verify-ai-image-claims.html)
