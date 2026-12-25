---
canonical: "https://a-samadi.com/writing/jev-ai-decision-model.html"
language: "en"
title: "What Is Jev? TypeSafe AI’s Decision Model Explained"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi"}
dates: [{"entity": "https://a-samadi.com/writing/jev-ai-decision-model.html#article", "datePublished": "2026-09-25", "dateModified": "2026-12-25T16:02:28+03:30"}, {"entity": "https://a-samadi.com/writing/jev-ai-decision-model.html", "dateModified": "2026-12-25T16:02:28+03:30"}]
---

Analysis · AI decision models

# Jev: an AI decision model, not another chatbot

Jev is TypeSafe AI’s model for choosing among options defined by an application. To see whether it fits a workflow, specify the available choices, compare its decisions with examples you can check and count the results you would accept. A well-formed answer can still choose the wrong option. [[Source 1]](https://typesafe.ai/blog/introducing-system-one-models-and-jev) [[Source 2]](https://docs.typesafe.ai/introduction)

Continue reading: [AI for property decisions](https://a-samadi.com/topics/ai-real-estate.html) · [Signature ideas](https://a-samadi.com/ideas.html)

By [Ahmadreza Samadi](https://a-samadi.com/about.html) · 25 September 2026

Updated 25 December 2026

## At a glance

According to TypeSafe, Jev answers within options an application defines. A structured answer can still be the wrong decision, and the cited benchmark is not a general model ranking. In the test I propose, confidence thresholds would be checked on held-out workflow data, uncertain cases would be reviewed, and permissions and final actions would stay in application code.

On 15 September 2026, [TypeSafe AI introduced Jev](https://typesafe.ai/blog/introducing-system-one-models-and-jev) and what it calls System One models. The pitch is not a better conversation partner. It is a model designed to sit inside an application at the moment software needs a judgment, such as deciding where an incoming message should go next.

## What is Jev?

According to [TypeSafe’s documentation](https://docs.typesafe.ai/introduction), Jev takes application state and typed questions, then returns choices, scores or probability-like values that code can use directly. Instead of producing an open-ended paragraph, it answers within the options you define.

TypeSafe describes Jev’s sampling as parallel rather than autoregressive: it does not generate its answer token by token the way a chatbot writes text. That is the company’s description of its own architecture, and I treat it as a vendor claim until independent work examines it.

## How can a decision model and a generative model work together?

Imagine a message arriving at a business: “I need help with my account.” Should it go to sales, to support, or to a person for review? A decision model can look at the message and pick support from the allowed options. A generative model such as GPT or Claude can then draft a helpful reply.

One model helps decide what happens next; another helps explain or create. They can work together. GPT and Claude can also produce structured outputs, so the distinction is specialization and workflow design, not a claim that only Jev can return a structured answer.

## What the early evidence shows

On 22 September 2026, [OpenRouter compared Jev 1.13 with Claude Opus 5](https://openrouter.ai/blog/insights/jev-vs-claude-opus-5-classification/) on the Banking77 intent-classification test split:

- Accuracy: 81.0% for Jev 1.13, compared with 84.4% for Claude Opus 5.

- Median round-trip latency: 175 ms for Jev, compared with 2,266 ms.

- Billed cost per 1,000 requests: $0.11 for Jev, compared with $2.42.

That is a meaningful trade-off: a modest accuracy gap in exchange for much lower latency and cost. The scope, however, is narrow: one domain, one prompt design, and Opus was run with reasoning disabled. It is not a general model ranking.

OpenRouter also found that Jev’s confidence was not calibrated as a probability on this dataset. A high score should not be read as a matching chance of being right until you have checked it against your own data.

## How I would test Jev

I would test Jev as a routing layer rather than as a replacement for a whole workflow:

- Classify each case into a defined set of options.

- Apply a confidence threshold validated on held-out data from the real workflow.

- Escalate uncertain cases to a larger model or a human reviewer.

- Keep exact rules, permissions and final actions in application code.

Then measure what matters end to end: accuracy, review rate, latency and cost per accepted decision. That last measure applies a framework I use for any AI workflow, described in [AI cost per accepted result](https://a-samadi.com/writing/ai-cost-per-verified-result.html).

## Can a structured answer still be the wrong decision?

A typed answer cannot drift outside its allowed format, but it can still be the wrong decision. Structure makes an output easier to use; it does not make it correct. Test with real examples, and keep uncertain cases open for review.

## Continue the discussion

I wrote an [eight-page technical LinkedIn document](https://www.linkedin.com/feed/update/urn:li:activity:7509183536575176704/) on Jev for engineering readers and a [simple Instagram explainer](https://www.instagram.com/p/DdtJkPbCjAl/) for a general audience. Related reading: [Connected AI apps: access, scope and approval](https://a-samadi.com/writing/connected-ai-apps.html) and [Start with the decision, then build the AI](https://a-samadi.com/writing/start-with-the-decision.html).

## Keep a record of the routing experiment

Before using the workbook, match every retry to an exact result ID, even if the status says “Ready”. The last rows counted are 16 on Results and 36 on Attempts. [Check retries and missing charges offline (ZIP)](https://a-samadi.com/assets/resources/Samadi-Retry-Check-1.0.zip)

For a reusable experiment record, open the [AI workflow cost ledger](https://github.com/ahmadreza-smdi/ai-workflow-cost) and its [English experiment workbook](https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/v0.1.1/AI-Workflow-Experiment.xlsx). The workbook uses fictional teaching data. Read the acceptance rules and limitations before reusing it; an accepted-result label is not independent verification of output quality.

## Sources

- TypeSafe AI, [“Introducing System One Models & Jev”](https://typesafe.ai/blog/introducing-system-one-models-and-jev), 15 September 2026.

- TypeSafe AI, [documentation: introduction](https://docs.typesafe.ai/introduction), checked 25 September 2026.

- OpenRouter, [“Is Jev as Accurate as Frontier Models at Classification?”](https://openrouter.ai/blog/insights/jev-vs-claude-opus-5-classification/), 22 September 2026.
