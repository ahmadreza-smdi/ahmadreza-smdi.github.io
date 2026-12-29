# How many requests can the review team finish?

Ahmadreza Samadi · 29 December 2026 · [Online calculator](https://a-samadi.com/tools/ai-review-capacity/)

Open Review-en.html, Review-fa.html or Review-ar.html in a browser with JavaScript enabled. The files work offline. Select a model to replace the four batch counts, or edit the counts yourself. Set seconds per check, available team minutes per batch and hourly cost in one currency. Reset restores the first example. The example uses one minute per check, 180 minutes of capacity per period and 30 currency units per hour.

در مرورگر، فایل Review-fa.html را باز کنید. تعداد درخواست‌های چهار نوبت، ثانیه‌های هر بررسی، دقایق کاری تیم در هر نوبت و نرخ ساعتی را وارد کنید. برای بازگشت به مثال، دکمهٔ بازگشت را بزنید. زمان‌ها به دقیقه و ثانیه هستند.

افتح ملف Review-ar.html في المتصفح. أدخل عدد الطلبات لكل دفعة ومدة المراجعة بالثواني والدقائق المتاحة للفريق في كل فترة وسعر الساعة. زر الاستعادة يعيد المثال الأول. تظهر الأزمنة بالدقائق والثواني.

## Check the arithmetic

Each change request gets one check. For each of four fixed periods, multiply the count by the seconds per check. Subtract the time available in seconds. Sum only positive differences. When every request can move freely between periods, subtract the combined capacity from total work and take zero if the difference is negative. The second case assumes work is available in time and all deadlines are flexible. It is an optimistic lower bound. No arrival times are modelled.

The price covers all active review time, including the excess, at one flat hourly rate rounded once to hundredths. The rate is a whole number in the currency you choose. It excludes software, idle time and overtime premiums. Times use minutes and seconds, including durations longer than an hour. Separate runs of a model serve as hypothetical shifts. They are repeated trials, not chronological shifts. Times, costs and deadlines are illustrative assumptions chosen after inspecting the simulated data. No humans were timed.

## Data

[Archived retail workload](https://github.com/ahmadreza-smdi/ai-decision-check/releases/tag/approval-workload-v1.0.0) by Ahmadreza Samadi derives from [τ²-bench](https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/results/final). The 16 batches cover 114 simulated runs each. The same 114 tasks recur. Retries and requests on failed runs are included. A request does not establish approval or successful execution.

The summary.csv file is the original 60-row summary from the tagged release. The capacity.csv file contains 16 trial rows and default assumptions. With Python 3.10 or later, run `python3 capacity.py` from the extracted directory for a separate calculation in integer seconds and hundredths of the selected currency. Cite this calculator separately from the benchmark.
