---
canonical: "https://a-samadi.com/studies/rent-own-2026/"
language: "en"
title: "Rent vs. own in 393 US metros | Landlord cash budgets"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi"}
dates: [{"entity": "https://a-samadi.com/studies/rent-own-2026/#app", "dateModified": "2026-10-28T21:17:53+03:30"}, {"entity": "https://a-samadi.com/studies/rent-own-2026/#scenarios", "dateModified": "2026-10-20T13:06:48+03:30"}, {"entity": "SoftwareSourceCode", "datePublished": "2026-10-15"}]
---

2026 metro edition

# Rent vs owning: what do the cash-budget scenarios show?

This study asks whether hypothetical rental receipts cover a landlord’s chosen ownership cash budget across 393 metros. It combines HUD FY2027 two-bedroom gross-rent benchmarks with ACS 2024 owner-stock values; it does not compare the personal cost of renting versus buying the same home.

## Key points

- 393 metros, including Puerto Rico; distinct HUD rent areas remain separate.

- Costs and financing are assumptions. Zero is a chosen input, not evidence that a cost is absent.

- Rent benchmarks and owner-stock values describe different housing populations. These are scenarios, not achieved returns or personal buy-versus-rent advice.

These are scenarios, not observed investment returns. Rent and value describe different housing populations. Every rate and operating cost below is a chosen assumption; replace it with property-specific evidence before making a decision.

## What the 2026 edition shows

The 2026 edition combines 393 metro owner-value proxies with 649 retained HUD rent areas across three fixed illustrative scenarios. The published files contain 1,179 metro-scenario rows and 1,947 HUD-area-scenario rows. At the central ACS owner-value estimates, none of the candidate rents covers the chosen cash budget in any metro under the financed or higher-cost case. Under the cash-purchase case, all candidate rents cover the budget in 374 metros, some cover it in 14, and none covers it in five. These counts use HUD FY2027 two-bedroom gross-rent benchmarks and ACS 2024 owner-stock values. The rent and value inputs describe different housing populations, and the same metro value proxy is used for each retained HUD area. Financing, occupancy and operating costs are chosen assumptions. The counts describe the published cash-budget scenarios; they do not measure property investment returns or compare renting and buying the same home.

