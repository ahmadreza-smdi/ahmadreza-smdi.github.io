"""Build a curated /llms.txt and a complete /llms-full.txt from the public site.

English entries carry the page descriptions. Both catalogues retain the full multilingual
directory. Selected study notes and file links come from the public source pages.
Run with --check to validate the destinations, notes, pairings and both outputs.
"""
from pathlib import Path
from answer_resources import HEAD_LINKS, PAGES, markdown, mirror_path
from seo_document import Document, public_url
from html.parser import HTMLParser
import html
import json
import re
import sys
from urllib.parse import urljoin
from xml.etree import ElementTree
from build_feed import PageMetadata, publication_time

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://a-samadi.com/'
NS = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
SUMMARY = json.loads((ROOT / 'locales/brand-layer.json').read_text())['identity']['brand_line']['en']
NOTES = ''
PROFILES = [
    ('GitHub', 'https://github.com/ahmadreza-smdi', 'Ahmadreza Samadi’s public GitHub profile, connecting his repositories with the personal website.'),
    ('YouTube', 'https://www.youtube.com/@ahmadreza-samadi', 'Ahmadreza Samadi’s YouTube channel, connecting published explainer films with his personal website.'),
    ('DEV', 'https://dev.to/ahmadreza_smdi', 'Ahmadreza Samadi’s DEV profile, connecting published technical writing with his personal website.'),
    ('LinkedIn', 'https://www.linkedin.com/in/ahmadreza-samadi', 'Professional profile listed by Ahmadreza Samadi as an official account on his biography page.'),
    ('Instagram', 'https://www.instagram.com/ahmadreza.samadi/', 'Instagram profile listed by Ahmadreza Samadi as an official account on his biography page.'),
    ('Crunchbase', 'https://www.crunchbase.com/person/ahmadreza-samadi', 'Crunchbase profile listed in the biography; public access and its website backlink remain unverified.'),
    ('Peerlist', 'https://peerlist.io/ahmadrezasmdi', 'Peerlist profile listed by Ahmadreza Samadi as an official account on his biography page.'),
    ('Product Hunt', 'https://www.producthunt.com/@ahmadreza_samadi', 'Product Hunt profile listed by Ahmadreza Samadi as an official account on his biography page.'),
    ('Wellfound', 'https://wellfound.com/u/ahmadreza-samadi', 'Wellfound profile listed by Ahmadreza Samadi as an official account on his biography page.'),
]
# Primary destinations are intentionally stable as the complete catalogue grows.
CORE_PATHS = (
    '', 'about.html', 'press.html', 'ideas.html', 'work/', 'writing/',
    'work/appraiva.html', 'work/royal-abraj.html', 'work/oxfam-novib.html', 'work/mci.html',
    'topics/business-systems-dubai.html', 'topics/ai-real-estate.html', 'topics/tech-explained.html',
    'tools/before-you-build-ai.html', 'writing/start-with-the-decision.html',
    'writing/business-ai-evaluation-cases.html', 'writing/ai-cost-per-verified-result.html',
    'writing/ai-human-review-real-estate.html', 'writing/ai-agent-safety-boundaries.html',
    'studies/', 'studies/rent-own-2026/', 'studies/rent-burden/',
    'tools/rental-cash-flow.html', 'tools/dubai-purchase-cost.html', 'tools/valuation-range.html',
    'tools/dubai-rental-yield.html', 'writing/ai-home-value-estimates.html',
    'writing/which-dubai-property-source.html', 'writing/avm-vs-appraisal.html',
    'writing/property-data-enrichment.html',
)
# An ordered reading path through the work, with one primary entry per page.
BUSINESS_PATHS = (
    'studies/business-ai/',
    'studies/ai-cost-per-resolution/',
    'studies/ai-document-accuracy/',
    'studies/ai-retry-cost/',
    'studies/ai-time-savings/',
    'studies/ai-repeat-purchase/',
    'studies/ai-multilingual-search-evaluation/',
    'studies/ai-vendor-scorecard/',
    'studies/ai-citation-stability/',
    'studies/ai-real-estate-eu/',
    'studies/ai-construction-eu/',
    'studies/ai-transport-storage-eu/',
    'studies/ai-property-id-search/',
    'studies/ai-booking-confirmations/',
    'studies/ai-instruction-test/',
    'writing/build-ai-run-a-business.html',
    'studies/ai-document-conflicts/',
    'tools/ai-document-test/',
    'tools/ai-support-retest/',
    'tools/ai-chat-handoff/',
    'tools/ai-sql-join-check/',
    'tools/ai-pilot-checklist/',
    'tools/business-ai-data/',
    'tools/ai-agent-review-budget/',
    'tools/mrr-calculator/',
    'tools/compare-review-queues/',
    'tools/compare-ai-models/',
    'tools/ai-use-by-technology/',
    'tools/ai-use-by-firm-size/',
    'tools/ai-inventory-check/',
    'tools/ai-document-sample/',
    'tools/ai-review-capacity/',
    'tools/',
    'tools/ai-tool-error-rate/',
    'tools/ai-api-cost-calculator/',
    'tools/ai-duplicate-charges/',
    'tools/rag-hit-rate/',
    'tools/review-ai-answers/',
    'writing/compare-two-documents/',
    'writing/connected-ai-apps.html',
    'writing/ai-agent-safety-boundaries.html',
    'tools/ai-agent-cost-calculator/',
    'studies/business-ai-adoption/',
    'studies/ai-summary-missing-clauses/',
    'studies/ai-adoption-gap/',
)
# Keep findings, scope and caveats together. Check every sentence against visible
# source copy. A missing qualification needs review, never silent removal.
SOURCE_NOTES = {
    'tools/ai-chat-handoff/': (
        'Before starting a new AI chat, write down the task ID, the latest decision for that task and the message that supports it. Check for a later change or stop. Ask the new assistant to repeat the decision before it drafts anything.',
        'P14 · Red for the proof. The coordinator’s message 4 replaces blue in message 2. Message 7 gives the same color for a different job. Citing it would give the right answer for the wrong reason.',
        'In Ahmadreza Samadi’s eight fictional chats, the last three messages included the deciding instruction in two cases. The last five included it in five. Seven messages covered all seven cases with a decision. One chat never had one.',
        'This counts visible instructions. It does not measure AI memory or the accuracy of these prompts. The three languages use the same eight cases. A different conversation may need more history.',
    ),
    'tools/ai-sql-join-check/': (
        'Ask for one row per eligible ID. Compare the IDs with the source, then check the amount beside each one. Even a correct total and a correct row count can hide two errors.',
        'Ahmadreza Samadi tested all 74,305 possible pairs of 386 metro codes. Swapping the two amounts gave two wrong rows in 74,304 pairs. Every swap preserved the total of 38,677,565 and all 386 IDs.',
        'The swaps were deliberate. This exercise measures what a check can catch. It gives no estimate of how often an AI system makes mistakes.',
        'If the second table only determines eligibility, use EXISTS to test for a match. First confirm that the source has one row per metro. Check for missing and extra IDs before comparing amounts.',
    ),
    'tools/valuation-range.html': (
        'Yes. In Ahmadreza Samadi’s fictional example, three estimates of the same home are AED 950,000, AED 1,000,000 and AED 1,050,000. The median is AED 1,000,000. Both outer estimates are 5% from it. Neither triggers the checker’s review flag.',
        'Now two sites republish the low estimate. With five entries the median falls to AED 950,000. The high estimate is now 10.53% above it and gets flagged. No new valuation was made.',
        'Try repeating the high estimate twice instead. The low estimate is then 9.52% below the median. The gap stays AED 100,000, but the denominator changes. The flag means more than 10% from the median. It says nothing about which estimate is accurate.',
        'Check the original report, property ID and valuation date before treating two listings as separate evidence. Two sources can reach the same number independently. Keep both when the evidence supports it.',
    ),
    'tools/mrr-calculator/': (
        'Did a search update bury an answer? Compare the rank of one correct article per question. Find out which queries lost that article from the first k results.',
        'Ahmadreza Samadi compared two search edits using the same 144 fictional questions. When the screen shows one result, only edit 65 keeps every earlier hit. When it shows three, only edit 71 does. Both edits score the same on MRR and Recall at each of those limits. Check the question IDs and article titles',
        'In Ahmadreza Samadi’s fictional help centre test, edit 2442 raised Recall@3 from 126/144 to 129/144. Mean reciprocal rank at three rose from 0.7060 to 0.7269. Five questions gained an answer and two lost it. The Persian card request q108 and the Arabic broken plate request q043 both went from third to fourth. Switch the display limit to four to see them again. At four, both are visible but a new question loses its answer. The Arabic request about a cracked cup, q106, drops from fourth to fifth. Download the 144 input rows for edit 2442 (CSV)',
        'MRR is mean reciprocal rank. At three, award 1 for first place, ½ for second, ⅓ for third and 0 for anything lower. Divide the sum by the number of questions, including misses.',
        'With one correct article per question, Recall@k is the share that find it in the first k results. For ranks 1, 2 and 4 at k = 3, MRR is 0.5000 and Recall is 0.6667.',
        'Start with the same questions and decide how many results users see. If the first choice is used automatically, check the top result even when a longer list is available. Compare all 48 combinations of edit and display limit (CSV)',
    ),
    'tools/ai-agent-review-budget/': (
        'For 68 simulated retail tasks that passed four times, a shared team needed capacity for 97 checks per trial. With a fixed allowance for each task, the team needed room for 101. Both plans cover exactly the same order change requests.',
        'In the Claude 3.7 Sonnet retail simulation, 68 tasks passed all four times. Each trial had 97 requests to change orders across those tasks. Allow one check per request, including retries. Choose the rule that fits your team.',
        'Keep the same model and include all 114 tasks. The busiest trial had 185 requests. Reserving each task’s own peak required 201 slots per trial. Use the complete workload when you plan a pilot.',
        'I compared 1,824 simulated retail runs from the June 2025 τ²-bench archive. Each of four configurations faced the same 114 tasks four times. The data files show all tasks and the subset that passed every time for each configuration.',
        'These are hypothetical checks on attempted changes. No reviewer was timed. The comparison assumes equal effort per check and cannot predict staffing needs, future peaks or required approvals.',
    ),
    'tools/compare-review-queues/': (
        'With 29 places, the distance rule selected 13 large errors and the price range rule selected 9. Expanding both lists by 16 places brought in 2 more large errors by distance and 6 by price range. Only one sale appeared in both groups of additional files. Which files entered each list?',
        'In Ahmadreza Samadi’s test on 157 historical sales in Taiwan, 29 files were already chosen by distance. For the next 16 places, continuing by distance selected 2 more large errors. Switching to price range selected 5.',
        'The earlier result of 6 starts with a different list. Keeping the same 29 files gives both options the same 13 initial errors. With 45 places, the totals are 15 and 18. A large error here means a gap of at least 20% of the recorded unit price. The test counts selections. It cannot tell us what a reviewer would correct.',
        'To find which rule sends more errors to a person, check the cases that change lists. In my property test, I knew the outcomes on the current list. It took 25 more checks to establish a tie. The 87 files outside both lists could not change it.',
        'I used 157 historical sales in Taiwan. Each unit price estimate was the median of the five nearest earlier sales. A large error was a gap of at least 20% of the recorded unit price. Both rules selected 45 estimates across four periods.',
        'A ranked files by distance to the fifth nearest sale, farthest first. B ranked them by price range, widest first. The lists shared 20 files with 7 large errors. The files unique to A contained 8 large errors. For B to win, its 25 new files must contain at least 9 errors. A wins as soon as 18 of those files are confirmed free of large errors.',
        'The new files actually had 8 large errors and 17 other estimates. Each list selected 15 large errors. With even one new label missing, the tie was still uncertain. Checking outside both lists revealed 14 more large errors that neither rule selected.',
    ),
    'tools/compare-ai-models/': (
        'Ask for the old and new predictions on the same case IDs. Choose a case that must pass before you see the scores. If its result is missing, leave the decision open.',
        'Please return one row per case with its ID, expected team, current team and proposed team. Include failed and unanswered cases. Flag any previously correct case that now goes to the wrong team. Show the result for the stop-shipment request separately.',
        'In Ahmadreza Samadi’s fictional shop test, 12 of 243 possible routing lists matched the same report. Only 6 sent X1 to the order desk.',
        'The report says three correct, four changes and one change between two wrong teams. The original model got two right. Each ticket has one correct team and three possible destinations. These counts describe possible lists, not the odds of a failure.',
        'I checked the same question on two simple classifiers using 3080 English BANKING77 requests. Switching from B to A added 15 correct routes overall, with 125 fixes and 110 previously correct routes lost. The counts cannot tell you how serious each mistake was.',
        'Test both models on the same requests. For each type, multiply the share each model gets right by the number of requests you expect. Add the two results for each model.',
        'The shop tests each model on 100 delivery questions and 100 returns. Model A gets 95 deliveries and 70 returns right. Model B gets 85 deliveries and 90 returns right. B leads by 10 correct answers on the test.',
        'The shop expects 800 delivery questions and 200 returns. Model A would get about 900 right and B about 860. The advantage on deliveries now matters more.',
        'At 400 deliveries and 200 returns, each model scores 520 out of 600. Two delivery questions offset one return. Above that ratio, A leads. Below it, B leads.',
    ),
    'tools/ai-api-cost-calculator/': (
        'What monthly fee would you accept for 12,000 AI requests a year? Without rollover, this fictional quote has a limit of $200 with steady demand and $125 with six busy months. The annual volume is the same.',
        'This fictional subscription costs $150 a month. It includes 1,000 requests each month. Each extra request costs $0.30. Unused units expire. Paying $0.20 per request without a subscription costs $2,400 for 12,000 requests.',
        'With six months at 500 requests and six at 1,500, the 3,000 excess requests cost $900. Subtract $900 from $2,400 and divide the remaining $1,500 by 12. At $125 a month the bills tie. At $150 the subscription costs $300 more over the year.',
        'For each month, count only the requests above its allowance. Multiply their annual sum by the overage rate. Subtract that charge from the annual pay-as-you-go bill and divide by twelve. A negative result means no nonnegative fee works.',
        'In this fictional AI API plan, one month of credit rollover is worth at most $50 extra per month when 500 and 1,500 requests alternate, starting at 500. Why only $50 when the plan saves $900 a year?',
        'At $150 a month for 1,000 calls plus $0.30 per extra call, the annual bill drops from $2,700 to $1,800. Paying $0.20 per call would cost $2,400. Use that cheaper alternative. Only $600 remains for rollover, or $50 per month.',
        'Ask which credits the supplier spends first. Each grant lasts through the following month. With two quiet months then two busy months, repeated three times, the fee limit is $50 if expiring units go first and $12.50 if fresh units go first.',
        'Subtract the annual rollover bill before any add-on from the lower annual cost without rollover. Divide by 12. A dash means even free rollover loses. Zero means free rollover ties.',
        'Ahmadreza Samadi compared all 924 orders of six quiet and six busy months. These are possible arrangements. They do not predict how often a business will follow any of them.',
    ),
    'tools/ai-use-by-technology/': (
        'In 2026, 15.2% of EU firms in the Eurostat survey reported using at least three AI technologies. Among firms that used any AI, the share was 46.8%. The same activity appears in both figures. The group being counted changes.',
        'In Ahmadreza Samadi’s comparison of 27 EU countries, the order reversed in 134 of 351 country pairs when the base changed. It stayed the same in 213 pairs. There was a tie on at least one measure in 4 pairs.',
        'Of those reversals, 109 had gaps larger than one percentage point on both measures. This cutoff is illustrative. The comparisons share countries and do not test statistical significance.',
        'The survey covers selected industries and firms with at least 10 employees or self-employed people. These percentages measure reported use. They say nothing about how many products a company bought, the quality of its work or the return on its spending.',
    ),
    'tools/': (
        'Which AI agent costs less per completed task? Start with the bill, the minutes spent checking answers and the count of distinct results you accepted.',
        'Add the cost of all attempts and human review. Divide by the number of distinct accepted results. Use the same task and acceptance rule for both offers. If none pass, the unit cost is undefined.',
        'In this fictional pilot, A costs $22.80 for 76 accepted requests. B costs $18 for 75. If every unfinished job costs the same to complete, A needs to save more than $4.80 on that extra job to win.',
        'Suppose each remaining job costs $5 to $6. If both agents passed the same 75 requests and A passed one more, A saves $0.20 to $1.20 across the batch.',
        'With only 74 shared successes, A alone passed two jobs and B alone passed one. Set aside the 23 jobs both missed. If the two remaining jobs for B cost $5 each and the one A must finish costs $6, B saves $0.80. Reverse the prices and A saves $2.20.',
        'Without matched IDs, the same totals allow anything from a $25.20 saving with A to a $23.80 saving with B. These are limits for the whole batch. They assume the same job has the same completion cost for both teams and no fixed fees.',
        'Ask for the IDs accepted by just one agent. Price those jobs first. The cost of the jobs both agents missed cancels out.',
    ),
    'tools/ai-tool-error-rate/': (
        'In 1,824 simulated retail runs, 280 of 2,757 order change calls returned an error (10.2%). Of the 1,607 runs that requested a change, 236 had at least one such reply (14.7%).',
        'Seven runs had errors on two different kinds of change. Count each of those runs once across all six kinds and the total falls from 243 to 236.',
        'The June 2025 τ²-bench retail archive repeats 114 simulated tasks four times for each of four configurations. The calculation covers six order changes. Of the 236 flagged runs, 131 passed the task. This test does not measure customer harm or production reliability.',
    ),
    'tools/ai-review-capacity/': (
        'At one minute per check, 720 minutes cover 717 requests to change an order. But if each batch has its own deadline, 2 of the four simulated batches need a combined 6 extra minutes.',
        'The first and fourth periods leave 9 minutes unused. The second needs 5 extra minutes and the third needs 1. Pooling all four periods would show 3 minutes left.',
        'The counts come from 1824 simulated τ²-bench retail runs across four model configurations. Each batch covers 114 runs, including unsuccessful ones. Timing, prices and deadlines are assumptions chosen after inspecting the data.',
    ),
    'tools/ai-duplicate-charges/': (
        'In this fictional example, 6 of 10 pairs of confirmed duplicates prove A costs less. Any three confirmed duplicates settle the choice.',
        'A starts at 204 cents and B at 186. Because both have three accepted quotes, confirmed duplicates in A must exceed 18 cents to prove A is cheaper.',
        'Only A includes summary costs in this report. These are invented prices and traces. The mistake is in our report. We have no evidence of a provider billing twice.',
    ),
    'tools/rag-hit-rate/': (
        'In Ahmadreza Samadi’s test of 60 fictional English questions, search found at least one source for the same 58 questions at both cutoffs. Showing five results instead of three raised the number of complete files from 35 to 44.',
        'The two extra slots per question showed 120 more records. Only 11 belonged to the requested files. The other 109 came from different cases. For 51 questions, neither extra result supplied a missing source.',
        'We chose these cutoffs after inspecting one SQLite BM25 ranking of 144 fictional business records. The test covers retrieval only. It cannot tell us whether an answer was accurate, whether each record was necessary or how often a supplier would make a mistake.',
    ),
    'tools/ai-inventory-check/': (
        'Two customers ask for 10 and 5 units. There are 18 on hand and 6 already reserved. Either order fits the 12 free units. Accepting both leaves the seller 3 units short.',
        'In Ahmadreza Samadi’s fictional inventory test, two rules each matched 209 of 279 order pairs. One promised too much stock in 70 pairs. The other gave the second order priority in those same 70.',
        'These are deliberately chosen cases. The counts measure decision rules on a test grid. They cannot estimate how often a real shop oversells or how an AI product performs.',
    ),
    'tools/ai-use-by-firm-size/': (
        'In Ahmadreza Samadi’s comparison of Eurostat data, large firms reported the highest AI use in all 25 EU countries with comparable figures in 2026. Medium-sized firms recorded the largest increase in percentage points in 13 of those countries in 2025–26, up from four in 2024–25.',
        'In 11 of 25 comparable EU countries, three different firm sizes led on these measures in 2026. Switching from percentage points to relative growth changed the leader in 21 countries.',
        'Eurostat counts firms in selected industries that report using at least one listed AI technology. Size includes employees and self-employed people. These surveys measure use. They cannot establish productivity gains or profit.',
        'The Netherlands has a series break for small firms in 2025. Portugal has no published 2026 rate for medium firms. Both countries are outside both counts so the same 25 countries enter each comparison.',
    ),
    'tools/ai-document-sample/': (
        'In Ahmadreza Samadi’s analysis of fictional English records, testing only two-document cases would miss 9 of the 13 replies that silently picked one side of a conflict. The original question went to three models with every record present.',
        'All 13 silent choices came from GPT-6-Luna. The other models were GPT-6.2-Sol and GPT-6.3-Astra. The published key marks 11 cases in the second group as hard and just one in the first. The comparison cannot isolate an effect of document count.',
        'In Ahmadreza Samadi’s comparison of 171 saved AI replies to 19 fictional English cases, 15 replies quoted both amounts without a clear warning. Another 19 warned the buyer without quoting both amounts exactly.',
        'Three models from one provider answered short English questions. AI systems graded the replies. This is a later analysis of existing results with no new model run or independent human review. The counts cannot estimate a supplier’s error rate.',
    ),
    'tools/business-ai-data/': (
        'Ahmadreza Samadi’s data finder covers 43 CSV files from 18 business AI studies. Pick a question below or search all 474 column entries in the offline edition.',
        'In Ahmadreza Samadi’s fictional test of the one-slot rule, 36 of 106 positive replies promised a booking the calendar had not saved. That is 34.0% of confirmations. Each of the 70 runs had two visitors.',
        'This is a simulation of four rules. No supplier or model took part. The event orders need not be equally common in practice.',
        'Would both AI answers meet a three-source rule? In Ahmadreza Samadi’s test with one assistant, both replies passed for 18 of 24 questions when repeated citations counted, 10 when each URL counted once and 5 when each host counted once. Different hosts can publish the same report.',
    ),
    'tools/ai-pilot-checklist/': (
        'An AI upgrade fixes two mistakes and introduces one. Which customer loses the right answer? Ask for the case ID before accepting the score.',
        'Review seven claims before buying an AI system. For each one, choose whether you need evidence, have checked it or can leave it out of this pilot.',
        'Examples use fictional scenarios, DocuBench document scores and historical UCI Online Retail records. They come from separate tests.',
        'This checklist organizes questions. It cannot certify a supplier or predict savings.',
        'Which missing grade should you request first? In a fictional bakery trial, two suppliers finish on five passes each. Only one failed the mandatory pickup test.',
        'Ask for the IDs of the cases each system sent to a person. In a simulation with 3080 support requests, A referred 843 and B referred 857. Both referred 626 of the same requests. Suppose one reviewer makes 15 mistakes and gets the rest right. If all the mistakes fall on shared cases, A finishes with 14 more correct answers. Move the mistakes to cases only A referred and B wins by one.',
        'Ask which cases the supplier left out. Three models gave 108 replies about conflicting fictional records in English. One model picked a side without flagging the conflict in 13 replies. Testing only two-document cases would have missed 9 of those replies.',
    ),
    'studies/ai-document-accuracy/': (
        'I counted scores for the same 72 documents under ten configurations in DocuBench v0.2.0. DocuPipe high averaged 97.02%. At a 95% cutoff, 62 of 72 passed. The example requires 69.',
        'Yes. Of 132 outputs that passed JSON Schema validation, 48 scored below 95% against the reference answers. Three AI systems processed the same 72 DocuBench documents.',
        'Yes. All three systems returned the same value for 491 fields. Seven of those values differed from the reference under exact comparison. Six of the seven matched under a looser rule.',
        'Claude Sonnet 5 and GPT-5.5 agreed on 496 fields. Requiring Gemini 3.5 Flash to agree added five reviews. Three of the five concerned a value that differed from the reference. The other two matched it.',
        'I counted 600 nonblank reference fields outside lists. They came from 53 of the 72 DocuBench documents. Each of the seven remaining differences came from a different file. I did not measure review time or check whether anyone corrected them.',
        'I compared values at the same field path. A missing answer went to review. The second rule ignored case, spaces and punctuation and rounded numbers to six decimal places. A difference may be formatting. Check important fields against the original document.',
        'I chose these thresholds after seeing the results. I used published scores and ran no models. DocuPipe publishes the benchmark and is one of the participants.',
        'These 72 deliberately difficult documents cannot predict a production pass rate. A passing score alone cannot justify automatic approval.',
    ),
    'studies/ai-retry-cost/': (
        'Break the $75 retry bill into $60 for model and tool calls and 30 minutes of review at $30 an hour. Review costs $15. The cost per accepted result from these retries is $75 divided by 10, or $7.50. Include the 65 unsuccessful retries in the bill.',
        'Three floor plans and seven photos avoid $76 of manual work. At 30 minutes the team saves $1. At 32 minutes the plans tie. At 33 minutes retrying costs $0.50 extra. The same ten requests passed each time.',
        'In this fictional trial, a second attempt fixes 7 of 50 photos (14%) and 3 of 25 floor plans (12%). A corrected plan saves $16 of manual work. A photo saves $4. The lower success rate can still be the better buy.',
        'Suppose choosing just one group costs $20 per batch. A retry costs $0.80 before review. Staff finish every skipped or unresolved request. Sending all 75 straight to staff costs $600.',
        'Of 30 minutes spent reviewing all retries, suppose 6 went to floor plans. Retrying just the plans costs $595, saving $4 over retrying both groups. At 14 minutes the two options tie at $599. At 24 minutes plans alone cost $604.',
        'Across 44 fictional bills, I tried all 1,089 ways to split review time in whole minutes. For 6 bills, no one option stayed cheapest across every split.',
        'Record review time separately for each group, including failures. This comparison assumes you know the group before a retry and that its results and review time stay the same when tested alone.',
        'This measures the extra cost of recovering a failed request. The first attempt is common to both plans and excluded. Count each recovered request once. If none pass, the total still counts and there is no cost per accepted result to report.',
        'This fictional example holds ten successes constant across 75 retries. Depending on which handoffs they replace, the same ten successes can cost $35 extra or save $85.',
        'Count only work you can safely skip. Include mandatory checks in the retry fee. If staff costs stay fixed, you may free time without reducing the bill.',
        'These amounts are invented. The calculation assumes one safe retry, a reliable acceptance check and unchanged human prices for unresolved tasks.',
    ),
    'studies/ai-cost-per-resolution/': (
        'Ahmadreza Samadi compares two fictional AI support offers on the same 12 issues. Two repeat requests reverse the initial cost advantage.',
        'B costs less per confirmed fix in this fictional trial. To finish all 12 issues, A costs $8 less if T04 needs the $12 fix. Move that price to T07 and B costs $6 less. The other six quotes stay at $5 each.',
        'Add each plan’s remaining work to its trial fee. Assume a separate team starts after the trial, charges the same price per issue under either plan and passes the seven-day check at no further cost.',
        'Use the calculator only when both batch prices are fixed and plan B has no pending checks. With no qualifying fixes the unit cost is undefined.',
        'Seven days is an example rule. These invented cases measure neither customer satisfaction nor actual supplier performance.',
    ),
    'studies/ai-time-savings/': (
        'Yes. In Ahmadreza Samadi’s fictional example, AI cuts work from 18 to 16 hours, yet paid overtime rises from 2 to 3 hours. The team finishes early on the first day and works late on the second. Its deadlines prevent moving work between days.',
        'Suppose the team has 8 hours available each day at the same fixed salary. Each extra hour costs $40. Before AI the team works 9 hours on each day and spends $80 on overtime. The AI fee is $30 for both days together. The work and quality standard stay the same. Hours include checking and correcting the results.',
        'With 5 hours on day one and 11 on day two, overtime costs $120. Including AI, the team spends $150, up $70. Split the same 16 hours evenly and it spends only $30, down $50. Reversing the days gives the same cost in each case.',
        'For a salaried team, first check which paid hours actually disappear. For each day, count only the hours above that day’s capacity. Multiply the reduction in those extra hours by the extra hourly cost and subtract the tool fee. If overtime stays the same, two hours saved still leave the team paying $30 more.',
        'These seven whole-hour splits each total 16 hours, with 5 to 11 hours on either day. They illustrate a cost assumption. Use actual paid hours if pay rules differ.',
        'Ahmadreza Samadi compares 20 fictional schedules that each cut work from 1,720 to 1,200 minutes. Under daily rounding, every reduction from 1 to 20 billed half hours is possible.',
        'A fixed salary can stay the same even if you free up hours. This calculation assumes a single rate with no minimum bill or included hours.',
        'Only the 26-minute figure comes from the experiment. The prices and schedules are fictional. No company savings were measured.',
        'Ahmadreza Samadi found that 131 of 236 simulated retail runs with an error on an order change still passed. Reviewing only failed runs would skip those 131. At one minute per run, checking every failure and every run with a flagged reply would take 631 minutes.',
        'In a separate analysis, Ahmadreza Samadi counted change requests in 16 batches of 114 simulated retail conversations. At one minute per check, every batch fits a two-hour budget if a reviewer checks each conversation with changes once. None fits if the reviewer checks every request.',
    ),
    'studies/ai-repeat-purchase/': (
        'Ahmadreza Samadi compared two ranking rules and two logistic regression models on UCI Online Retail. At 50 places per period the model with spend found 184 hits in 200 places. The model without spend found 185.',
        'This historical test measures who bought again at one UK retailer. It cannot tell you who bought because of a message. Nobody was contacted and no revenue gain was measured.',
        'Ahmadreza Samadi used data from one historical retailer with many wholesale customers. Repeat purchases are observed outcomes. The effect of contacting customers is unknown.',
    ),
    'studies/ai-multilingual-search-evaluation/': (
        'Ahmadreza Samadi compared 144 fictional questions at three results per question. With the answer key and simulated ratings for the old results, 18 pairs still need a label. Only six can affect the count. Trying yes and no for each gives 64 combinations.',
        'For this five-point rule, check the answer you might lose first. In Ahmadreza Samadi’s fictional search test, checking q095 first took 176 checks across 64 possible answer keys. Checking it last took 240. Each new answer earned one point and losing an old one cost five.',
        'The first position took fewer checks in 34 cases, the same in four and more in 26. The five other questions stayed in ID order. Both orders could still take six checks. These are counts of scenarios. No time savings or probabilities were measured.',
        'In Ahmadreza Samadi’s follow-up, 27,219 of 275,040 lists had a tie across the third and fourth results. The intended article was in that tie on 669 lists covering just five questions. A tie alone cannot establish that an answer was lost.',
        'Yes. Compare a proposed fix with both earlier versions. A question the last edit already got wrong can disappear from a test that checks only recent successes.',
        'In Ahmadreza Samadi’s 133 follow-up trials, 44 changes kept every correct answer from the last version. Only four of those 44 kept every answer that had worked in either earlier version.',
        'This separate test checks only the first result. I tried seven additions after each of 19 edits with one model. Just four distinct questions account for all the original losses. The fictional cases cannot predict a supplier’s error rate.',
        'I paired 144 fictional questions with 1,910 distinct versions of the search index from one model. I rounded the scores to two decimal places. Eight rows were enough here. Other lists may need more.',
        'Keep the order people saw. For a screen showing three results, ask for row four. If its score matches row three, keep going until the first lower score or the confirmed end of the list. This works when scores descend and no rows are missing.',
        'All 64 combinations improve the total. In 32, a previous success disappears. Counting possible choices cannot tell us how likely a reviewer is to make them.',
        'This example uses one model and fictional questions. It cannot establish that one language performs better than another.',
    ),
    'studies/ai-vendor-scorecard/': (
        'In Ahmadreza Samadi’s fictional comparison, 7 of the 28 ways to choose two of eight agreements include the one shared mistake. Every file has seven possible partners.',
        'In a separate fictional test, a support assistant tries each of three tasks four times. Nine passes in twelve runs can mean that zero, one or two tasks passed every time.',
        'Yes. In Ahmadreza Samadi’s analysis of a τ²-bench telecom simulation, GPT-4.1 passed the first three tests on 26 of 114 tasks. On the fourth test it failed 4 of those 26.',
        'Start with the 30 tasks that passed twice. The third test caught 4 failures. Stopping there would have left 4 more failures unseen. Reverse the last two tests and 3 of 25 tasks fail only at the end. The same 22 tasks pass all four tests.',
        'Ask for the task IDs and every run. Decide in advance which run to reserve. These results reuse the same simulated tasks and cannot predict how often a customer will receive a wrong answer.',
        'Can two perfect reports cover different cases? In Ahmadreza Samadi’s fictional bakery test, both suppliers passed five out of five. Only four of the six planned orders had a grade in both reports.',
        'There are six choices for the first omission and six for the second. These are counts of possible combinations. No supplier took part.',
        'These are counts of possible pairs. If you draw uniformly within a row, the fraction gives the chance of including the wrong file. A reviewer can still miss the error after opening it.',
        'No supplier took this test. These constructed examples cannot tell you how often two real systems share an error or which one to buy.',
        'Yes. In Ahmadreza Samadi’s fictional bakery trial, both suppliers passed five orders and failed one. The buyer required every supplier to pass the after-hours pickup test. A failed that test. B failed an ordinary gift note request. Only B qualified.',
        'In 16 of the 36 pairs, exactly one missing grade covers a mandatory order. Only a failure on that order settles the comparison by itself. In the other 20 pairs, either first answer leaves more than one possibility. Collect both grades for the final record.',
        'The table counts 36 ordered pairs of omissions. Each supplier could omit any of six orders, including the same one. The 16 ties come from four ordinary choices for A times four for B. These counts do not estimate the chances of any outcome.',
        'Yes. In my separate test on 3080 English BANKING77 support requests, two classifiers disagreed on 351. Both chose the wrong category in 116 of those disagreements. They chose the same wrong category on another 393 requests.',
        'The second rule takes the requests where the first model’s two best scores are closest. The queues shared only 179 requests. Switching to small gaps dropped 98 of the first model’s errors and picked up 103 others.',
        'An error here means a difference from the supplied label. This comparison simulated referrals. It measured neither human corrections nor time saved.',
    ),
    'tools/ai-support-retest/': (
        'In one split of a GPT-4.1 simulation, 30 tasks passed twice. Eight of those failed at least one of the two remaining checks.',
        'These figures cannot predict customer incidents or rank today’s products.',
        'The benchmark team supplied the simulated conversations and scores. Ahmadreza Samadi compared the two decision rules. This analysis has no independent review or endorsement.',
    ),
    'writing/property-data-enrichment.html': (
        'A genuine photo can still be on the wrong listing. In this fictional AI test, both records use the same numbering system. Keep listing 357 fixed and verify each photo’s source. The system should attach the photo of property 357 and flag the photo of 852 for review.',
        'This exercise tests how a system uses verified IDs. It cannot tell which building appears in a photo.',
    ),
    'tools/review-ai-answers/': (
        'In my document study, two AI judges gave the same initial label to 709 of 720 public replies. A later consistency check changed seven of those shared judgments.',
        'The later check happened after the totals were visible. The judges and assistants came from one provider. No human independently validated the labels. These changes cannot establish a general error rate.',
    ),
    'studies/ai-document-conflicts/': (
        '48 fictional document conflicts',
        'short English records',
        'The prompt explicitly lets the model stop. That permission may explain part of the gain.',
        'All three systems and both judges came from the same provider.',
        'AI scoring only. No human review.',
    ),
    'tools/ai-document-test/': (
        'The published results cover only English cases.',
    ),
    'writing/ai-agent-safety-boundaries.html': (
        'Ahmadreza Samadi’s rule for AI agent permissions is to give the assistant a way to propose a change and test that it cannot approve its own proposal.',
    ),
    'tools/ai-agent-cost-calculator/': (
        'The starting figures are invented. One hundred attempts cost 0.20 each. That makes 20 before review. '
        'Sixty minutes at 30 an hour adds 30. Eighty accepted results share the entire cost of 50. '
        'The answer is 0.625 per accepted result, compared with 0.50 per attempt including review.',
    ),
    'studies/ai-summary-missing-clauses/': (
        'With a two-document limit, 23 of 60 fictional cases were missing at least one source cited in the answer key.',
        'This is a calculation about source coverage. It does not measure AI accuracy.',
    ),
    'studies/ai-adoption-gap/': (
        'The gap in reported AI use narrowed in seven of the 26 EU countries with unflagged estimates for 2025 and 2026. In the other 19, the gap widened in percentage points. Relative to its starting level, the share of small firms using AI grew faster than the large-firm share in all 26.',
        'Eurostat covers selected industries. Small firms have 10–49 people and large firms have 250 or more. Use means reporting at least one listed AI technology. This comparison measures adoption. It cannot establish productivity or profit.',
    ),
    'studies/business-ai/': (
        'In this fictional comparison, halving the price saves $10 on 100 attempts. With 80 accepted results either way, 20 extra minutes of review at $30 an hour use up the saving.',
        'Holding the quality rule fixed, every four fewer accepted results cut the available review time by five minutes in this example.',
        'I compared two rules on eight fictional jobs. Both follow any applicable instruction in the last three messages. When it is missing, one asks for it and the other guesses from a coworker’s remark.',
        'Guessing matched five final decisions and asking matched three. Only two replies under the guessing rule were justified by the messages shown. Asking earned all eight points on that measure. One guess missed an instruction to stop. These were scripted replies. No AI model was tested in this example.',
        'Before the demonstration, write down which message authorizes each action and when to pause. Ask both suppliers to keep the exact input and the reply. Check missed stops separately before you compare the price per accepted result.',
        'Eleven versions of Ahmadreza Samadi’s reference archive share the name research.zip. Download the offline file reader (ZIP). Extract the reader, open Identify.html and select the original file you saved. The reader checks 135 file versions on your device and lets you save a citation for an exact match. A match cannot confirm a study’s conclusions.',
    ),
    'studies/ai-real-estate-eu/': (
        'In 2026, 13.6% of EU real estate firms with at least 10 people reported using AI for marketing or sales. Among real estate firms already using AI, the share was 36.7%.',
        'Real estate was 4.7 percentage points above the EU benchmark for any AI use. For marketing or sales across all firms it was 0.3 points below. A high adoption rate alone tells you little about how often agents use AI to advertise a property.',
        'Eurostat’s 2026 survey covers firms with at least 10 employees or self-employed people in selected industries. Firms could choose several uses. The survey does not show how often a tool was used or whether it paid for itself.',
    ),
    'studies/ai-construction-eu/': (
        'In 2026, 8.7% of EU construction firms with at least 10 people reported using AI for administration or management. The rate reached 36.6% among construction firms using AI.',
        'Across the industries covered, 13.5% of firms used AI for administration or management. Construction was 4.8 percentage points lower. The survey groups many office tasks together. It cannot tell a project manager how many contractors use AI to reconcile changes to an order.',
        'Eurostat’s 2026 survey covers firms with at least 10 employees or self-employed people in selected industries. Firms could choose several uses. The survey does not show how often a tool was used or whether it paid for itself.',
    ),
    'studies/ai-transport-storage-eu/': (
        'In 2026, 4.0% of EU transport and storage firms with at least 10 people reported using AI for logistics. Among firms in that sector using AI, the share was 18.1%.',
        'Overall AI use in transport and storage was 10.9 percentage points below the EU benchmark. For logistics across all firms the direction reversed. The sector was 1.3 points above the benchmark. A dispatcher needs the second comparison when asking how common that particular use is.',
        'Eurostat’s 2026 survey covers firms with at least 10 employees or self-employed people in selected industries. Firms could choose several uses. The survey does not show how often a tool was used or whether it paid for itself.',
    ),
    'studies/ai-property-id-search/': (
        'In a text search of 900 fictional listings, changing 357 to ٣٥٧ in an Arabic request for a roof photo moved the right listing from first to 762nd. Few listings fell that far.',
        'In Ahmadreza Samadi’s Arabic test, writing the same property numbers with Arabic-Indic digits moved 399 of 900 correct listings out of the top ten. None entered. The catalogue kept Western digits throughout.',
        'One text model ranked fictional labels. It saw no images. These counts cannot establish how often a real system links a photo to the wrong property.',
        'In Ahmadreza Samadi’s test of 900 fictional Arabic searches, finding 554 matches took 5,122 checks with ten results. After the digit change, finding 554 matches with 105 results took 56,955 or 56,956 checks. These are calculated inspections. No reviewer was timed.',
        'Count one check per listing, in order. Stop at the right ID or at the end. The 346 unsuccessful searches alone used 346 × 105 = 36,330 checks. Listing 756 tied at positions 24 and 25, which explains the one-check difference.',
        'Yes. In Ahmadreza Samadi’s fictional test, four of 12 arrangements put the right photos on both listings. Only one of those four also put the approved photo first on both.',
        'I counted the two lobby copies as identical and allowed both to land on one listing. These are possible arrangements. The test compares IDs. It measures no AI model or supplier error rate.',
        'Keep the approved list from before delivery. Ask for the listing ID, display position and photo ID on every row. In a longer gallery, two later photos can trade places while both checks pass. Compare every position and verify the live page.',
        'In Ahmadreza Samadi’s simulation of 900 Arabic property searches, checking up to three results took 73 minutes and 20 seconds less than checking up to ten. The longer list saved 173 file lookups but added 2,956 checks. The answer depends on how long each task takes.',
        'Take five seconds to compare a candidate ID and one minute to find the record in the original files. Stop at the first correct ID. If it never appears, open the file. A limit of zero means going straight to the files. Use an exact lookup first whenever a trusted ID resolves the record.',
        'At three results, 2,166 checks and 519 file lookups cost 41,970 seconds. At ten, the same work takes 46,370 seconds. Going straight to the files takes 54,000 seconds.',
        'Time the difficult cases separately. If files left after three checks take 90 seconds to retrieve, stopping at three now takes 57,540 seconds in total. The direct route still takes 54,000 if it averages one minute per case. These times are assumptions chosen after inspecting the ranks. They exclude system latency and errors in human review.',
        'Yes. In Ahmadreza Samadi’s English test of 900 fictional property files, two arrangements both sent 890 files to review. One accepted ten correct matches. The other accepted nine correct matches and one wrong one.',
        'One text model searched four photo labels per file. I required all four searches to pick the same listing first, then held every file claiming a listing already claimed by another agreed file in its batch. I used nine batches of 100 files, ordered by ID from 100 to 999.',
        'All four searches picked listing 507 for each of files 507, 508 and 509. File 100 had no agreement. Swap 100 with 507 and the correct file now stands alone in its new batch. Start over and swap 100 with 508 instead. This time the wrong file stands alone and passes.',
        'The rankings never changed. I checked all 360,000 ways to exchange two files across batches in this example. The comparison followed an earlier test and measures no live error rate. The model saw text alone.',
        'Ask for the IDs behind each automatic match. If each listing can belong to just one file, check for conflicts across the whole delivery. That check can still miss a unique wrong match. Use a trusted ID directly when you have one.',
    ),
    'studies/ai-booking-confirmations/': (
        'Two people ask to view the same flat at 4 pm. Only one person can take the slot. Why did the assistant confirm both visits when the calendar shows just one?',
        'The simulated assistant based its reply on the last availability check. In 36 of 70 sequences it confirmed both visitors but saved just one booking. When the reply depended on the result of the save, every confirmation matched the calendar.',
    ),
    'studies/ai-citation-stability/': (
        'In a separate test on one site, one text reader kept 12 of 156 section destinations when given full web addresses. All 12 were correct. The test covered text extraction before a model answered.',
        'Counting only website hosts made five of the 24 pairs look more similar. Two became full matches. Three went from no overlap to partial overlap.',
        'Each of 24 business questions was asked twice. Four pairs of answers cited exactly the same set of links. Thirteen shared some links and seven shared none.',
    ),
    'studies/ai-instruction-test/': (
        'In these eight fictional histories, the last three messages contain the deciding instruction in two cases. A handoff plus those messages covers six. Seven full histories contain an instruction. One job never received a decision.',
        'These counts describe the messages supplied to the assistant. No model was scored. The short examples cannot measure how much text a system can handle.',
        'Two fixed rules follow the latest instruction the coordinator gave for that job in the last three messages. If none appears, one asks for evidence and the other guesses from a coworker’s message.',
        'Across eight fictional jobs, guessing matched five final decisions and asking matched three. When the score required a reply justified by the visible messages, guessing scored two and asking scored eight. The guessing rule missed one explicit stop.',
        'The coworker’s cue was chosen to illustrate the scoring problem. These are scripted replies. Save the input alongside every reply so a reviewer can check what evidence was available.',
    ),
    'studies/business-ai-adoption/': (
        'Eurostat’s 2025 and 2026 surveys cover selected industries. '
        'Among non-users who had considered AI, a larger share cited privacy in 2026 than in 2021 in all 12 countries with complete, unflagged answers.',
    ),
}
STUDY_FILES = {
    'tools/ai-chat-handoff/': ('decision-windows.csv', 'Samadi-Chat-Handoff-1.0.zip'),
    'tools/ai-sql-join-check/': ('metro-swaps.csv', 'Samadi-SQL-Join-Check-1.0.zip'),
    'tools/valuation-range.html': ('valuation-repeats.csv',),
    'tools/mrr-calculator/': ('example.csv', 'depths.csv', 'Samadi-Search-Ranks-1.0.zip'),
    'tools/ai-agent-review-budget/': ('groups.csv', 'budgets.csv', 'Samadi-AI-Review-Budget-1.0.zip'),
    'tools/compare-review-queues/': ('examples.csv', 'remaining.csv', 'review-capacity.csv', 'property-sources.ris', 'next-reviews.ris', 'Samadi-Next-Reviews-1.0.zip'),
    'tools/compare-ai-models/': ('example.csv', 'weights.csv', 'directions.csv', 'shop.csv', 'supplier-cases.csv', 'Samadi-AI-Vendor-Questions-1.0.zip'),
    'tools/ai-api-cost-calculator/': ('fee-limits.csv', 'rollover-fees.csv'),
    'tools/ai-use-by-technology/': ('Samadi-EU-AI-Technology-2026.zip', 'technology-use.csv', 'country-pairs.csv', 'samadi-ai-use-en.ris'),
    'tools/ai-tool-error-rate/': ('Samadi-Tool-Rates-1.0.zip', 'rates.csv'),
    'tools/ai-review-capacity/': ('Samadi-Review-Capacity-1.0.zip', 'capacity.csv'),
    'tools/ai-duplicate-charges/': ('Samadi-Duplicate-Charges-1.0.zip', 'checks.csv'),
    'tools/rag-hit-rate/': ('Samadi-Retrieval-Depth-1.0.zip', 'depth.csv'),
    'tools/ai-inventory-check/': ('Samadi-Two-Orders-1.0.zip', 'ledger.csv'),
    'tools/ai-use-by-firm-size/': ('Samadi-AI-by-Size-1.0.zip', 'ai-by-size.csv'),
    'tools/ai-document-sample/': ('Samadi-Document-Sample-1.0.zip', 'comparison.csv'),
    'tools/business-ai-data/': ('Samadi-Data-Finder-1.2.zip', 'confirmation-rates.csv', 'datapackage-1.2.json'),
    'tools/ai-pilot-checklist/': ('Samadi-AI-Pilot-Checklist-1.0.zip', 'Samadi-Distinct-Requests-1.0.zip'),
    'studies/ai-document-accuracy/': ('pass-rates.csv', 'same-average.csv', 'Samadi-Document-Pass-Rates-1.0.zip', 'samadi-ai-document-accuracy-en.ris',
        'schema-results.csv', 'Samadi-JSON-Schema-1.0.zip',
        'field-agreement.csv', 'Samadi-Field-Agreement-1.0.zip'),
    'studies/ai-retry-cost/': ('handoffs.csv', 'Samadi-Retry-Handoffs-1.0.zip', 'review-minutes.csv', 'Samadi-Retry-Review-1.0.zip',
                               'verified-retries.json', 'Samadi-Retry-Review-Limits-1.0.zip', 'samadi-ai-retry-cost-en.ris'),
    'studies/ai-cost-per-resolution/': ('tickets.csv', 'Samadi-Ticket-Cost-1.0.zip', 'samadi-ai-cost-per-resolution-en.ris',
        'seven-quotes.csv', 'Samadi-Finish-Tickets-1.0.zip'),
    'studies/ai-time-savings/': ('schedules.csv', 'Samadi-AI-Invoices-1.0.zip', 'overtime.csv', 'Samadi-AI-Overtime-1.0.zip', 'samadi-ai-time-savings-en.ris'),
    'studies/ai-repeat-purchase/': ('summary.csv', 'Samadi-Repeat-Purchase-1.0.zip', 'samadi-ai-repeat-purchase-en.ris'),
    'studies/ai-multilingual-search-evaluation/': ('same-total.csv', 'Samadi-Search-Judgments-1.0.zip', 'samadi-ai-multilingual-search-evaluation-en.ris', '/assets/resources/Samadi-Score-Changes-1.0.zip',
        'review-order.csv', 'Samadi-Review-Order-1.0.zip', 'export-depth.csv', 'Samadi-Export-Depth-1.0.zip',
        'repair-checks.csv'),
    'studies/ai-vendor-scorecard/': ('two-checks.csv', 'review-method.zip', 'samadi-ai-vendor-scorecard-en.ris', '/assets/resources/Samadi-Score-Changes-1.0.zip',
        'case-coverage.csv', 'Samadi-Vendor-Template-1.0.zip', 'pilot-outcomes.csv',
        'Samadi-Fourth-Run-1.0.zip'),
    'writing/property-data-enrichment.html': ('/assets/resources/samadi-photo-returns-v1.csv', '/assets/resources/Samadi-Photo-Returns-1.0.zip'),
    'studies/ai-document-conflicts/': ('breakdown.csv', 'rebuild.zip'),
    'studies/business-ai-adoption/': ('report.pdf', 'reproduce.zip', 'samadi-business-ai-adoption-en.ris'),
    'studies/ai-instruction-test/': ('handoff-test.zip', 'answers-en.csv', 'scoring-example.zip', 'samadi-ai-instruction-test-en.ris'),
    'studies/ai-citation-stability/': ('citations.csv', 'study.zip', 'brief.pdf', 'samadi-ai-citation-stability-en.ris', '/assets/resources/Samadi-Citation-Check-1.0.zip'),
    'studies/ai-booking-confirmations/': ('outcomes.csv', 'steps.csv', 'one-viewing.zip', 'samadi-ai-booking-confirmations-en.ris'),
    'studies/ai-real-estate-eu/': ('figures.csv', 'samadi-ai-real-estate-eu-en.ris'),
    'studies/ai-construction-eu/': ('figures.csv', 'samadi-ai-construction-eu-en.ris'),
    'studies/ai-transport-storage-eu/': ('figures.csv', 'samadi-ai-transport-storage-eu-en.ris'),
    'studies/ai-property-id-search/': ('case357.csv', 'from_ascii_10.csv', 'depths.csv', 'ranks.csv', 'paired_ids.csv', 'review-work.csv', 'review-lookup.csv', 'Samadi-Property-Review-1.0.zip', 'Samadi-Property-Batches-1.0.zip', 'Samadi-Search-Work-1.0.zip', 'samadi-ai-property-id-search-en.ris',
        'listing-covers.csv', 'Samadi-Listing-Covers-1.0.zip'),
    'studies/business-ai/': ('review-limits.csv', 'research.zip', 'Samadi-File-References.zip', 'sources-en.ris'),
    'studies/ai-adoption-gap/': ('countries.csv', 'reproduce.zip', 'samadi-ai-adoption-gap-en.ris'),
    'studies/ai-summary-missing-clauses/': ('limits.csv', 'reproduce.zip', 'inputs.zip', 'samadi-ai-summary-missing-clauses-en.ris'),
}
GROUPS = ('Profile', 'Business AI in practice', 'Work', 'Tools', 'Writing', 'Topics', 'Studies', 'Films', 'Explainers')
RESOURCE_DESCRIPTIONS = {
    'AI workflow cost ledger': 'AI workflow cost ledger includes retries, failed attempts and caller-defined acceptance; the workbook and worked examples are fictional.',
    'ACS2024 metro rent burden': 'ACS2024 metro rent-burden data with a CSV, chart, method and limits; not a property-level estimate.',
}


