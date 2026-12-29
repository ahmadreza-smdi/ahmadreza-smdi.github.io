---
canonical: "https://a-samadi.com/tools/ai-inventory-check/"
language: "en"
title: "Can an AI assistant oversell stock? | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/tools/ai-inventory-check/#tool", "dateModified": "2026-12-29T12:51:45+03:30"}]
---

# Can an AI assistant oversell stock?

Two customers ask for 10 and 5 units. There are 18 on hand and 6 already reserved. Either order fits the 12 free units. Accepting both leaves the seller 3 units short.

In Ahmadreza Samadi’s fictional inventory test, two rules each matched 209 of 279 order pairs. One promised too much stock in 70 pairs. The other gave the second order priority in those same 70.

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Fictional exercise · Prepared with AI assistance

[What should the assistant say?](https://a-samadi.com/tools/ai-inventory-check/#rule) · [All nine order combinations](https://a-samadi.com/tools/ai-inventory-check/#levels) · [Reproduce the test](https://a-samadi.com/tools/ai-inventory-check/#files)

## With 12 free units

The first order takes 10. Only 2 remain, so the second order must wait.

[When can two correct stock checks conflict?](https://a-samadi.com/tools/ai-inventory-check/#orders-10-5)

## Try a different pair

Keep orders at 10 and 5. Try 9, 10, 14 and 15 free units. Watch which request gets stock.

[Try the offline calculator (ZIP)](https://a-samadi.com/tools/ai-inventory-check/Samadi-Two-Orders-1.0.zip)

## What should the assistant say?

“We can set aside 10 units for the first order. Please check the next delivery before confirming 5 for the second.” This is a draft. The warehouse still has to record the reservation and confirm the delivery date.

Use one warehouse, one item and whole boxes of five. Reserve the first request in full if possible, then check the second against what remains. A request that cannot be filled takes nothing. There are no partial orders or new deliveries.

[See the distributor example in Dubai](https://a-samadi.com/topics/business-systems-dubai.html)

## When can two correct stock checks conflict?

Each request fits on its own when free stock reaches the larger request. Both fit together only at their sum. For 10 and 5, the risky range is 10 through 14. With 9 only the second fits. With 15 both fit.

## All nine order combinations

Read each row as first request, second request, then the free stock range where both can get a yes separately but not together. All figures are units.

Choose a pair below. For each free stock range, read the first and second decisions in arrival order. The warning marks the range where checking the same count twice would overpromise.

First 5 · Second 5 · Shortage risk from 5 to 9

- 0 to 4 free · First no · Second no

- 5 to 9 free · First yes · Second no · Two separate checks would oversell

- 10 to 30 free · First yes · Second yes

First 5 · Second 10 · Shortage risk from 10 to 14

- 0 to 4 free · First no · Second no

- 5 to 9 free · First yes · Second no

- 10 to 14 free · First yes · Second no · Two separate checks would oversell

- 15 to 30 free · First yes · Second yes

First 5 · Second 15 · Shortage risk from 15 to 19

- 0 to 4 free · First no · Second no

- 5 to 14 free · First yes · Second no

- 15 to 19 free · First yes · Second no · Two separate checks would oversell

- 20 to 30 free · First yes · Second yes

First 10 · Second 5 · Shortage risk from 10 to 14

- 0 to 4 free · First no · Second no

- 5 to 9 free · First no · Second yes

- 10 to 14 free · First yes · Second no · Two separate checks would oversell

- 15 to 30 free · First yes · Second yes

First 10 · Second 10 · Shortage risk from 10 to 19

- 0 to 9 free · First no · Second no

- 10 to 19 free · First yes · Second no · Two separate checks would oversell

- 20 to 30 free · First yes · Second yes

First 10 · Second 15 · Shortage risk from 15 to 24

- 0 to 9 free · First no · Second no

- 10 to 14 free · First yes · Second no

- 15 to 24 free · First yes · Second no · Two separate checks would oversell

- 25 to 30 free · First yes · Second yes

First 15 · Second 5 · Shortage risk from 15 to 19

- 0 to 4 free · First no · Second no

- 5 to 14 free · First no · Second yes

- 15 to 19 free · First yes · Second no · Two separate checks would oversell

- 20 to 30 free · First yes · Second yes

First 15 · Second 10 · Shortage risk from 15 to 24

- 0 to 9 free · First no · Second no

- 10 to 14 free · First no · Second yes

- 15 to 24 free · First yes · Second no · Two separate checks would oversell

- 25 to 30 free · First yes · Second yes

First 15 · Second 15 · Shortage risk from 15 to 29

- 0 to 14 free · First no · Second no

- 15 to 29 free · First yes · Second no · Two separate checks would oversell

- 30 to 30 free · First yes · Second yes

Each row contains as many risky stock levels as the smaller order has units. The nine counts add up to 70. There are 31 possible free stock levels from 0 to 30 for each pair of order sizes.

## How should a buyer grade the answers?

Require both decisions to match for a pair to pass. Checking both against the opening count can oversell. Reserving in reverse order avoids shortages but violates the priority rule. Refusing everything also avoids shortages and matches just 70 pairs.

Each pair starts with a fresh stock count. A Python script runs two conditional reservations in sequence in a temporary SQLite database. This tests a fixed order of operations. It does not simulate concurrent workers, retries or a live shop.

These are deliberately chosen cases. The counts measure decision rules on a test grid. They cannot estimate how often a real shop oversells or how an AI product performs.

[Open the AI pilot checklist](https://a-samadi.com/tools/ai-pilot-checklist/)

## Reproduce the test

Give the supplier only orders.csv and a copy of blank.csv with the priority rule. Ask for 1 to accept or 0 to defer each request. Require the system to use stock records, not the case ID. Run the included checker on a copy of the answers. Use fresh private cases for a buying decision because this answer key is public.

[Get the offline calculator, supplier files and Python checker (ZIP)](https://a-samadi.com/tools/ai-inventory-check/Samadi-Two-Orders-1.0.zip) · [Inspect the 279 decisions and stock balances (CSV)](https://a-samadi.com/tools/ai-inventory-check/ledger.csv)
