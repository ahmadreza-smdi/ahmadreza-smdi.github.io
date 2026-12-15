---
canonical: "https://a-samadi.com/ar/writing/how-photo-text-recognition-works.html"
language: "ar"
title: "كيف يحوّل الهاتف نص الصورة إلى كلمات للنسخ؟ | أحمدرضا صمدي"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi"}
dates: [{"entity": "https://a-samadi.com/ar/writing/how-photo-text-recognition-works.html#article", "datePublished": "2026-10-10T03:05:36+03:30", "dateModified": "2026-12-15T02:45:45+03:30"}, {"entity": "https://a-samadi.com/ar/writing/how-photo-text-recognition-works.html", "dateModified": "2026-12-15T02:45:45+03:30"}]
---

شرح مبسّط للتكنولوجيا اليومية

# كيف يحوّل هاتفك النص في صورة إلى كلمات قابلة للنسخ؟

الصورة شبكة من البكسلات. يستطيع هاتفك تحويل بعضها إلى كلمات قابلة للتحديد باستخدام التعرّف الضوئي على الحروف، أو OCR. غالبًا ما تستخدم الأنظمة الحديثة تعلّم الآلة لهذا النوع من القراءة. يحدد النظام مناطق النص المحتملة ومواقعها. يعيد كلمات يمكنك تحديدها ونسخها. [[المصدر 1]](https://developers.google.com/ml-kit/vision/text-recognition/v2) [[المصدر 2]](https://developers.google.com/ml-kit/vision/text-recognition/v2/android) [[المصدر 3]](https://support.apple.com/en-ie/guide/iphone/iph37fdd714b/ios)

بقلم [أحمدرضا صمدي](https://a-samadi.com/ar/about.html) · 10 أكتوبر 2026 · [النسخة الإنجليزية](https://a-samadi.com/writing/how-photo-text-recognition-works.html)

تحديث ١٥ ديسمبر ٢٠٢٦

## نظرة سريعة

شرائح أصلية بلون وردي باستيل. الرسومات مبسّطة وليست لقطات منتجات.

## العثور

يحدد المناطق التي تبدو كنص.

## التعرّف

يحوّل الأنماط البصرية إلى حروف.

## الاستخدام

يعيد كلمات يمكنك تحديدها ونسخها.

## الصورة لا تبدأ كنص قابل للتحرير

تسجّل الكاميرا الضوء واللون، لا الحروف التي يحفظها برنامج الكتابة. يعمل OCR كجسر: يحوّل النص الظاهر في الصورة إلى حروف معروفة.

المصدر: [Google ML Kit: Text recognition v2](https://developers.google.com/ml-kit/vision/text-recognition/v2)

## كيف يجد النظام النص داخل الصورة؟

يحدد النظام مناطق النص المحتملة ومواقعها. ويمكن أن ينظّم النتيجة إلى كتل وسطور وكلمات ورموز منفردة. الصناديق في الشرائح توضيح لهذه الخطوة، وليست تسجيلًا للعملية الداخلية لهاتف معين.

المصدر: [Google ML Kit: Text recognition v2](https://developers.google.com/ml-kit/vision/text-recognition/v2)

## ثم يتعرّف على الأنماط

تستخدم أدوات التعرّف الحديثة نماذج مدرّبة للتعرّف على أنماط الحروف والكلمات في الصور. والنتيجة بيانات نصية ومعلومات مثل مكان ظهورها. قد تختلف الخطوات واللغات والنماذج بين الأدوات. يشرح هذا التسلسل المبسّط الفكرة، لا خوارزمية واحدة لكل الأنظمة.

المصدر: [Google ML Kit: Text recognition v2](https://developers.google.com/ml-kit/vision/text-recognition/v2) · [Google ML Kit: Recognize text in images on Android](https://developers.google.com/ml-kit/vision/text-recognition/v2/android)

## الآن يمكنك التحديد والنسخ أو الترجمة

يمكن لواجهة الهاتف وضع مقابض تحديد فوق النص المعروف لتنسخه إلى تطبيق آخر. Live Text من Apple مثال على ذلك. قد تحدث الترجمة أو فتح رابط أو إجراء آخر بعد التعرّف؛ وهذه ميزات إضافية وليست مهمة قراءة الحروف نفسها.

المصدر: [Apple: Interact with text in a photo or video on iPhone](https://support.apple.com/en-ie/guide/iphone/iph37fdd714b/ios)

## الصورة الواضحة تمنح النموذج فرصة أفضل

قد تصعّب ضبابية الصورة والحروف الصغيرة والانعكاس والزوايا غير المناسبة عملية التعرّف. استخدم إضاءة كافية واجعل النص واضحًا وفي بؤرة التركيز. تختلف اللغات وأنظمة الكتابة المدعومة بحسب الأداة؛ فلا تقرأ كل أداة كل اللغات.

المصدر: [Google ML Kit: Text recognition v2](https://developers.google.com/ml-kit/vision/text-recognition/v2) · [Google ML Kit: Recognize text in images on Android](https://developers.google.com/ml-kit/vision/text-recognition/v2/android)

## هل يعني نسخ النص أنه صحيح؟

قد يخلط OCR بين حروف متشابهة أو يفوّت تفصيلًا صغيرًا. راجع الأسماء والتواريخ والمبالغ والأرقام المرجعية في الأصل قبل استخدامها. التعرّف على النص لا يثبت صحة ادعاء المستند. وتختلف المعالجة بحسب التطبيق: تعمل بعض الأدوات على الجهاز، وقد ترسل خدمات أخرى الصورة إلى خادم. افحص معلومات الخصوصية قبل مسح مواد حساسة.

المصدر: [Google ML Kit: Recognize text in images on Android](https://developers.google.com/ml-kit/vision/text-recognition/v2/android) · [Apple: Interact with text in a photo or video on iPhone](https://support.apple.com/en-ie/guide/iphone/iph37fdd714b/ios) · [Microsoft Learn: Call the Azure Vision Read API](https://learn.microsoft.com/en-us/azure/cognitive-services/Computer-vision/how-to/call-read-api)

## شاهد الشرح في الشرائح

تشرح هذه الرسومات الأصلية الآلية. نص الشرائح باللغة الإنجليزية.

عرض جميع الشرائح الإنجليزية: 10

شريحة 1 / 10

شريحة 2 / 10

شريحة 3 / 10

شريحة 4 / 10

شريحة 5 / 10

شريحة 6 / 10

شريحة 7 / 10

شريحة 8 / 10

شريحة 9 / 10

شريحة 10 / 10

[تنزيل الشرائح الإنجليزية بصيغة PDF](https://a-samadi.com/assets/writing/how-photo-text-recognition-works/how-photo-text-recognition-works-carousel.pdf)

## المصادر

تمت مراجعة المراجع الأصلية في 10 أكتوبر 2026. قد يختلف دعم المنتجات وسلوكها.

- [Google ML Kit: Text recognition v2](https://developers.google.com/ml-kit/vision/text-recognition/v2)

- [Google ML Kit: Recognize text in images on Android](https://developers.google.com/ml-kit/vision/text-recognition/v2/android)

- [Apple: Interact with text in a photo or video on iPhone](https://support.apple.com/en-ie/guide/iphone/iph37fdd714b/ios)

- [Apple Support: Copy and translate text from photos](https://support.apple.com/en-us/120004)

- [Apple Newsroom: iOS 15 is available today](https://www.apple.com/newsroom/2021/09/ios-15-is-available-today/)

- [Google: ML Kit guides](https://developers.google.com/ml-kit/guides)

- [Microsoft Learn: Call the Azure Vision Read API](https://learn.microsoft.com/en-us/azure/cognitive-services/Computer-vision/how-to/call-read-api)

[كيف تتحقق من الادعاء المصاحب لصورة؟](https://a-samadi.com/ar/writing/verify-ai-image-claims.html)
