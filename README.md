# When is a 30-day repeat rate ready to report?

A retail team needs a monthly repeat-order KPI. How much does the answer change if the dashboard closes on the last day of the acquisition month?

**Wait for the full window.** The January group had 460 visible returns at month-end and 897 by March 1. Reporting early understated its 30-day rate by **11.8 percentage points**. The extra 437 returns reflect more observation time for the same simulated customers.

![Observed repeat rate rises from 12.42% to 24.22% as the share eligible for 30 days of follow-up rises from 3.2% to 100%.](comparison.svg)

| Report date | Customers with 30 days | Observed returns / 3,704 | Rate among eligible customers |
|---|---:|---:|---:|
| Jan 31 | 120 | 12.42% | 15.83% |
| Feb 15 | 2,021 | 21.41% | 23.11% |
| Mar 1 | 3,704 | 24.22% | 24.22% |

I would publish the final monthly rate only when every member has full follow-up. While waiting, show the eligible count and label its rate provisional. Even the eligible subgroup changes each day. The columns answer different questions.

## Metric contract

- The first recorded purchase defines the cohort. Earlier activity is unknown. Records span January 1, 2024 to December 30, 2025. The December 2025 acquisition period is itself incomplete.
- One return means a second shopping date in days 1 through 30 inclusive, regardless of basket count. Collapsing 100,000 orders to 99,571 customer-days removes 429 extra same-day receipts from the visit count. All 14,988 customer histories remain.
- Customers without a later recorded order stay in the denominator once eligible. Seven- and 60-day windows are included as sensitivity checks. Quarters use counts, avoiding equal weighting of small and large cohorts.
- The replay masks future visits at each cutoff. This is a descriptive audit of a simulated population. It cannot estimate the effect of a retention campaign or an actual business trend.

## Rebuild and inspect

Python 3.12.4 with SQLite 3.45.3, standard library only. From a fresh virtual environment run `python run.py` to retrieve the public ZIP and generate [results.json](results.json) and the figure. For an offline build use `python run.py --zip PATH` with the version 1 ZIP. Run `python -m unittest -v` for offline checks including date boundaries, duplicate receipts and future orders.

[run.py](run.py) verifies the source fingerprint and loads three fields into an in-memory database. The primary key is receipt. The visit index is customer and date. [retention.sql](retention.sql) defines the daily grain, orders visits with window functions, expands follow-up horizons, aggregates calendar cohorts and replays January with a recursive date series. No external tables or server are needed.

## Origin

This new SQL study uses the same public simulation as the [classification case study](https://github.com/NicholasWay27/customer-satisfaction-ml) inspired by Penn State STAT 508. The question, SQL and replay were developed separately with AI assistance. This was not an assigned SQL project.

The data come from [Starbucks Customer Ordering Patterns, version 1](https://www.kaggle.com/datasets/likithagedipudi/starbucks-customer-ordering-patterns/versions/1), likithagedipudi, listed as CC0. All records are simulated. Only summaries are included.
