# How to pitch the Tesla Supply DataMart

## The one-liner
"I built a mini version of the Inventory & Business DataMart from Tesla's public filings: it reconciles 94 of 94
quarterly totals to source, survives Tesla's own reporting-schema changes, and traces every number back to its filing."

## Format: a 45-second screen recording (not a motion-graphics video)
A designer's proof of work is a slick video. A data engineer's is watching a pipeline prove its own numbers.
Record with QuickTime (File > New Screen Recording), browser at 110% zoom, no music needed, optional voiceover.

| Time | Screen | Say (or caption) |
|---|---|---|
| 0-5s | Dashboard top: KPI tiles | "Tesla built 50,000 more cars than it delivered in Q1 2026. Here's the DataMart behind that number." |
| 5-15s | Terminal: `python3 run.py build` scrolling, ends "PASS=23" | "dbt models on public SEC data, 23 tests on every run." |
| 15-25s | Terminal: `python3 run.py check` → "94 of 94 match source" | "Every quarterly total reconciles to what Tesla published." |
| 25-35s | Dashboard: Data quality section, restatements + exceptions | "It tracks 55 restated figures, and it caught 5 quarters where segments don't add to the total. It explains them instead of hiding them." |
| 35-45s | Code: `int_figures_segment_mapped.sql` CASE block | "When Tesla renamed 'Model S/X' to 'Other Models', the trend didn't break. That's the job." |

## Where to send it (in this order)
1. **Ian DeSmit (Tesla recruiter for Data Analyst, Residential Energy 292862), in the Jan 4 follow-up email.** Follow up on HIS role only; the DataMart is proof of SQL and reconciliation skill. Keep it short:
   > Hi Ian, hope you had a good break. Following up on the Data Analyst, Residential Energy role (292862) after my AI screen.
   > Over the holidays I built a small project on Tesla's public production and delivery data: SQL models that reconcile
   > every quarterly total to the filings and flag data-quality gaps, with a live dashboard: https://tesla-datamart.streamlit.app/ .
   > Happy to walk through it, and I'd love to hear about next steps whenever you have an update.
   - Ask about the Data Engineer (Inventory & Business DataMart, 293296) role only if he replies warmly, e.g.
     "I also applied to the Inventory DataMart DE role. If you know who recruits for it, I'd be grateful for a pointer."
2. **LinkedIn post** (Tesla recruiters and data people live there). Draft:
   > Over the break I built a mini Inventory & Business DataMart on Tesla's public production and delivery data.
   > What it does: 94 of 94 quarterly totals reconcile to source on every run; it survived Tesla renaming
   > "Model S/X" to "Other Models" without breaking a trend; it traces each number back to the SEC filing it came from.
   > The fun part: it caught 5 quarters where segment deliveries don't add up to the total (Tesla rounded the segments
   > and only restated the total). dbt + DuckDB + Airflow, 23 tests per run. Demo below, repo in comments.
   > #DataEngineering #dbt #Tesla
3. **X**, same video, shorter text, tag @Tesla once. Don't tag executives.

## Rules
- Public data only; say "proxy" for inventory metrics; no Tesla logo in the video thumbnail; "independent project" in the README.
- Don't claim it's how Tesla does it internally. Say "how I'd approach it".
- Post after you've pushed the repo to your GitHub (public), so the link works.