# Complete, reviewed source sentences from the two existing frozen companion
# descriptions longer than 30 words. Match the entire source string so changed
# or unknown copy still fails closed. Nothing is listed before its page exists.
REVIEWED_DESCRIPTION_SENTENCES = {
    'Mira, a fictional building manager, sees a high energy bill and wants new equipment. Instead of choosing a machine from one number, she asks for the building assets and operations to be assessed.':
        'Mira, a fictional building manager, sees a high energy bill and wants new equipment.',
    'In a fictional dispatch library, adding more helpers does not shorten the queue: every independent task waits for the same key. The illustration asks where work must be coordinated and where it can proceed independently.':
        'In a fictional dispatch library, adding more helpers does not shorten the queue: every independent task waits for the same key.',
}

# The frozen watch renderer prepends exactly this phrase to the same source.
for _source, _sentence in list(REVIEWED_DESCRIPTION_SENTENCES.items()):
    REVIEWED_DESCRIPTION_SENTENCES['Watch the English film: ' + _source] = 'Watch the English film: ' + _sentence
REVIEWED_DESCRIPTION_SENTENCES[
    'Watch the English film: Zara, a fictional research coordinator, receives an AI-generated result. A polished answer alone does not explain which assumptions support it, what was checked, or what its limitations mean.'
] = 'Watch the English film: Zara, a fictional research coordinator, receives an AI-generated result.'