For a personal rent-or-buy decision, start with [the five-number decision guide](https://a-samadi.com/writing/rent-or-buy-five-numbers.html).

## Which assumptions change the answer?

Starting case

Cash purchase assumes no loan. Zero costs in a case are assumptions, not evidence of absence. Edited inputs remain in this browser; the chart sends no inputs to a server.

## What happens under different rent assumptions?

The chart shows hypothetical annual cash-budget ranges around zero. Select a metro to inspect every retained HUD area.

Find a metro or CBSA code

Order

Source place names and CSV field identifiers retain their original spelling.

Annual surplus across distinct HUD rent areas; select a metro for detail.

Metro

HUD areas

Range around zero

Annual cash surplus (USD)

Scenario link

Current-scenario download includes every filtered metro, all assumption values and unresolved inputs. Print includes every filtered row, beyond the current screen page.

Every candidate HUD area for the selected metro; no geographic average.

HUD area

Source code

Two-bedroom gross rent/month

Scenario surplus/year

## What does this calculation include?

Cash receipts = (HUD gross rent − chosen monthly utilities) × paid months. Management is deducted from those receipts. The annual budget includes chosen property tax, insurance, maintenance reserve, HOA, other costs and mortgage insurance, plus loan principal and interest. Taxes and insurance are counted once; the loan payment excludes escrow.

Break-even gross monthly rent = utilities + (fixed annual budget + annual principal/interest) ÷ [paid months × (1 − management fraction)]. At zero paid months, that threshold is undefined. A negative surplus stays negative; incomplete or invalid inputs are never replaced with zero.

## Why show a range?

A Census metro can contain multiple HUD rent areas. We retain every distinct area, instead of averaging or selecting the central one. The chart's endpoints are their calculated scenarios, not the lowest/highest observed rents. The same metro owner-stock value proxy is used for each area; it is not a matched rental-property price.

The owner-value margin of error is retained. Price-minus-MOE and price-plus-MOE sensitivity endpoints are shown in detail and downloads; they are not a confidence interval for cash surplus. County membership agrees in 392 metros. St. Louis retains HUD's statutory Sullivan City/Crawford County exception. County agreement does not certify town-level equivalence.

## What remains outside the budget?

Acquisition and sale costs, initial repairs, down-payment opportunity cost, appreciation, income tax, depreciation benefits, refinancing, rent growth and future capital surprises. Maintenance is an earmarked reserve, not a realized annual expense. Principal repayment affects cash and equity; surplus is not accounting profit or total return.

## Sources and downloads

New to cash-budget scenarios? [Read a fictional cash-budget worked example](https://github.com/ahmadreza-smdi/rent-own-metro-study/blob/a51a1d38b3f209fc37b84f0a87de2a5e8593be49/docs/reading-a-budget.md) before interpreting the table.

Primary-source documentation checked on 20 October 2026. Access dates describe this review; the source periods below are unchanged. No source values were refreshed.

- [HUD Fair Market Rents — FY2027](https://www.huduser.gov/portal/datasets/fmr.html)

- [HUD methodology — June 2026, geography pages 1–4](https://www.huduser.gov/portal/datasets/fmr/fmr2027/FY27-Public-FMR-Methodology.pdf)

- [ACS 2024 table formats and geography labels](https://www.census.gov/programs-surveys/acs/data/summary-file.html)

- [July 2023 county delineation](https://www.census.gov/geographies/reference-files/time-series/demo/metro-micro/delineation-files.html)

- [CFPB payment components — reviewed 28 August 2023](https://www.consumerfinance.gov/ask-cfpb/on-a-mortgage-whats-the-difference-between-my-principal-and-interest-payment-and-my-total-monthly-payment-en-1941/)

- [All three fixed scenarios CSV](https://a-samadi.com/studies/rent-own-2026/metro-scenarios.csv) · [All HUD-area details CSV](https://a-samadi.com/studies/rent-own-2026/hud-area-scenarios.csv)

Federal output reuse follows the agencies' published policies, with third-party exceptions retained. Original code is MIT; input data is not relicensed MIT. Agency names indicate sources, not endorsement. [Download reproducible code, inputs and citation metadata](https://a-samadi.com/studies/rent-own-2026/rent-own-study-source.zip). [Read the code and citation file on GitHub](https://github.com/ahmadreza-smdi/rent-own-metro-study).

[HUD reuse policy, section 1D](https://www.hud.gov/sites/documents/webpubstandards.pdf) · [Census public-access policy](https://www2.census.gov/foia/ds_policies/ds027.pdf).

## Use the next decision check

[Why rent divided by home value is not property yield](https://a-samadi.com/writing/why-rent-to-value-is-not-property-yield.html) · [Dubai purchase-cost calculator](https://a-samadi.com/tools/dubai-purchase-cost.html)

[Rental yield versus cash flow](https://a-samadi.com/writing/ai-rental-yield-cash-flow.html) · [The rental-yield film](https://a-samadi.com/watch/rental-yield.html) · [Property-specific cash-flow calculator](https://a-samadi.com/tools/rental-cash-flow.html)

## Embed with attribution

The embed preserves the source years, assumptions and Ahmadreza Samadi attribution. Keep the attribution and source years when embedding this chart.

Embed HTML

## About the author

Ahmadreza Samadi builds AI products at Appraiva and runs Royal Abraj Group in Dubai. He writes about how businesses decide what to build, check and measure.

[About Ahmadreza Samadi](https://a-samadi.com/about.html)

AI-assisted explanation and translation; data, calculations and limitations are documented above.

## Dates, columns and reuse

ACS describes calendar year 2024. HUD inputs are FY2027 two-bedroom FMR benchmarks for the fiscal period 1 October 2026–30 September 2027; area-specific effective rates and reevaluation exceptions can differ. This mixed-vintage scenario is not an observed 2024–2027 time series. July 2023 geography defines boundaries, not a housing observation date.

CSV column dictionary (43 distinct fields)

scenario

Named set of fixed illustrative assumptions, repeated across metros/areas. Unit: identifier.

cbsa

Five-character metropolitan-area identifier; preserve as text. Unit: identifier.

metro

Published whole metropolitan-area name; not a property identifier. Unit: label.

hud_fiscal_year

Fiscal-year label of the FMR benchmark; not a calendar-year observation date. Unit: fiscal year.

acs_year

Calendar year of the ACS one-year owner-stock source. Unit: year.

hud_area_count

Number of distinct candidate HUD rent areas retained for this metropolitan area. Unit: areas.

owner_value_proxy_usd

ACS2024 B25077 all-owner-occupied-unit median value; not a price quote for a matching two-bedroom rental. Unit: USD.

owner_value_moe_usd

Source B25077 margin of error for the all-owner-stock median value; retained separately from derived scenario sensitivity. Unit: USD.

hud_2br_gross_min_usd

Minimum FY2027 two-bedroom FMR across candidate HUD areas in the metro. Unit: USD per month.

hud_2br_gross_max_usd

Maximum FY2027 two-bedroom FMR across candidate HUD areas in the metro. Unit: USD per month.

cash_surplus_min_usd

Minimum across retained HUD areas at the central ACS owner-value estimate and fixed scenario assumptions. Unit: USD per year.

cash_surplus_max_usd

Maximum across retained HUD areas at the central ACS owner-value estimate and fixed scenario assumptions. Unit: USD per year.

price_endpoint_surplus_min_usd

Minimum annual cash surplus across retained HUD areas and owner-value estimate ± published MOE; not a joint confidence interval. Unit: USD per year.

price_endpoint_surplus_max_usd

Maximum annual cash surplus across retained HUD areas and owner-value estimate ± published MOE; not a joint confidence interval. Unit: USD per year.

break_even_gross_monthly_usd

Same threshold as the area-level output; threshold depends on the owner proxy and assumptions, not a selected HUD area rent. Unit: USD per month.

scenario_coverage

Whether all, some or no retained HUD rents cover the modeled cash budget; not a property or investment rank. Unit: label.

geography_note

County-match/retained-exception note; distinct HUD subareas are not averaged. Unit: label.

interpretation

Explicit reminder that results are hypothetical budgets, not matched-property or observed returns. Unit: label.

down_payment_fraction

Scenario input expressed as a 0–1 fraction of the owner-value proxy. Unit: fraction.

annual_interest_rate

Scenario input expressed as a 0–1 fraction, not a percentage number. Unit: fraction.

loan_years

Loan term used by the fixed-payment model. Unit: years.

occupied_months

Assumed paid months in the modeled year, between zero and twelve. Unit: months per year.

management_fraction

Management expense as a 0–1 fraction of adjusted receipts. Unit: fraction.

property_tax_fraction

Annual property-tax cost as a 0–1 fraction of the owner-value proxy. Unit: fraction.

insurance_fraction

Annual property insurance as a 0–1 fraction of the owner-value proxy. Unit: fraction.

maintenance_reserve_fraction

Annual maintenance reserve as a 0–1 fraction of the owner-value proxy. Unit: fraction.

monthly_utilities

Deduction from HUD gross rent before multiplying by paid months; not a measured utility bill. Unit: USD per month.

monthly_hoa

Monthly scenario cost included twelve times in the annual fixed budget. Unit: USD per month.

annual_other_costs

Explicit additional annual scenario cost. Unit: USD per year.

annual_mortgage_insurance

Explicit annual scenario cost; not an observed quote. Unit: USD per year.

hud_area_code

Retained source HUD area identifier, distinct from a CBSA code. Unit: identifier.

hud_area_name

Published name of the retained HUD rent area. Unit: label.

hud_2br_gross_monthly_usd

FY2027 two-bedroom FMR for this retained HUD area, including utility treatment; not landlord cash receipts. Unit: USD per month.

annual_receipts

HUD monthly gross rent minus the assumed monthly utility deduction, multiplied by assumed paid months. Unit: USD per year.

annual_management

Adjusted annual receipts multiplied by the assumed management fraction. Unit: USD per year.

annual_property_tax

Owner-stock value proxy multiplied by the assumed annual property-tax fraction. Unit: USD per year.

annual_insurance

Owner-stock value proxy multiplied by the assumed insurance fraction. Unit: USD per year.

annual_maintenance_reserve

Owner-stock value proxy multiplied by the assumed reserve fraction. Unit: USD per year.

annual_fixed_budget

Property tax, insurance, maintenance reserve, 12 monthly HOA payments, other annual costs and mortgage insurance; excludes management and principal/interest. Unit: USD per year.

annual_principal_interest

Twelve fixed loan payments; insurance, taxes and other costs are separate. Unit: USD per year.

annual_cash_surplus

Receipts minus management, fixed budget and principal/interest; not an investment return. Unit: USD per year.

break_even_gross_monthly_rent

Utility deduction plus (fixed budget + principal/interest) / (paid months * (1 - management fraction)); unavailable when paid months are zero. Unit: USD per month.

input_status

Illustrative status label; not evidence of a performed investment or company test. Unit: label.

### Reuse and citation

Original study explanations and analytical selection/arrangement are shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), to the extent Ahmadreza Samadi holds copyright or similar rights. Credit the author, link the licence and indicate changes. Underlying government data and documents retain their source status and exceptions; this does not relicense them or restrict public-domain facts. Existing code/dictionary licences, font notices, portraits and marks retain their own terms. Earlier grants are not withdrawn.

Source notices: [Census DS027, page 9](https://www2.census.gov/foia/ds_policies/ds027.pdf) and [HUD web publication policy, section 1D](https://www.hud.gov/sites/documents/webpubstandards.pdf). These sources do not endorse this analysis.

Suggested citation: Ahmadreza Samadi (2026-10-15). Where does rent cover the cost of owning? 2026 metro edition. Software/method version 1.0.0. https://a-samadi.com/studies/rent-own-2026/

Study and original code by [Ahmadreza Samadi](https://a-samadi.com/about.html) · [Full method and study](https://a-samadi.com/studies/rent-own-2026/). Sources: HUD FY2027 / ACS 2024. Illustrative cash budgets, not investment returns.

Next practical question: [Rent or buy: the five numbers that decide it](https://a-samadi.com/writing/rent-or-buy-five-numbers.html). Use the [matching tool](https://a-samadi.com/tools/rental-cash-flow.html) to inspect the inputs.

[Explore this study by metro in the property studies explorer (English)](https://a-samadi.com/studies/explorer.html).
