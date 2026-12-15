---
canonical: "https://a-samadi.com/ar/writing/small-ai-models-task-routing-explained.html"
language: "ar"
title: "اختيار نموذج ذكاء اصطناعي أصغر | أحمدرضا صمدي"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi"}
dates: [{"entity": "https://a-samadi.com/ar/writing/small-ai-models-task-routing-explained.html#article", "datePublished": "2026-10-13T13:31:09+03:30", "dateModified": "2026-12-15T02:39:58+03:30"}, {"entity": "https://a-samadi.com/ar/writing/small-ai-models-task-routing-explained.html", "dateModified": "2026-12-15T02:39:58+03:30"}]
---

شرح مبسّط للتكنولوجيا وتقنيات العقارات

# كيف يمكن لنموذج ذكاء اصطناعي أصغر أن يناسب مهمة مفيدة؟

قد يكون نموذج ذكاء اصطناعي أصغر مفيدًا عندما يلبي متطلبات مهمة محددة بوضوح. ابدأ بالإجابة المطلوبة، واختبر الحالات الصعبة، واحتفظ بمسار للاستثناءات. انخفاض سعر الاستدعاء مفيد داخل سير عمل ينتج نتائج مقبولة. الاستدعاءات وإعادة المحاولة والأدوات والتوجيه والمراجعة تؤثر في تكلفة النتيجة المقبولة. [[المصدر 1]](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) [[المصدر 2]](https://platform.claude.com/docs/en/about-claude/pricing)

بقلم [أحمدرضا صمدي](https://a-samadi.com/ar/about.html) · ١٣ أكتوبر ٢٠٢٦ · [النسخة الإنجليزية](https://a-samadi.com/writing/small-ai-models-task-routing-explained.html) · تحديث ١٥ ديسمبر ٢٠٢٦

شرائح أصلية بلون اللافندر الباستيل مع رسومات توضيحية مبسّطة.

## حدّد المهمة

اختر مهمة محددة بقواعد واضحة للمخرجات ومسار للمراجعة.

## اختبر النتيجة

راجع أمثلة ذات إجابات معروفة وحالات غامضة والأخطاء وزمن الاستجابة.

## احسب التكلفة كاملة

الاستدعاءات وإعادة المحاولة والأدوات والتوجيه والمراجعة تؤثر في تكلفة النتيجة المقبولة.

## لماذا نتحدث عن النماذج الأصغر هذا الأسبوع؟

قدمت Anthropic نموذج Haiku 5.5 في ٧ أكتوبر ٢٠٢٦ للمهام المحددة والمتكررة. وما زال الإعلان يميز النماذج الأكبر للمهام المعقدة. هذا الإصدار المؤرخ هو الصلة الخبرية الحديثة لهذا الشرح، وليس دليلًا على أن النموذج الأصغر أفضل لكل مهمة أو أن معايير الشركة تتنبأ بنتائجك.

المصدر: [Anthropic: Introducing Claude Haiku 5.5](https://www.anthropic.com/claude-haiku-5-5) · [Anthropic: Claude Haiku model page](https://www.anthropic.com/claude/haiku)

## كيف تبدو المهمة المحددة؟

يتلقى تطبيقنا الافتراضي رسائل دعم. المهمة هي تصنيف كل رسالة ضمن تسجيل الدخول أو الرفع أو أخرى، وفق قواعد واضحة. لا أستطيع تسجيل الدخول مثال افتراضي للفئة الأولى، وفشل رفع الصورة مثال للفئة الثانية. تذهب الرسالة خارج الفئات المحددة إلى المراجعة. هذه تصنيفات متوقعة في مثال أصلي، وليست مخرجات فعلية من نموذج. الحدود الواضحة تجعل التقييم ممكنًا.

المصدر: [Claude Platform: Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)

## كيف تتحقق من نجاحه؟

استخدم أمثلة بإجابات معروفة وأدرج مدخلات غامضة وغير معتادة وناقصة. قارن الخيارات على مجموعة المهام المناسبة نفسها. افحص الأخطاء واتساق الإجابات وزمن الاستجابة والتكلفة وفق المتطلبات التي حددتها. الإجابة المقنعة أو قول النموذج إنه واثق لا يثبت صحتها. هذه عملية تقييم مقترحة؛ لم يُختبر أي نموذج من أجل هذا المنشور.

المصدر: [Claude Platform: Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)

## ما المقصود بالتوجيه؟

يختار التوجيه مسار العمل. قد تذهب المهمة المحددة والمتكررة إلى نموذج أصغر. ويمكن إحالة نتيجة غامضة أو فحص غير ناجح أو طلب معقد إلى نموذج أقوى أو شخص. حدد هذا المسار البديل بوضوح وافحص نتيجته أيضًا. النموذج الأقوى خيار آخر، وليس ضمانًا تلقائيًا لحل الحالة الصعبة. الرسم تصميم تصوري، وليس نظامًا منشورًا.

المصدر: [Anthropic: Introducing Claude Haiku 5.5](https://www.anthropic.com/claude-haiku-5-5) · [Claude Platform: Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) · [Anthropic: Claude Haiku model page](https://www.anthropic.com/claude/haiku)

## كيف يعمل الحساب الافتراضي؟

افترض أن كل طلب من ١٠٠ طلب يحصل على استدعاء أولي برسوم مخترعة قدرها ٠٫٠٢ دولار: ١٠٠ ضرب ٠٫٠٢ يساوي دولارين. وافترض أن ٢٠ طلبًا تحتاج إلى استدعاء إضافي برسوم مخترعة قدرها ٠٫٢٠ دولار: ٢٠ ضرب ٠٫٢٠ يساوي ٤ دولارات. مجموع رسوم النموذج ٦ دولارات عبر ١٢٠ استدعاء. إرسال الطلبات الأولية المئة كلها عبر مسار ٠٫٢٠ دولار يعطي ١٠٠ ضرب ٠٫٢٠ يساوي ٢٠ دولارًا. هذه الرسوم والإحالات العشرون افتراضات، وليست أسعار Haiku أو معدل أخطاء أو توفيرًا مقاسًا أو دليلًا على جودة متساوية.

## ما الذي لا يشمله مجموع الاستدعاءات؟

لا يشمل الحساب تكلفة التوجيه وإعادة المحاولة ورسوم الأدوات ووقت الشخص الذي يفحص المخرجات. ولا يوضح عدد النتائج التي تجتاز المراجعة. قارن التكلفة الكاملة لكل نتيجة مقبولة بعد استيفاء كل خيار لمعيار الجودة المناسب. قد تغير المحاولة الأرخص التي تحتاج إلى تصحيح أكثر نتيجة المقارنة. يوضح المثال سؤالًا ينبغي قياسه، وليس توقعًا لتوفير شركة.

المصدر: [Claude Platform: Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) · [Claude Platform: Pricing](https://platform.claude.com/docs/en/about-claude/pricing)

## ماذا تتحقق منه قبل الاختيار؟

تحقق من الوصول الحالي إلى النموذج في المنتج والمزود والحساب الذي تنوي استخدامه. اقرأ أسعار API الحالية؛ لا تعتبر اسم النموذج سعرًا ثابتًا لكل استدعاء ولا تفترض أن الاشتراك يغطي عبء العمل. يمكن أن تؤثر المدخلات والمخرجات وطول الطلب والتخزين المؤقت ومستوى الجهد والأدوات في الفاتورة. طابق النموذج مع المهمة، واختبر المخرجات، واحتفظ بمسار للمراجعة، وقارن عبء العمل كاملًا.

المصدر: [Anthropic: Introducing Claude Haiku 5.5](https://www.anthropic.com/claude-haiku-5-5) · [Claude Platform: Pricing](https://platform.claude.com/docs/en/about-claude/pricing) · [Anthropic: Claude Haiku model page](https://www.anthropic.com/claude/haiku)

## شاهد الشرح في الشرائح

تشرح هذه الرسومات الأصلية الآلية. نص الشرائح باللغة الإنجليزية.

عرض جميع الشرائح الإنجليزية: 8

شريحة 1 / 8

شريحة 2 / 8

شريحة 3 / 8

شريحة 4 / 8

شريحة 5 / 8

شريحة 6 / 8

شريحة 7 / 8

شريحة 8 / 8

[تنزيل الشرائح الإنجليزية بصيغة PDF](https://a-samadi.com/assets/writing/small-ai-models-task-routing-explained/small-ai-models-task-routing-explained-carousel.pdf)

## المصادر

تمت مراجعة المصادر الأصلية في 2026-10-12. يوضح الشرح تواريخ الإعلانات وينسب تقارير المشغّلين إليهم؛ قد تتغير الإتاحة والشروط.

- [Anthropic: Introducing Claude Haiku 5.5](https://www.anthropic.com/claude-haiku-5-5)

- [Claude Platform: Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)

- [Claude Platform: Pricing](https://platform.claude.com/docs/en/about-claude/pricing)

- [Anthropic: Claude Haiku model page](https://www.anthropic.com/claude/haiku)
