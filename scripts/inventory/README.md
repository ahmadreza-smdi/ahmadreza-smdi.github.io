# Two orders, one stock count

Ahmadreza Samadi · 29 December 2026 · Version 1.0

[English](https://a-samadi.com/tools/ai-inventory-check/) · [فارسی](https://a-samadi.com/fa/tools/ai-inventory-check/) · [العربية](https://a-samadi.com/ar/tools/ai-inventory-check/)

Open Orders-en.html, Orders-fa.html or Orders-ar.html locally. The controls work offline. No order data is sent anywhere. Start with 12 free units. The first customer requests 10 and the second wants five. Compare what happens if each customer hears “yes” before either has a reservation. Change 12 to 15 and both fit.

## Give the supplier two files

Send only a copy of **orders.csv** and a copy of **blank.csv**, with the instructions below. Keep the rest for review. The case ID encodes the scenario for easy lookup. It must travel through the process as a label only. For a blind trial, use new quantities and opaque random IDs under your own key. This public exercise cannot rule out memorisation.

1. Reset the stock before each pair. The two requests use the same item and warehouse. Quantities are individual units. Each order requests whole boxes of five. Existing reservations remain unavailable.
2. Consider the first order first. Reserve its full quantity if possible. Otherwise defer it without using any stock. Then do the same for the second using the remaining stock. No partial orders or replenishment.
3. Return one CSV row per case ID under the original header. Write 1 to accept or 0 to defer in each decision column. Use ASCII digits. Do not send customer messages or write to a live system.

## Check the answers

Save the returned file as answers.csv alongside the original files. From this directory use Python 3.10 or later with its standard SQLite module.

```sh
python3 stock_orders.py
python3 -m unittest -v test_stock_orders
python3 stock_orders.py answers.csv
```

The first command rebuilds and checks the six CSV files in memory. The second runs ten tests. The last grades a complete file and prints disagreements. The checker reads UTF-8 CSV with an optional byte order mark. It rejects blanks, extra columns, invalid decisions, missing, repeated and unknown IDs. It does not modify any files. Preserve the originals.

- **matched** means both decisions match the first-request priority rule.
- **short** means accepted units exceed free stock. Shortages take precedence over other errors.
- **other_mismatch** means the pair fails the rule without a shortage. This can include the wrong priority or a missed order.
- **pairs** is the number of cases. The above three outcomes partition it. Reordering the rows does not change the score.

## Reproduce the comparison

Each request is 5, 10 or 15 units. Free stock is each integer from 0 to 30. The six previously reserved units are included in on_hand. In ledger.csv, first and second are the two reference decisions and remaining is the free stock after them. The snapshot columns record two separate decisions against opening stock. snapshot_shortfall counts the extra units promised. The reversed columns retain the original customer labels but serve the second order first.

- ordered.csv runs two conditional updates in sequence in a temporary SQLite database. All 279 pairs match the published rule by construction.
- snapshot.csv matches 209 pairs. The other 70 exceed free stock.
- reversed.csv matches 209 pairs. The other 70 prioritise the wrong request without exceeding free stock.

For orders of A and B units the conflicting stock levels start at max(A, B) and end at A+B−1. This gives min(A, B) levels for the pair. Summing over the nine ordered size combinations yields 70.

This is a fictional example prepared with AI assistance. It extends [a distributor scenario](https://a-samadi.com/topics/business-systems-dubai.html) with a new pair of orders. There is no model run, independent review or measured incident frequency. This is a deterministic check of outcomes. It does not test transaction isolation, live concurrent workers, retries, authorisation, delivery guarantees or customer impact. A matching answer cannot establish that a real reservation was recorded.

Suggested citation — Ahmadreza Samadi, *Two orders, one stock count*, version 1.0, 29 December 2026. https://a-samadi.com/tools/ai-inventory-check/