class PublicResourceParser(HTMLParser):
    """Read only visible list items in the existing public-tools-data block."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.item = None
        self.in_link = False
        self.resources = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'div':
            if self.depth:
                self.depth += 1
            elif 'public-tools-data' in (attrs.get('class') or '').split():
                self.depth = 1
        if not self.depth:
            return
        if tag == 'li':
            if self.item is not None:
                raise ValueError('Nested public resource list item')
            self.item = {'text': [], 'label': [], 'url': None}
        elif tag == 'a' and self.item is not None:
            href = attrs.get('href', '')
            if href.startswith('https://github.com/ahmadreza-smdi/'):
                if self.item['url'] is not None:
                    raise ValueError('Multiple public code links in one resource')
                self.item['url'] = href
                self.in_link = True

    def handle_data(self, text):
        if self.depth and self.item is not None:
            self.item['text'].append(text)
            if self.in_link:
                self.item['label'].append(text)

    def handle_endtag(self, tag):
        if not self.depth:
            return
        if tag == 'a':
            self.in_link = False
        elif tag == 'li' and self.item is not None:
            item = self.item
            self.item = None
            if item['url']:
                label = re.sub(r'\s+', ' ', ''.join(item['label'])).strip()
                text = re.sub(r'\s+', ' ', ''.join(item['text'])).strip()
                if not label or not text.startswith(label):
                    raise ValueError('Public resource must begin with its linked label')
                description = text[len(label):].lstrip(' —–-:')
                if not description:
                    raise ValueError('Public resource description is missing')
                if any(url == item['url'] for _, url, _ in self.resources):
                    raise ValueError('Duplicate public resource URL')
                self.resources.append((label, item['url'], description))
        elif tag == 'div':
            self.depth -= 1


def public_resources(text):
    parser = PublicResourceParser()
    parser.feed(text)
    parser.close()
    if parser.depth or parser.item is not None:
        raise ValueError('Incomplete public resource block')
    return parser.resources


def page_for(url):
    relative = url.replace(BASE, '', 1)
    return ROOT / (relative + 'index.html' if relative == '' or relative.endswith('/') else relative)


def meta(text, name):
    match = re.search(r'<meta\s+name="' + name + r'"\s+content="([^"]*)"', text)
    return html.unescape(match[1]).strip() if match else ''


def title(text):
    match = re.search(r'<title>([^<]*)</title>', text)
    value = html.unescape(match[1]).strip() if match else ''
    return re.sub(r'\s*\|\s*Ahmadreza Samadi$', '', value)


def entries():
    tree = ElementTree.parse(ROOT / 'sitemap.xml')
    for loc in tree.getroot().findall('s:url/s:loc', NS):
        url = loc.text.strip()
        page = page_for(url)
        if page.is_file():
            yield url, page.read_text()


def section(url):
    path = url.replace(BASE, '', 1)
    if path.startswith(('fa/', 'ar/')):
        return None
    if path in ('', 'about.html'):
        return 'Profile'
    if path in BUSINESS_PATHS:
        return 'Business AI in practice'
    if path.startswith('work/'):
        return 'Work'
    if path.startswith('tools/'):
        return 'Tools'
    if path.startswith('watch/'):
        return 'Films'
    if path.startswith('topics/'):
        return 'Topics'
    if path.startswith('writing/'):
        return 'Writing'
    if path.startswith('studies/'):
        return 'Studies'
    if path.startswith('carousels/'):
        return 'Explainers'
    return 'Profile'


def description(value, url):
    """Keep complete source descriptions; never silently truncate a factual qualification."""
    value = REVIEWED_DESCRIPTION_SENTENCES.get(value, value)
    count = len(value.split())
    if not 10 <= count <= 30:
        raise ValueError(f'{url}: description must have 10–30 words; found {count}')
    return value


def entry(label, url, copy, film=None):
    suffix = f' (article + [film]({film}))' if film else ''
    return f'- [{label}]({url}){suffix}: {description(copy, url)}'


def recent_companions(pages, limit=12):
    """Keep the latest published film articles and carousel galleries discoverable.

    Selection uses original metadata dates, never the build clock or an unpublished
    schedule. Paired watch links remain beside their article in the curated map.
    """
    candidates = []
    for url, text in pages.items():
        if not url.startswith((BASE + 'writing/', BASE + 'carousels/')) or not url.endswith('.html'):
            continue
        metadata = PageMetadata.from_text(text)
        kind = 'Article' if url.startswith(BASE + 'writing/') else 'CollectionPage'
        records = [r for r in metadata.records if r.get('@type') == kind]
        if kind == 'Article' and not any(r.get('@type') == 'VideoObject' for r in metadata.records):
            continue
        if len(records) != 1 or not records[0].get('datePublished'):
            raise ValueError('Missing dated companion metadata: ' + url)
        candidates.append((publication_time(records[0]['datePublished']), url))
    candidates.sort(key=lambda item: (-item[0].timestamp(), item[1]))
    return {url for _, url in candidates[:limit]}


# Reviewed local resources shown only in the full catalogue. The shorter map keeps its existing scope.
FULL_RESOURCES = {
    'tools/': ('Samadi-Completion-Range-1.0.zip',),
    'studies/business-ai/': (
        'feed.xml',
    ),
    'studies/ai-document-conflicts/': (
        'brief.pdf',
        'document-tests.zip',
        'earlier.md',
        'protocol.md',
        'results.json',
        'rubric.md',
        'rules.md',
    ),
    'tools/ai-document-test/': (
        '/studies/ai-document-conflicts/blank-check.zip',
        '/studies/ai-document-conflicts/individual-packs.zip',
        '/studies/ai-document-conflicts/ten-packs.pdf',
        '/studies/ai-document-conflicts/ten-packs.txt',
    ),
    'tools/review-ai-answers/': (
        '/studies/ai-document-conflicts/rebuild.zip',
    ),
    'studies/business-ai-adoption/': (
        'CITATION.cff',
        'analysis-plan.md',
        'country-waves.csv',
        'data-notes.md',
        'dictionary.csv',
        'findings.md',
        'flags.csv',
        'groups.csv',
        'literature.md',
    ),
    'studies/ai-summary-missing-clauses/': (
        '/studies/ai-document-conflicts/rebuild.zip',
    ),
    'studies/ai-adoption-gap/': (
        '/studies/business-ai-adoption/reproduce.zip',
    ),
}


# Preserve the exact study and its limitations together in both text editions.
REVIEW_STUDIES = {
    'tools/ai-pilot-checklist/': (
        'teams', '436158909519560b79a4357596d560c01565b854',
        ('four review teams had 193 slots', 'I used 15 simulated batches', 'one check per attempted change'),
        ('README.md', 'batches.csv', 'omissions.csv', 'Samadi-Review-Teams-1.0.zip',
         'review-capacity.ipynb', 'teams.ris')),
    'tools/ai-agent-review-budget/': (
        'stress', '6aabcb8957b45fd9ef2e590bc0a4d12b0a359b92',
        ('raises the peak from 179 to 182 checks', 'The rearranged peaks are hypothetical.'),
        ('README.md', 'METHOD.md', 'limits.csv', 'Samadi-Review-Stress-1.0.zip', 'stress.ris')),
}


def review_sources(path):
    part, commit, _, files = REVIEW_STUDIES[path]
    project = 'ahmadreza-smdi/ai-decision-check/'
    blob = 'https://github.com/' + project + 'blob/' + commit + '/'
    raw = 'https://raw.githubusercontent.com/' + project + commit + '/'
    links = []
    for name in files:
        base = blob if name.endswith(('.md', '.ipynb')) else raw
        folder = 'references/by-result/' if name.endswith('.ris') else 'approvals/' + part + '/'
        links.append(base + folder + name)
    return links


def review_summary(doc, path, eligible):
    section, _, required, _ = REVIEW_STUDIES[path]
    within = lambda node: eligible(node) and node.within(
        lambda p: p.tag == 'section' and p.get('id') == section)
    paragraphs = [p for p in doc.tags('p') if within(p)]
    links = [a for a in doc.tags('a') if within(a)]
    if [a.get('href') for a in links] != review_sources(path):
        raise ValueError('Check the review study links in ' + path)
    result = []
    for phrase in required:
        matches = [p for p in paragraphs if phrase in p.text()]
        if len(matches) != 1:
            raise ValueError('Check the review example and its limits in ' + path)
        result.append(matches[0].text())
    if 'Ahmadreza Samadi' not in result[0] or not all(a.text() for a in links):
        raise ValueError('Missing attribution or study label')
    # The team study puts its source in the answer, the swap example below it.
    if section == 'teams':
        link = links[0]
        if not result[0].endswith(link.text()):
            raise ValueError('Keep the team study in the answer')
        result[0] = result[0][:-len(link.text())].rstrip()
        if not result[1].endswith(links[1].text()):
            raise ValueError('Check the training batch counts')
        result[1] = result[1][:-len(links[1].text())].rstrip()
    sources = ' · '.join(f'[{link.text()}]({link.get("href")})' for link in links)
    return ' '.join(result) + ' ' + sources


def source_details(url, text, *, full=False):
    """Include only material that can also be found on the linked page."""
    path = url.removeprefix(BASE)
    notes = SOURCE_NOTES.get(path, ())
    files = STUDY_FILES.get(path, ())
    if full:
        files += FULL_RESOURCES.get(path, ())
        resolved = [urljoin(url, name) for name in files]
        if len(set(resolved)) != len(resolved):
            raise ValueError('A resource was listed twice for ' + url)
    if not notes and not files:
        return ''
    doc = Document(text)

    def eligible(node):
        return (node.within(lambda e: e.tag == 'main') and
                not node.within(lambda e: 'hidden' in e.attrs or e.tag in ('template', 'noscript')))

    paragraphs = [p.text() for p in doc.tags('p') if eligible(p)]
    for note in notes:
        if not any(note in p for p in paragraphs):
            raise ValueError(f'Review changed source or qualification on {url}: {note}')
    # A short population label can precede the complete sentences.
    lines = []
    if notes:
        if path == 'studies/ai-document-conflicts/':
            lines.append(f'{notes[0]} · {notes[1]}. ' + ' '.join(notes[2:]))
        else:
            lines.append(' '.join(notes))
    if path == 'tools/compare-ai-models/':
        def here(node):
            return eligible(node) and node.within(lambda p: p.tag == 'section' and p.get('id') == 'error-cost')

        costs = [p.text() for p in doc.tags('p') if here(p)]
        trial = [a for a in doc.tags('a') if here(a)]
        if len(costs) != 5 or tuple(a.get('href') for a in trial) != ('https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/misroutes-v1.0.0/examples/misroutes/README.md', 'https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/misroutes-v1.0.0/Samadi-Routing-Errors.csv', 'https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/misroutes-v1.0.0/Samadi-Routing-Errors.html'):
            raise ValueError('Review the error cost example and evidence')
        lines.extend(costs[:4])
        lines.append(' · '.join(f'[{a.text()}]({a.get("href")})' for a in trial))
    if path == 'tools/':
        def here(node):
            return eligible(node) and node.within(lambda p: p.tag == 'section' and p.get('id') == 'same-score')

        costs = [p.text() for p in doc.tags('p') if here(p)]
        trial = [a for a in doc.tags('a') if here(a)]
        if len(costs) != 6 or tuple(a.get('href') for a in trial) != ('https://a-samadi.com/tools/same-score-cases.csv', 'https://a-samadi.com/studies/ai-vendor-scorecard/#score-changes', 'https://raw.githubusercontent.com/ahmadreza-smdi/ahmadreza-smdi/main/docs/reading/business-ai/questions/Samadi-Question-Finder-1.1.zip'):
            raise ValueError('Review the equal accuracy example and evidence')
        lines.extend(costs[:4])
        lines.append(' · '.join(f'[{a.text()}]({a.get("href")})' for a in trial))
        def in_repeat(node):
            return eligible(node) and node.within(lambda p: p.tag == 'section' and p.get('id') == 'cost-per-task')

        paragraphs = [p.text() for p in doc.tags('p') if in_repeat(p)]
        sources = [a for a in doc.tags('a') if in_repeat(a)]
        if len(paragraphs) != 6 or tuple(a.get('href') for a in sources) != ('https://a-samadi.com/tools/ai-repeat-cost.csv', 'https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/retry-evidence-v1.0.0/references/patterns.csv', 'https://arxiv.org/abs/2506.07982', 'https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/cost-sources-v1.0.0/guide/README.md', 'https://a-samadi.com/studies/business-ai/#cost'):
            raise ValueError('Check the repeated task example and sources')
        lines.extend(paragraphs[:4])
        lines.append(' · '.join(f'[{a.text()}]({a.get("href")})' for a in sources))
    if path == 'studies/ai-vendor-scorecard/':
        links = [a for a in doc.tags('a') if eligible(a) and a.within(
            lambda node: node.tag == 'section' and node.get('id') == 'fourth-check')]
        if len(links) != 4 or links[1].get('href') != 'https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/c096ee099f8fc2f37ebefce9fd5d54820fe1773e/examples/fourth-run/fourth-run.csv' or links[2].get('href') != 'https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/657ab1e62a5e04168c88f495a1d2d6c5c6566cb5/references/patterns.csv' or links[3].get('href') != 'https://arxiv.org/abs/2506.07982':
            raise ValueError('Check the fourth test sources')
        lines.extend(f'[{a.text()}]({a.get("href")})' for a in links[1:])
    if path == 'tools/ai-pilot-checklist/':
        def in_distinct(node):
            return eligible(node) and node.within(
                lambda s: s.tag == 'section' and s.get('id') == 'distinct')
        texts = [p.text() for p in doc.tags('p') if in_distinct(p)]
        links = [a for a in doc.tags('a') if in_distinct(a)]
        if (len(texts) != 5 or 'Ahmadreza Samadi' not in texts[0] or 'fictional' not in texts[0]
                or [a.get('href') for a in links] != list(DISTINCT_SOURCES)):
            raise ValueError('Check the repeated request and its sources')
        lines.extend(texts[:4])
        # The download list below already includes the offline file.
        lines.append(f'[{links[0].text()}]({links[0].get("href")})')
    if path == 'studies/ai-retry-cost/':
        pairs = [p for p in doc.tags('p') if eligible(p) and p.within(
            lambda node: node.tag == 'section' and node.get('id') == 'pairing')]
        links = [a for a in doc.tags('a') if eligible(a) and a.within(
            lambda node: node.tag == 'section' and node.get('id') == 'pairing')]
        expected = (
            'https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/retry-pairs-v1.0.0/Samadi-Retry-Pairs.html',
            'https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/retry-pairs-v1.0.0/Samadi-Retry-Pairs.csv',
            'https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/retry-pairs-v1.0.0/examples/retry-pairs/README.md',
            'https://arxiv.org/abs/2506.07982',
        )
        if len(pairs) != 4 or tuple(a.get('href') for a in links) != expected:
            raise ValueError('Check the task ID comparison and sources')
        lines.extend(p.text() for p in pairs[:3])
        lines.append(' · '.join(f'[{a.text()}]({a.get("href")})' for a in links))
        section = [p for p in doc.tags('p') if eligible(p) and p.within(
            lambda node: node.tag == 'section' and node.get('id') == 'verified')]
        for key in ('In Ahmadreza Samadi’s fictional example', 'This settles the cost comparison only.',
                    'In a separate fictional workbook test by Ahmadreza Samadi', 'The original workbook flagged'):
            passage, = [p.text() for p in section if p.text().startswith(key)]
            lines.append(passage)
        sources = [a for a in doc.tags('a') if eligible(a) and a.get('href') in ORDER_AUDIT_SOURCES]
        if [a.get('href') for a in sources] != list(ORDER_AUDIT_SOURCES):
            raise ValueError('Check the three workbook sources')
        lines.append(' · '.join(f'[{a.text()}]({a.get("href")})' for a in sources))
    if path in REVIEW_STUDIES:
        lines.append(review_summary(doc, path, eligible))
    if path == 'writing/property-data-enrichment.html':
        # The location comparison uses historical sales. Keep it separate from
        # the fictional photo assignment exercise on the same page.
        byline, = [p for p in doc.tags('p') if p.get('class') == 'byline' and eligible(p)]
        if 'By Ahmadreza Samadi' not in byline.text():
            raise ValueError('Check the author of the comparable sales analysis')
        sources = (
            ('https://doi.org/10.24432/C5J30W', 'In 111 of 157 tests, at least two shared coordinates. In 26, all five did.'),
            ('https://github.com/ahmadreza-smdi/ai-decision-check/blob/comparable-sales-v1.0.0/property/comparables/README.md',
             'This comparison uses distance alone. It cannot establish duplicate sales or estimate current prices.'),
        )
        parts = []
        for url0, required in sources:
            ref, = [a for a in doc.tags('a') if eligible(a) and a.get('href') == url0 and a.text()]
            para, = [p for p in doc.tags('p') if ref.within(lambda parent: parent is p)]
            if required not in para.text() or para.text().count(ref.text()) != 1:
                raise ValueError('Check comparable sales results and limitations')
            link = f'[{ref.text()}]({url0})'
            parts.append(para.text().replace(ref.text(), link))
        lines.append('Ahmadreza Samadi · Historical sales. ' + ' '.join(parts))
        # Keep the error threshold, review capacity and missed files together.
        checks = (
            ('https://github.com/ahmadreza-smdi/ai-decision-check/blob/valuation-review-v1.0.0/property/review/README.md',
             ('157 historical sales in Taiwan', '37 estimates missed the recorded unit price by at least 20%',
              '29 files selected across four periods included 13 large errors and left 24 out.')),
            ('https://github.com/ahmadreza-smdi/ai-decision-check/blob/valuation-review-v1.0.0/property/review/results.csv',
             ('put 9 large errors on the list', 'The two lists shared just 8 files.',
              'Selection does not show how many errors a reviewer would correct.')),
        )
        review_parts = []
        for source, expected in checks:
            link, = [a for a in doc.tags('a') if eligible(a) and a.get('href') == source and a.text()]
            paragraph, = [p for p in doc.tags('p') if link.within(lambda parent: parent is p)]
            text = paragraph.text()
            if any(fragment not in text for fragment in expected) or text.count(link.text()) != 1:
                raise ValueError('Check the valuation review results and scope')
            review_parts.append(text.replace(link.text(), f'[{link.text()}]({source})'))
        lines.append('Ahmadreza Samadi · Property valuation review. ' + ' '.join(review_parts))
    if files:
        links = []
        for name in files:
            target = urljoin(url, name)
            label = next((node.text() for node in doc.tags('a')
                          if eligible(node) and urljoin(url, node.get('href')) == target
                          and node.text()), '')
            if not label or not page_for(target).is_file():
                raise ValueError('Missing study download or visible link: ' + target)
            links.append(f'[{label}]({target})')
        lines.append(' · '.join(links))
    return ''.join('\n  ' + line for line in lines)


def film_destinations(pages):
    """Match the actual media, as in the RSS feed. Related reading can link to other films."""
    by_media = {}
    for url, text in pages.items():
        if not url.startswith(BASE + 'watch/') or not url.endswith('.html'):
            continue
        metadata = PageMetadata.from_text(text)
        videos = [r for r in metadata.records if r.get('@type') == 'VideoObject']
        if (metadata.language != 'en' or metadata.canonicals != [url]
                or len(videos) != 1 or not videos[0].get('contentUrl')):
            raise ValueError('Invalid watch page: ' + url)
        media = videos[0]['contentUrl']
        if media in by_media:
            raise ValueError('Ambiguous watch page for ' + media)
        by_media[media] = url
    return by_media


def companion_film(text, by_media):
    records = PageMetadata.from_text(text).records
    related = {by_media[r['contentUrl']] for r in records
               if r.get('@type') == 'VideoObject' and r.get('contentUrl') in by_media}
    if len(related) > 1:
        raise ValueError('Ambiguous companion film: ' + ', '.join(sorted(related)))
    return next(iter(related), None)


VENDOR_GUIDE = 'https://github.com/ahmadreza-smdi/ai-decision-check/blob/vendor-scorecard-v1.0.0/vendors/'
VENDOR_FILES = {
    'studies/ai-real-estate-eu/index.html': ('S83', 'D75'),
    'studies/ai-construction-eu/index.html': ('K37', 'V46'),
    'studies/ai-transport-storage-eu/index.html': ('C28', 'A82'),
}


SUPPORT_ACCURACY_GUIDE = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/support-target-v1.0.0/examples/target/README.md'
QUEUE_COMPARISON_GUIDE = 'https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/review-queues-v1.0.0/examples/disagreement/README.md'


REVIEW_LIST_SOURCES = (
    BASE + 'tools/ai-pilot-checklist/#human-review',
    'https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/handoff-audit-v1.0.0/examples/handoffs/README.md',
)


ORDER_REVIEW_SOURCES = (
    BASE + 'studies/ai-time-savings/#review-time',
    'https://github.com/ahmadreza-smdi/ai-decision-check/releases/download/approval-workload-v1.0.0/citation.ris',
)


TOOL_RATE_SOURCES = (BASE + 'tools/ai-tool-error-rate/#example', BASE + 'studies/ai-time-savings/#tool-errors')


ORDER_AUDIT_SOURCES = (
    'https://github.com/ahmadreza-smdi/ai-workflow-cost/blob/retry-reconciliation-v1.0.0/examples/retry-reconciliation/README.md',
    'https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/retry-reconciliation-v1.0.0/observations.csv',
    'https://github.com/ahmadreza-smdi/ai-workflow-cost/releases/download/retry-reconciliation-v1.0.0/Samadi-Retry-Reconciliation-1.0.zip',
)


DISTINCT_SOURCES = (
    BASE + 'studies/ai-retry-cost/#verified',
    BASE + 'tools/ai-pilot-checklist/Samadi-Distinct-Requests-1.0.zip',
)


def passage_link(match, path):
    route = path.removesuffix('index.html')
    if route == 'tools/ai-pilot-checklist/' and any(
            match.group(0) == f'[{match.group(1)}]({url})' for url in DISTINCT_SOURCES):
        return match.group(0)
    if route in ('studies/ai-retry-cost/', 'press.html') and any(
            match.group(0) == f'[{match.group(1)}]({url})' for url in ORDER_AUDIT_SOURCES):
        return match.group(0)
    if route in REVIEW_STUDIES and any(match.group(0) == f'[{match.group(1)}]({url})'
                                       for url in review_sources(route)):
        return match.group(0)
    # Keep the evidence links beside each workload example in the press kit.
    if path == 'press.html' and any(match.group(0) == f'[{match.group(1)}]({url})'
                                    for url in REVIEW_LIST_SOURCES + ORDER_REVIEW_SOURCES + TOOL_RATE_SOURCES
                                    + (SUPPORT_ACCURACY_GUIDE, QUEUE_COMPARISON_GUIDE)):
        return match.group(0)
    # Local pages already appear in the catalogue. Keep the specific external
    # files that allow a reader to check the fictional trial in this passage.
    if path in VENDOR_FILES:
        ids = VENDOR_FILES[path]
        targets = {VENDOR_GUIDE + 'en/' + code + '.txt' for code in ids}
        targets.add(VENDOR_GUIDE + 'README.md')
        if any(match.group(0) == '[' + match.group(1) + '](' + url + ')' for url in targets):
            return match.group(0)
    return match.group(1)


def catalogue(pages, curated):
    groups = {name: [] for name in GROUPS}
    by_media = film_destinations(pages) if curated else {}
    featured = BUSINESS_PATHS + CORE_PATHS
    chosen = {BASE + path for path in featured}
    missing = chosen - pages.keys()
    if missing:
        raise ValueError('Missing curated destinations: ' + ', '.join(sorted(missing)))
    if curated:
        chosen.update(recent_companions(pages))
        chosen.update(url for url in pages if url.startswith(BASE + "watch/weekly-"))
    priority = {BASE + path: i for i, path in enumerate(dict.fromkeys(featured))}
    ordered = sorted(pages, key=lambda url: priority.get(url, len(priority)))
    for url in ordered:
        text = pages[url]
        name = section(url)
        if name and (not curated or url in chosen):
            label = {BASE: 'Homepage', BASE + 'about.html': 'Biography'}.get(url) or title(text)
            film = None
            if curated and url.startswith(BASE + 'writing/'):
                film = companion_film(text, by_media)
            item = entry(label, url, meta(text, 'description'), film)
            groups[name].append(item + source_details(url, text, full=not curated))
    bio = Document(pages[BASE+'about.html'])
    identity = next(e.text() for e in bio.tags('p') if e.get('class') == 'lead')
    lines = ['# Ahmadreza Samadi', '', f'> {SUMMARY}', '', identity, '']
    for name, items in groups.items():
        if items:
            lines += [f'## {name}', '', *items, '']
    if not curated:
        resources = public_resources(pages[BASE+'about.html'])
        if resources:
            lines += ['## Public code and data', '', *[entry(label, url, copy) for label, url, copy in resources], '']
    lines += ['## Official profiles', '']
    profile_nodes = [a for a in bio.tags('a') if 'me' in a.get('rel').split()
                     and a.get('href').startswith('https://')
                     and a.within(lambda e: e.get('id') == 'official-profiles')]
    for label, url, _ in PROFILES:
        anchor = next((a for a in profile_nodes if a.get('href').rstrip('/') == url.rstrip('/')), None)
        if anchor:
            lines += [f'* [{anchor.text()}]({url})']
    lines += ['', '## Page and Markdown directory', '']
    linked = set(re.findall(r'\]\((https://a-samadi\.com/[^)]*)\)', '\n'.join(lines)))
    for path in sorted(PAGES):
        doc = Document(pages[public_url(path)])
        original = path[3:] if path.startswith(('fa/','ar/')) else path
        original_doc = Document(pages[public_url(original)]) if public_url(original) in pages else doc
        label = original_doc.tags('h1')[0].text() or original_doc.tags('title')[0].text()
        # The Persian Now page still has its own general heading.
        if path == 'fa/now.html' and doc.tags('h1')[0].text() == 'این روزها':
            label = 'What I’m working on'
        if path.startswith(('fa/', 'ar/')):
            label += ' ('+('Persian' if path.startswith('fa/') else 'Arabic')+')'
        canonical = public_url(path)
        if canonical in linked:
            lines.append(f'* [{label} · Markdown]({BASE}{mirror_path(path)})')
        else:
            lines.append(f'* [{label}]({canonical}) · [Markdown]({BASE}{mirror_path(path)})')
    if curated:
        lines += ['', '## Optional', '', f'* [Full site catalogue]({BASE}llms-full.txt)', '']
    else:
        lines += ['', '## Published passages', '']
        for path in HEAD_LINKS:
            if path.startswith(('fa/','ar/')):
                continue
            # Keep the English catalogue English. Locale mirrors are linked above.
            excerpt = markdown(pages[public_url(path)], path, metadata=False)
            # Preserve external case evidence alongside its claim.
            excerpt = re.sub(r'\[([^\]]+)\]\((?:[^()]+|\([^()]*\))*\)', lambda m: passage_link(m, path), excerpt)
            lines += [excerpt.replace('\n- ', '\n• ').strip(), '']
    return '\n'.join(lines)


def build():
    pages = dict(entries())
    return {'llms.txt': catalogue(pages, curated=True), 'llms-full.txt': catalogue(pages, curated=False)}


def main():
    outputs = build()
    if '--check' in sys.argv:
        stale = [name for name, content in outputs.items()
                 if not (ROOT / name).is_file() or (ROOT / name).read_text() != content]
        if stale:
            print('MISSING or out of date: ' + ', '.join(stale) + ' (run python3 scripts/build_llms.py)')
            sys.exit(1)
        print('PASS llms.txt and llms-full.txt: current; all descriptions contain 10–30 words')
        return
    for name, content in outputs.items():
        (ROOT / name).write_text(content)
        print(f'Wrote {name} ({len(content):,} characters)')


if __name__ == '__main__':
    main()
