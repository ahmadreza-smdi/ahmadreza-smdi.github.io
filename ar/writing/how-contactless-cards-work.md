---
canonical: "https://a-samadi.com/ar/writing/how-contactless-cards-work.html"
language: "ar"
title: "كيف تعمل بطاقة الدفع اللاتلامسي من دون بطارية داخلها؟"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & Technical Lead, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/ar/writing/how-contactless-cards-work.html#article", "datePublished": "2026-10-10T03:05:36+03:30", "dateModified": "2026-12-15T02:39:58+03:30"}, {"entity": "https://a-samadi.com/ar/writing/how-contactless-cards-work.html", "dateModified": "2026-12-15T02:39:58+03:30"}]
---

شرح مبسّط للتكنولوجيا اليومية

# كيف تعمل البطاقة اللاتلامسية من دون بطارية؟

لا تحتاج بطاقتك المصرفية اللاتلامسية العادية إلى بطارية تُشحن. يمنحها جهاز الدفع قليلًا من الطاقة عندما تقرّبها، وتستخدم الشريحة هذه الطاقة للتواصل. يولّد القارئ مجالًا مغناطيسيًا متغيرًا. يشغّل ملف داخل البطاقة شريحتها. تتبادل الشريحة بيانات المعاملة مع القارئ. وهذا جزء من الاتصال قريب المدى المستخدم في الدفع اللاتلامسي. [[المصدر 1]](https://nfc-forum.org/learn/what-nfc-does) [[المصدر 2]](https://www.emvco.com/emv-technologies/emv-contactless-chip/)

بقلم [أحمدرضا صمدي](https://a-samadi.com/ar/about.html) · 10 أكتوبر 2026 · [النسخة الإنجليزية](https://a-samadi.com/writing/how-contactless-cards-work.html)

تحديث ١٥ ديسمبر ٢٠٢٦

## نظرة سريعة

شرائح أصلية بلون وردي باستيل. الرسومات مبسّطة وليست لقطات منتجات.

## الطاقة

يولّد القارئ مجالًا مغناطيسيًا متغيرًا.

## الاستجابة

يشغّل ملف داخل البطاقة شريحتها.

## الدفع

تتبادل الشريحة بيانات المعاملة مع القارئ.

## من أين تحصل البطاقة اللاتلامسية على الطاقة؟

ينشئ جهاز الدفع الذي يعمل مجالًا كهرومغناطيسيًا قصير المدى. عندما تقرّب بطاقة سلبية، تستطيع أخذ الطاقة من هذا المجال. وهذا جزء من الاتصال قريب المدى المستخدم في الدفع اللاتلامسي.

المصدر: [NFC Forum: What NFC does](https://nfc-forum.org/learn/what-nfc-does)

## دائرة صغيرة داخل البلاستيك

يلتقط ملف الهوائي داخل البطاقة المجال المتغير. تحوّل البطاقة الطاقة المستقبلة إلى مقدار صغير من الكهرباء تحتاجه الشريحة. توضح الرسومات الهوائي والشريحة بشكل مبسّط، ولا تمثّل التصميم الداخلي لبطاقة مصرفية بعينها.

المصدر: [NFC Forum: What NFC does](https://nfc-forum.org/learn/what-nfc-does) · [STMicroelectronics: ST25 NFC guide](https://www.st.com/resource/en/technical_note/dm00190233-st25-nfc-guide-stmicroelectronics.pdf)

## الاتصال نفسه ينقل البيانات

يتبادل القارئ والشريحة معلومات الدفع. تستجيب الشريحة السلبية العادية بتغيير الحمل الكهربائي الذي تضعه على مجال القارئ. يلتقط القارئ هذه التغيرات الصغيرة كبيانات. تشغّل الطاقة الشريحة، والبيانات هي حوار الدفع. هذا شرح مبسّط لتعديل الحمل.

المصدر: [EMVCo: Communication enhancement of contactless payment devices](https://www.emvco.com/knowledge-hub/emvco-announces-communication-enhancement-of-emv-contactless-payment-devices/) · [STMicroelectronics: ST25 NFC guide](https://www.st.com/resource/en/technical_note/dm00190233-st25-nfc-guide-stmicroelectronics.pdf)

## هل تقريب البطاقة يعني قبول الدفع؟

تشغّل الطاقة المستقبلة الإلكترونيات. أما الدفع فهو معاملة يعالجها نظام الدفع. تقريب البطاقة يتيح التواصل؛ ولا يعني أن الدفع يُقبل تلقائيًا.

المصدر: [EMVCo: EMV Contactless Chip](https://www.emvco.com/emv-technologies/emv-contactless-chip/) · [EMVCo: Communication enhancement of contactless payment devices](https://www.emvco.com/knowledge-hub/emvco-announces-communication-enhancement-of-emv-contactless-payment-devices/)

## التمرير ليس مجرد تسجيل ثابت

تُنشئ مدفوعات EMV اللاتلامسية رمز أمان يُستخدم مرة واحدة لكل معاملة. يساعد ذلك النظام على فحص الدفع بدل الاعتماد فقط على رسالة ثابتة قابلة لإعادة الاستخدام. إنه إجراء أمني، وليس ضمانًا بأن الاحتيال مستحيل.

المصدر: [EMVCo: EMV Contactless Chip](https://www.emvco.com/emv-technologies/emv-contactless-chip/)

## لماذا يجب تقريب البطاقة؟

صُمّم هذا الاتصال للأجهزة القريبة، وليس للتواصل عبر الغرفة. قرّب بطاقة واحدة من الموضع المحدد وانتظر نتيجة الجهاز. قد يختلف طلب الرقم السري أو شرط الموافقة أو الحاجة إلى إدخال البطاقة بحسب البنك والجهاز والمعاملة. شرح غياب البطارية يخص البطاقات السلبية العادية؛ الهواتف والساعات أجهزة مختلفة.

المصدر: [NFC Forum: What NFC does](https://nfc-forum.org/learn/what-nfc-does) · [EMVCo: EMV Contactless Chip](https://www.emvco.com/emv-technologies/emv-contactless-chip/)

## شاهد الشرح في الشرائح

تشرح هذه الرسومات الأصلية الآلية. نص الشرائح باللغة الإنجليزية.

عرض جميع الشرائح الإنجليزية: 9

شريحة 1 / 9

شريحة 2 / 9

شريحة 3 / 9

شريحة 4 / 9

شريحة 5 / 9

شريحة 6 / 9

شريحة 7 / 9

شريحة 8 / 9

شريحة 9 / 9

[تنزيل الشرائح الإنجليزية بصيغة PDF](https://a-samadi.com/assets/writing/how-contactless-cards-work/how-contactless-cards-work-carousel.pdf)

## المصادر

تمت مراجعة المراجع الأصلية في 10 أكتوبر 2026. قد يختلف دعم المنتجات وسلوكها.

- [NFC Forum: What NFC does](https://nfc-forum.org/learn/what-nfc-does)

- [EMVCo: EMV Contactless Chip](https://www.emvco.com/emv-technologies/emv-contactless-chip/)

- [EMVCo: Communication enhancement of contactless payment devices](https://www.emvco.com/knowledge-hub/emvco-announces-communication-enhancement-of-emv-contactless-payment-devices/)

- [NFC Forum: NFC Technology](https://nfc-forum.org/learn/nfc-technology/)

- [STMicroelectronics: ST25 NFC guide](https://www.st.com/resource/en/technical_note/dm00190233-st25-nfc-guide-stmicroelectronics.pdf)

[لماذا تختلف كابلات USB-C رغم تشابه شكلها؟](https://a-samadi.com/ar/writing/why-usb-c-cables-differ.html)
