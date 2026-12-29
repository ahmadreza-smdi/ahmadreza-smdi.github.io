# How many firms use at least three AI technologies?

Ahmadreza Samadi · 29 December 2026 · https://a-samadi.com/tools/ai-use-by-technology/

## What is in this folder?

The European Union's statistical office, Eurostat, publishes the underlying survey estimates. Source dataset [isoc_e_aits](https://ec.europa.eu/eurostat/databrowser/view/isoc_e_aits/default/table?lang=en) was updated on 15 December 2026. The [JSON snapshot](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/isoc_e_aits?format=JSON&lang=EN) was retrieved on 29 December 2026. The original source file is included unchanged.

I selected the annual 2026 estimates for GE10 and C10-T951_X_L. This covers enterprises with at least ten people working for them in selected industries. See [Eurostat's coverage notes](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20261215-2). The comparison of countries, code and interpretation are my work with AI assistance, without independent review. There is no Eurostat endorsement.

## Check the numbers

Extract the ZIP and run `python3 technology_use.py` with Python 3.10 or later. No connection or extra packages are needed. It checks the input version, both CSVs and the flags. A newer source needs a fresh review.

Each row in technology-use.csv compares the same category in one geography under two published units. PC_ENT is the share of all enterprises in scope. PC_ENT_AI_TANY is the share among enterprises using at least one listed AI technology. The latter is read directly from the source. Dividing rounded rates may disagree with the published ratio. The below_to_above_half column is 1 only when the former is strictly below half and the latter strictly above. Include the EU aggregate for context and exclude it from country counts.

TM refers to text mining, PVSG to generating images, video or audio, NLG to generating language, ASR to speech recognition, RPA to workflow or decision support, ML to machine learning for data analysis, IR to image processing and AR to autonomous movement. A company can appear in several categories. GE2 and GE3 cover use of at least two or three of the listed types. These are counts of technology types, not products.

Each country-pairs.csv row represents two different EU members and GE3. Reversed means the larger percentage belongs to a different country after switching the base. Equal published rates in either column produce a tie. The both_gaps_over_1pp marker applies to any row where both absolute differences exceed one percentage point. Of 134 reversals, 109 pass that illustrative test. It is not a significance test. The 351 comparisons reuse countries. They are not independent observations.

For the percentages, cite Eurostat. For this comparison, choose one of the three RIS files matching the language of the article. The alternatives describe the same work.
