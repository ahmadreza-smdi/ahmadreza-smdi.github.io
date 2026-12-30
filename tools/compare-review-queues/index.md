---
canonical: "https://a-samadi.com/tools/compare-review-queues/"
language: "en"
title: "Compare review queues with missing labels | Ahmadreza Samadi"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & CTO, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/tools/compare-review-queues/#page", "datePublished": "2026-12-30T06:29:54+03:30", "dateModified": "2026-12-30T08:22:49+03:30"}]
---

# Compare review queues with missing labels

To find which rule sends more errors to a person, check the cases that change lists. In my property test, I knew the outcomes on the current list. It took 25 more checks to establish a tie. The 87 files outside both lists could not change it.

[Ahmadreza Samadi](https://a-samadi.com/about.html) · Human review of automated decisions

[Try three outcomes](https://a-samadi.com/tools/compare-review-queues/#cases) · [Check the calculation](https://a-samadi.com/tools/compare-review-queues/#example) · [Fill the remaining places](https://a-samadi.com/tools/compare-review-queues/#next-reviews) · [Support example](https://a-samadi.com/tools/compare-review-queues/#research)

## Can you stop after checking 20 of 25 files?

The current list A contains 15 large errors. List B shares 7 of them and adds 25 files. A label tells us whether an estimate has a large error. Try three hypothetical results from the first 20 checks. Each leaves 5 files unchecked.

2 large errors in the first 20 checks

B contains between 9 and 14 large errors. A stays ahead even if all 5 remaining files contain errors.

5 large errors in the first 20 checks

B contains between 12 and 17 large errors. Keep checking. A can win, B can win or the lists can tie.

9 large errors in the first 20 checks

B contains between 16 and 21 large errors. B is already ahead, even if the remaining 5 estimates are all correct.

Start with the 7 shared errors. Add the errors found in the new files to get B’s minimum. Add the 5 unchecked files to get its maximum. [Download all 351 combinations of checks and errors (CSV)](https://a-samadi.com/tools/compare-review-queues/remaining.csv)

## Compare your own lists

Match the same case IDs. Count cases in both lists, only A, only B and neither. For each group, enter the total, confirmed errors and unknowns. Keep unchecked cases in the unknown count. The calculator needs no customer records.

If both lists still contain unchecked cases, the calculator accounts for missing labels on either side. [Download the offline calculator](https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/review-switch-v1.0.0/Samadi-Review-Switch.html)

## Why did the tie require all 25 checks?

I used 157 historical sales in Taiwan. Each unit price estimate was the median of the five nearest earlier sales. A large error was a gap of at least 20% of the recorded unit price. Both rules selected 45 estimates across four periods.

A ranked files by distance to the fifth nearest sale, farthest first. B ranked them by price range, widest first. The lists shared 20 files with 7 large errors. The files unique to A contained 8 large errors. For B to win, its 25 new files must contain at least 9 errors. A wins as soon as 18 of those files are confirmed free of large errors.

The new files actually had 8 large errors and 17 other estimates. Each list selected 15 large errors. With even one new label missing, the tie was still uncertain. Checking outside both lists revealed 14 more large errors that neither rule selected.

Stop early only if the question is which list contains more errors. To learn what both lists miss, also check cases outside them.

With 29 places, the distance rule selected 13 large errors and the price range rule selected 9. Expanding both lists by 16 places brought in 2 more large errors by distance and 6 by price range. Only one sale appeared in both groups of additional files. [Which files entered each list?](https://a-samadi.com/writing/property-data-enrichment.html#more-reviews)

[All 157 sales and both rankings (CSV)](https://a-samadi.com/tools/compare-review-queues/review-capacity.csv) · [Two studies and the dataset (RIS)](https://a-samadi.com/tools/compare-review-queues/property-sources.ris)

## What if the first 29 review choices are fixed?

In Ahmadreza Samadi’s test on 157 historical sales in Taiwan, 29 files were already chosen by distance. For the next 16 places, continuing by distance selected 2 more large errors. Switching to price range selected 5.

The earlier result of 6 starts with a different list. Keeping the same 29 files gives both options the same 13 initial errors. With 45 places, the totals are 15 and 18. A large error here means a gap of at least 20% of the recorded unit price. The test counts selections. It cannot tell us what a reviewer would correct.

Sale 221 ranked fourteenth by distance and first by price range. With five places taken and three to add in its period, only the change of rule brings it to review. [Check the selections and assumptions](https://github.com/ahmadreza-smdi/ai-decision-check/blob/7c6285cb913ab121813df8bb55e24603bd4deab0/property/extra-reviews/README.md)

[Download the offline worksheet (ZIP)](https://a-samadi.com/tools/compare-review-queues/Samadi-Next-Reviews-1.0.zip). Extract the ZIP and open Next-en.html. Paste two full rankings of anonymous IDs, the files already chosen and the number of new places. The worksheet shows which files only one option adds. It also includes all four periods of the sales example.

[Run the Python notebook](https://github.com/ahmadreza-smdi/ai-decision-check/blob/7c6285cb913ab121813df8bb55e24603bd4deab0/property/extra-reviews/extra-reviews.ipynb) · [Cite this analysis and the data (RIS)](https://a-samadi.com/tools/compare-review-queues/next-reviews.ris)

## When can a support team stop earlier?

I kept a word classifier fixed on 3,080 English BANKING77 requests. A selected disagreements with a second classifier. B selected small gaps between the top two scores. Each queue had 351 requests. An error here means a mismatch with the supplied category.

Of 172 requests unique to B, 103 had mismatches. A alone had 98. Once the team finds the 99th mismatch among B’s new requests, B must lead. Checking them all gives the exact difference of 5. The order of checks determines when that threshold is reached.

[Study and source code](https://github.com/ahmadreza-smdi/ai-decision-check/blob/review-switch-v1.0.0/review-switch/README.md) · [48 worked comparisons (CSV)](https://a-samadi.com/tools/compare-review-queues/examples.csv)

These examples use previously known outcomes. The partial checks are simulated. The counts cannot establish how many errors a person would correct, what a mistake costs or how either rule performs on future cases.

Analysis by Ahmadreza Samadi with AI assistance, without independent review. Data adapted from I-Cheng Yeh and Casanueva et al. [UCI sale data](https://doi.org/10.24432/C5J30W) · [BANKING77 paper](https://aclanthology.org/2020.nlp4convai-1.5/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

## What must stay fixed?

Use one set of decisions and one definition of error before any correction. Only the rule for selecting cases can change. If a new model also changes the answers, compare the models on the same test cases instead.

[All business AI tools](https://a-samadi.com/tools/) · [Compare two models on your workload](https://a-samadi.com/tools/compare-ai-models/)
