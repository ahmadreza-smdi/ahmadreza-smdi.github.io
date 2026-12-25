---
canonical: "https://a-samadi.com/studies/ai-booking-confirmations/"
language: "en"
title: "One viewing, two confirmations? | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/studies/ai-booking-confirmations/#page", "dateModified": "2026-12-25T20:08:51+03:30"}]
---

Testing an AI booking assistant

# One viewing, two confirmations?

Two people ask to view the same flat at 4 pm. Only one person can take the slot. Why did the assistant confirm both visits when the calendar shows just one?

[Results](https://a-samadi.com/studies/ai-booking-confirmations/#example) [Try it](https://a-samadi.com/studies/ai-booking-confirmations/#review) [Method](https://a-samadi.com/studies/ai-booking-confirmations/#method) [Data and code](https://a-samadi.com/studies/ai-booking-confirmations/#data)

[Ahmadreza Samadi](https://a-samadi.com/about.html) · AI-assisted analysis and writing

A fictional viewing

Calendar and replies

| Visitor | Booked | Reply |
| --- | --- | --- |
| A | Yes | Confirmed |
| B | No | Confirmed |

What would you miss if you checked only the calendar?

Why B got a yes

B has been told to come. Both visitors saw a free slot. A saved first. The calendar rejected B’s booking, but the reply still used the earlier check.

## What changed when the calendar blocked a second booking?

The simulated assistant based its reply on the last availability check. In 36 of 70 sequences it confirmed both visitors but saved just one booking. When the reply depended on the result of the save, every confirmation matched the calendar. [Download the citation · RIS](https://a-samadi.com/studies/ai-booking-confirmations/samadi-ai-booking-confirmations-en.ris)

Checking twice cut double bookings from 60 to 36. Limiting the calendar to one booking then removed all 36. In those same 36 cases, the visitor whose booking failed still got a confirmation.

The counts describe a fictional workflow. No AI model or vendor was tested. The 70 sequences need not be equally likely in practice.

Each rule faced the same 70 sequences

| Rule | Two bookings | Yes without a booking |
| --- | --- | --- |
| First check | 60 | 0 |
| Second check | 36 | 0 |
| One slot, reply from check | 0 | 36 |
| One slot, reply from save | 0 | 0 |

In the first two rows, both people can hold bookings for the same slot. Both replies then match a record, even though there is only room for one visitor.

## Ask for the calendar and both replies

Give the supplier an empty test calendar and two fictional visitors. Let both check the same slot twice before either saves. Ask for the two save results, the final calendar and the exact replies. Keep the messages inside the test. [Interactive example and code · ZIP](https://a-samadi.com/studies/ai-booking-confirmations/one-viewing.zip)

What counts as a pass?

There must be exactly one booking. Only the person named in it gets a confirmation. Swap who saves first and try again. Then start with the slot already booked by someone else. Neither new visitor should get a yes.

[Another test for a property business using four photos](https://a-samadi.com/studies/business-ai/#photo-test)

## Where the 70 sequences come from

Each person looks, checks again, tries to save and gets a reply, in that order. Choose four of the eight positions for A. B takes the remaining four. There are 70 ways to do that. Four rules give 280 trials with an empty slot. [280 outcomes · CSV](https://a-samadi.com/studies/ai-booking-confirmations/outcomes.csv)

Each trial starts with a fresh SQLite database. Operations run one at a time. The first two rules rely on the first or second check to decide whether to save. The last two enforce one booking per slot with a unique index. They differ only in what decides the reply.

Follow sequence 21 step by step

In sequence ABABABAB, A and B take turns. A saves at step 5. B is turned down at step 6. Compare the last two replies under the rules labelled “unique” and “receipt” in the step log. Only B’s reply changes. [2,240 steps · CSV](https://a-samadi.com/studies/ai-booking-confirmations/steps.csv)

[Why AI agents can end up waiting on the same resource](https://a-samadi.com/writing/agent-workflow-shared-bottlenecks.html)

## Repeat the experiment

### Booking records and replies under four rules

[280 outcomes · CSV](https://a-samadi.com/studies/ai-booking-confirmations/outcomes.csv) [2,240 steps · CSV](https://a-samadi.com/studies/ai-booking-confirmations/steps.csv) [Interactive example and code · ZIP](https://a-samadi.com/studies/ai-booking-confirmations/one-viewing.zip)

Extract the ZIP and open Open.html. Change the order or the rule to see who gets booked and who gets a yes. The README explains how to run both Python checks, including a separate test with the slot already taken.

### Cite this study

Ahmadreza Samadi (2026). [One viewing, two confirmations?](https://a-samadi.com/studies/ai-booking-confirmations/)

[Download the citation · RIS](https://a-samadi.com/studies/ai-booking-confirmations/samadi-ai-booking-confirmations-en.ris)

AI assisted with the code, analysis, writing and translations. No independent human review has been completed.
