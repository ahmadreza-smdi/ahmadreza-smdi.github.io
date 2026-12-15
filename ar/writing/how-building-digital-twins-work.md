---
canonical: "https://a-samadi.com/ar/writing/how-building-digital-twins-work.html"
language: "ar"
title: "كيف يمكن أن يكون للمبنى نسخة رقمية حيّة؟ | أحمدرضا صمدي"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & Technical Lead, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/ar/writing/how-building-digital-twins-work.html#article", "datePublished": "2026-10-11T00:08:56+03:30", "dateModified": "2026-12-15T11:42:09+03:30"}, {"entity": "https://a-samadi.com/ar/writing/how-building-digital-twins-work.html", "dateModified": "2026-12-15T11:42:09+03:30"}]
---

شرح مبسّط للتكنولوجيا اليومية

# كيف يمكن أن يكون للمبنى نسخة رقمية حيّة؟

يمكن أن يكون للمكتب نسخة ثانية على الشاشة. الجزء المفيد هو الاتصال: تستطيع بيانات المبنى الحقيقي تحديث النموذج الرقمي، فتساعد الناس على فهم ما يحدث وتحديد المكان الذي ينبغي فحصه.

بقلم [أحمدرضا صمدي](https://a-samadi.com/ar/about.html) · ١١ أكتوبر ٢٠٢٦ · تحديث ١٥ ديسمبر ٢٠٢٦ · [النسخة الإنجليزية](https://a-samadi.com/writing/how-building-digital-twins-work.html)

## نظرة سريعة

يربط التوأم الرقمي للمبنى نموذج المساحات والمعدات ببيانات التشغيل. استخدمه لتحديد موقع حالة ما واتخاذ قرار بشأن ما ينبغي فحصه، مع التحقق من وقت تحديث القراءات. ارتفاع حرارة غرفة لا يثبت تعطل أحد المكونات، والنموذج المتصل لا يضمن توفيرًا.

شرائح أصلية بلون أصفر باستيل. الرسومات مبسّطة وليست لقطات منتجات.

## القياس

تجمع المستشعرات قراءات من المبنى.

## الربط

تنتمي كل قراءة إلى غرفة أو قطعة معدات.

## الاستخدام

يفحص الناس النموذج المحدّث ويقررون ما يحتاج إلى مراجعة.

## كيف يحدد النموذج الغرف والمعدات؟

يمثّل النموذج المساحات والمعدات والعلاقات بينها. قد ينتمي مستشعر إلى الغرفة ٣ الموجودة في الطابق ٢. تمنح هذه العلاقات القراءة معنى: ليست مجرد درجة حرارة، بل درجة حرارة في مكان محدد.

المصدر: [Microsoft Learn: Connect an end-to-end Azure Digital Twins solution](https://learn.microsoft.com/en-us/azure/digital-twins/tutorial-end-to-end)

## كيف تصل قراءات المستشعرات إلى النموذج الرقمي؟

يمكن للأجهزة قياس الحرارة أو استهلاك الطاقة أو ظروف أخرى. يربط البرنامج القراءات الواردة بالأصول المناسبة. وقد يعرض النموذج البصري هذه المعلومات بجوار الغرف والأنظمة التي تصفها. المباني والقراءات في هذا العرض أمثلة تعليمية خيالية.

المصدر: [Autodesk Tandem: Features](https://intandem.autodesk.com/features/) · [Microsoft Learn: Connect an end-to-end Azure Digital Twins solution](https://learn.microsoft.com/en-us/azure/digital-twins/tutorial-end-to-end)

## ما مدى حداثة المعلومات على الشاشة؟

يمكن أن يتغير النموذج عند وصول بيانات جديدة. وتعتمد وتيرة التحديث على المستشعرات والاتصالات والبرامج. الانتقال المرسوم من ٢٤ درجة عند ٠٩:٠٠ إلى ٢٨ درجة عند ٠٩:٠٥ ليس قياسًا حقيقيًا ولا وعدًا بسرعة تحديث معينة.

المصدر: [Autodesk Tandem: Features](https://intandem.autodesk.com/features/) · [Microsoft Learn: Connect an end-to-end Azure Digital Twins solution](https://learn.microsoft.com/en-us/azure/digital-twins/tutorial-end-to-end)

## كيف توجّه حرارة الغرفة فحص الصيانة؟

إذا أصبحت غرفة دافئة بشكل غير معتاد، يساعد النموذج المدير على تحديد موقعها وفحص معدات التبريد التي تخدمها. لا تثبت القراءة أي جزء تعطّل. فائدتها هي إعطاء سياق للشخص الذي يتخذ القرار.

المصدر: [Autodesk Tandem: Features](https://intandem.autodesk.com/features/)

## ما الفرق بين التوأم الرقمي ونموذج ثلاثي الأبعاد ثابت؟

يعرض نموذج ثلاثي الأبعاد ثابت ومستقل الشكل والتوزيع. أما توأم المبنى الرقمي فيربط تمثيلًا رقميًا ببيانات تشغيلية. وتتيح بعض الأنظمة المحاكاة أيضًا، مثل تقدير أثر جدول تبريد مختلف قبل تغيير المبنى الحقيقي. يعتمد التقدير على النموذج وافتراضاته.

المصدر: [IBM: What is a digital twin?](https://www.ibm.com/think/topics/digital-twin)

## ماذا ينبغي التحقق منه عندما يتوقف المستشعر عن إرسال البيانات؟

إذا توقف مستشعر عن إرسال البيانات، فقد تبقى آخر قيمة على الشاشة. قد يبدو الرقم القديم دقيقًا من دون أن يصف حالة الغرفة الآن. راجع وقت آخر تحديث وجودة البيانات. التوأم رؤية متصلة ومفيدة، وليس نسخة مطابقة تعرف كل شيء أو تضمن توفير المال.

المصدر: [Autodesk Tandem: Features](https://intandem.autodesk.com/features/) · [Microsoft Learn: Connect an end-to-end Azure Digital Twins solution](https://learn.microsoft.com/en-us/azure/digital-twins/tutorial-end-to-end)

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

[تنزيل الشرائح الإنجليزية بصيغة PDF](https://a-samadi.com/assets/writing/how-building-digital-twins-work/how-building-digital-twins-work-carousel.pdf)

## المصادر

تمت مراجعة المراجع الأصلية في 10 أكتوبر 2026. قد يختلف دعم المنتجات وسلوكها.

- [IBM: What is a digital twin?](https://www.ibm.com/think/topics/digital-twin)

- [Autodesk Tandem: Features](https://intandem.autodesk.com/features/)

- [Microsoft Learn: Connect an end-to-end Azure Digital Twins solution](https://learn.microsoft.com/en-us/azure/digital-twins/tutorial-end-to-end)

[لغة مشتركة لأجهزة المباني مع BACnet](https://a-samadi.com/ar/writing/bacnet-building-devices-common-language.html) · [لماذا يحتاج ذكاء الطقس إلى محطات رصد؟](https://a-samadi.com/ar/writing/why-ai-weather-models-need-local-observations.html)
