---
canonical: "https://a-samadi.com/tools/ai-sql-join-check/"
language: "en"
title: "How to check AI-generated SQL totals | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/tools/ai-sql-join-check/#tool", "dateModified": "2026-12-30T18:07:34+03:30"}]
---

# How to check AI-generated SQL totals

Ask for one row per eligible ID. Compare the IDs with the source, then check the amount beside each one. Even a correct total and a correct row count can hide two errors.

[Ahmadreza Samadi](https://a-samadi.com/about.html) · SQL review exercise

## Which two rows are wrong?

Each row gives a US metro code and an estimated number of renter-occupied homes for which rent as a share of income could be calculated in the 2024 American Community Survey.

## Source estimates

Amarillo (11100) · 37,915

Kankakee (28100) · 10,645

Kokomo (29020) · 10,645

Total · 59,205

## Report to check

Amarillo (11100) · 10,645

Kankakee (28100) · 37,915

Kokomo (29020) · 10,645

Total · 59,205

Show the two differences

Amarillo is short by 27,270 homes. Kankakee is high by 27,270. The errors cancel, so both totals are 59,205. Kokomo is correct even though it shares a value with Kankakee in the source.

## What does the total miss across 386 metros?

Ahmadreza Samadi tested all 74,305 possible pairs of 386 metro codes. Swapping the two amounts gave two wrong rows in 74,304 pairs. Every swap preserved the total of 38,677,565 and all 386 IDs.

Only Kankakee and Kokomo had equal values, 10,645 each. Even a difference of one home mattered for Jonesboro (18,544) and Yuba City (18,543).

The swaps were deliberate. This exercise measures what a check can catch. It gives no estimate of how often an AI system makes mistakes.

[Swap results by metro (CSV)](https://a-samadi.com/tools/ai-sql-join-check/metro-swaps.csv) · [Reproduce the swaps in Python](https://github.com/ahmadreza-smdi/ahmadreza-smdi.github.io/blob/main/scripts/build_sql_join_check.py)

Read the CSV from left to right. Each row gives the metro ID, estimated homes, matching area count, possible partners, partners that change the amount and the largest absolute change for that metro. Each pair appears on both sides, so divide the summed partner counts by two.

## Why can a SQL join change the total?

Amarillo matches two area codes. Joining on the metro code counts its 37,915 homes twice. For these three metros that gives 97,120. SUM(DISTINCT units) gives 48,560 because it counts the shared 10,645 only once.

If the second table only determines eligibility, use EXISTS to test for a match. First confirm that the source has one row per metro. Check for missing and extra IDs before comparing amounts.

[Four SQL queries](https://github.com/ahmadreza-smdi/metro-rent-burden/blob/f316b72e92ed47de3c46cd6150cfc0633c79f7a4/joins/example.sql) · [SQLite aggregate functions](https://www.sqlite.org/lang_aggfunc.html)

## Check your own result offline

Unzip the files and open Samadi-SQL-Join-Check.html to try the join examples. The guide explains how to compare a CSV export with the expected rows using Python.

[Offline examples and checker (ZIP)](https://a-samadi.com/tools/ai-sql-join-check/Samadi-SQL-Join-Check-1.0.zip) · [Instructions and data sources](https://github.com/ahmadreza-smdi/metro-rent-burden/blob/f316b72e92ed47de3c46cd6150cfc0633c79f7a4/joins/README.md)

The second table supplies FY 2027 HUD area codes only. Matching codes do not establish identical boundaries. The total is for checking the query, not a national estimate.

[Census table B25070](https://api.census.gov/data/2024/acs/acs1/groups/B25070.html) · [Plan an AI pilot](https://a-samadi.com/tools/ai-pilot-checklist/) · [More evaluation tools](https://a-samadi.com/tools/)
