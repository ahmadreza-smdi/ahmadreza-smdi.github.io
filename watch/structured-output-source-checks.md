---
canonical: "https://a-samadi.com/watch/structured-output-source-checks.html"
language: "en"
title: "When AI invents a delivery date | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/assets/writing/structured-output-source-checks/film.mp4#video", "uploadDate": "2026-10-30T21:00:23+03:30"}, {"entity": "https://a-samadi.com/watch/structured-output-source-checks.html#webpage", "dateModified": "2026-12-29T09:07:39+03:30"}]
---

# Watch Noor check a delivery date against a quote

Why did the AI fill in a date missing from the quote? A form can accept a date without checking what the supplier promised. Look for a line that states when the goods will arrive. In Noor’s film the field looks complete, but there is no such line. [Comparing values with the quote (0:42)](https://a-samadi.com/watch/structured-output-source-checks.html?t=42.407)

Original English animated explainer with synthetic-voice narration, English captions and the AS+a-samadi.com watermark. Noor, the studio, the supplier quote and the unsupported delivery date are fictional teaching devices, not a product demonstration or a measured model failure. Schema adherence is not a guarantee of factual accuracy; source and business-rule checks remain separate. Features, refusals and incomplete outputs require handling in the actual system.

Read the English film transcript

Noor runs a fictional design studio. She asks an AI to turn a supplier quote into a neat form: supplier, item, quantity and delivery date. The form comes back perfect. Every field is filled, and every value has the right format. But the delivery date isn’t in the quote at all.

That’s the difference between shape and truth. Some AI services offer structured outputs. OpenAI’s documentation says the feature ensures responses adhere to the schema you supply. A schema is the shape: which fields exist, and what kind of value each one holds. The same documentation says structured outputs can still contain mistakes.

In Noor’s atelier, every card fits its slot. But each slot also has a source lamp. The delivery date fits perfectly, and its lamp stays red.

So run three separate checks. First, is the format valid? Second, does each value match the source? Third, does it follow your business rules? If the information isn’t there, the right answer is unknown, not a guess. Leave room in the form for unknown, and send it to a person.

Also plan for the times an AI declines, or stops early. The documentation says refusals can be detected. Your system still has to handle them. And features differ between models and services, so check what your own setup actually supports.

Noor checks the date against the quote, marks it unknown, and asks the supplier. A tidy form is easier to check. It isn’t proof. Check the shape, the source, and the rules. Ahmadreza Samadi. More at a-samadi.com

A fictional quote for 12 chairs says “Offer valid until 14 May”. The assistant puts 14 May in the delivery field. The form accepts it.

Which date belongs in the form?

Keep 14 May as the offer expiry. Mark delivery as unknown and ask the supplier. A useful review records which words support each field.

What if three assistants all say 14 May? They can all copy the same expiry date. Ask each one to point to a delivery promise. The quote still has none. [See what a third check caught in 600 fields with known answers](https://a-samadi.com/studies/ai-document-accuracy/#agreement).

[Check a delivery against two signed counts](https://a-samadi.com/tools/review-ai-answers/#delivery-title)

[Choose another business AI film](https://a-samadi.com/press.html#film-tests)

By [Ahmadreza Samadi](https://a-samadi.com/about.html). [Explanation and sources](https://a-samadi.com/writing/structured-output-source-checks.html).

[Watch the hotel quote and version check](https://a-samadi.com/watch/rag-check-business-records.html)
