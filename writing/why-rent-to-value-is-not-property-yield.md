---
canonical: "https://a-samadi.com/writing/why-rent-to-value-is-not-property-yield.html"
language: "en"
title: "Why rent divided by home value is not property yield"
person: {"@id": "https://a-samadi.com/#person", "name": "Ahmadreza Samadi", "alternateName": ["Ahmad Samadi"], "jobTitle": ["Co-Founder & Technical Lead, Appraiva", "Co-Founder & CEO, Royal Abraj Group"]}
dates: [{"entity": "https://a-samadi.com/writing/why-rent-to-value-is-not-property-yield.html#article", "datePublished": "2026-10-15T12:40:34+03:30", "dateModified": "2026-12-15T11:42:09+03:30"}, {"entity": "https://a-samadi.com/writing/why-rent-to-value-is-not-property-yield.html", "dateModified": "2026-12-15T11:42:09+03:30"}]
---

Methodology · AI and property decisions

# Why dividing metro rent by home value does not give property yield

[Ahmadreza Samadi](https://a-samadi.com/about.html) · 2026-10-15 · Updated 15 December 2026

The rent and home value in this metro comparison describe different homes. The rent figure covers two-bedroom rentals, while the median value comes from owner-occupied housing. Their ratio cannot tell you what an investor earned on a particular purchase. [[Source 1]](https://www.huduser.gov/portal/datasets/fmr.html) [[Source 2]](https://data.census.gov/table/ACSDT1Y2024.B25077) [[Source 3]](https://github.com/ahmadreza-smdi/rent-own-metro-study/releases/tag/v1.0.0)

Take a monthly rent estimate, multiply it by twelve, and divide it by a median home value. The result looks like a useful annual percentage. But before naming it “yield,” check whether the rent and value describe comparable properties, places and periods.

The [2026 metro study](https://a-samadi.com/studies/rent-own-2026/) keeps that limitation visible. It combines HUD FY2027 two-bedroom gross rents with ACS2024 owner-stock values to explore hypothetical cash budgets. It does not observe the rent and purchase price of the same investment property.

## Start with the data contract

For each input, write down its population, geography, unit and vintage before joining rows.

[HUD describes FMRs](https://www.huduser.gov/portal/datasets/fmr.html) as estimates of gross rents at the 40th percentile for standard-quality units. HUD also explains that some rent areas are subdivisions of OMB metropolitan areas. A metro identifier is therefore a starting point for a geography check, not proof that every input has identical boundaries.

The study's [ACS B25077 value](https://data.census.gov/table/ACSDT1Y2024.B25077) describes owner-occupied housing stock, not the acquisition price of a matching two-bedroom rental. Its original source files and notes are retained in the [versioned repository](https://github.com/ahmadreza-smdi/rent-own-metro-study/releases/tag/v1.0.0).

Even a perfect identifier join cannot turn those two housing populations into one matched property sample. Calling the resulting ratio an observed investment yield would give the output more meaning than the inputs support.

## A fictional example makes the problem visible

Assume a gross monthly rent input of $2,000 and a value proxy of $300,000. These numbers are invented for teaching; they are not a city result or a property offer.

The simple ratio is:

2,000 × 12 / 300,000 = 8%

Now choose a $200 monthly utility deduction and eleven occupied months. Assume management takes 8% of receipts, an annual fixed cash budget is $7,000, and annual principal-and-interest payments are $12,000.

Receipts = (2,000 − 200) × 11 = 19,800 Management = 19,800 × 0.08 = 1,584 Annual cash surplus = 19,800 − 1,584 − 7,000 − 12,000 = −784

The 8% ratio and the $784 shortfall are not contradictory. They describe different calculations. Neither establishes this property's actual return, because this example has no actual property and the assumptions are hypothetical.

## Keep cash and profit separate in the code

The cash calculation includes the whole principal-and-interest payment. Principal repayment reduces debt; it is not interchangeable with interest expense. The [CFPB explains that distinction](https://www.consumerfinance.gov/ask-cfpb/how-does-paying-down-a-mortgage-work-en-1943/).

Tax, insurance and other budget items must also have explicit owners in the calculation. If the fixed budget already includes taxes and insurance, adding an escrow-inclusive payment can count those amounts twice. The [CFPB's payment-component explanation](https://www.consumerfinance.gov/ask-cfpb/on-a-mortgage-whats-the-difference-between-my-principal-and-interest-payment-and-my-total-monthly-payment-en-1941/) helps distinguish principal and interest from the total monthly payment.

This study therefore labels its result cash surplus. It does not rename it accounting profit, net operating income or total return. Its maintenance reserve is a chosen cash allocation, not a claim about realized repairs.

## Missing inputs should remain missing

A zero cost means the scenario explicitly assumes no cost in that field. An unavailable cost means the scenario is incomplete. Converting both to zero makes an incomplete budget look reassuringly precise.

The same distinction matters at the boundary. With zero occupied months, there is no finite break-even rent under this model. Returning zero would suggest an answer that the equation does not support. The model returns an undefined threshold while preserving the cash-budget result.

For the fictional example, the break-even gross monthly rent is:

200 + (7,000 + 12,000) / (11 × (1 − 0.08)) ≈ 2,077.47

That is a scenario threshold, not a forecast that a tenant will pay it.

## Make the next decision smaller

The useful next step is to replace a proxy with a property-specific observation: a verified price, a comparable rent, an actual cost or a financing quote. Then rerun the cash budget and inspect which assumption changes the answer.

You can [change the study's assumptions](https://a-samadi.com/studies/rent-own-2026/), inspect its methodology and reproduce the source version. The point is to make uncertainty inspectable before a percentage becomes a recommendation.

AI generated this methodology adaptation from the published study and checked the fictional arithmetic. No customer outcome, firsthand investment result or independent review is claimed.

[Calculate rental cash flow after debt payments](https://a-samadi.com/tools/rental-cash-flow.html)
