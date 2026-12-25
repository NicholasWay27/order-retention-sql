# When can I report January’s repeat-order rate?

On January 31, 460 of 3,704 customers had returned. By March 1, that count was 897. **The repeat rate for the same simulated cohort rose from 12.42% to 24.22%** as customers had time to complete their 30-day windows.

I’d show the number of eligible customers alongside a provisional rate, then publish a final cohort rate when everyone has had 30 days. Only 120 customers qualified at month-end. Even their 15.83% rate tells us little about customers who joined later in January.

![Observed repeat rate rises from 12.42% to 24.22% as the share eligible for 30 days of follow-up rises from 3.2% to 100%.](comparison.svg)

| Report date | Customers with 30 days | Observed returns / 3,704 | Rate among eligible customers |
|---|---:|---:|---:|
| Jan 31 | 120 | 12.42% | 15.83% |
| Feb 15 | 2,021 | 21.41% | 23.11% |
| Mar 1 | 3,704 | 24.22% | 24.22% |

## Three choices behind the metric

1. **Count shopping days.** Multiple receipts on one date count as a single visit. This turns 100,000 orders into 99,571 customer-days across 14,988 simulated customers.
2. **Start the clock at the first observed visit.** A return on days 1–30 counts once. I kept customers with no return in the denominator once their window closed. The file runs from January 1, 2024 through December 30, 2025. Earlier purchases are unknown and the last calendar month is incomplete.
3. **Replay each reporting date.** I hid later visits at each cutoff and compared returns observed so far across the full cohort with returns among customers who had all 30 days. This isolates how waiting changes what the dashboard can see. The 437 extra returns provide no evidence about a campaign.

[retention.sql](retention.sql) builds the visit history with window functions and the reporting dates with a recursive query. It also tests 7- and 60-day definitions. Quarterly rates use pooled counts so larger cohorts carry their share of the weight.

## Run the replay

Python 3.12.4 with SQLite 3.45.3, standard library only. From a fresh virtual environment run `python run.py` to retrieve the public ZIP and generate [results.json](results.json) and the figure. For an offline build use `python run.py --zip PATH` with the version 1 ZIP. Run `python -m unittest -v` for offline checks including date boundaries, duplicate receipts and future orders.

The [Python loader](run.py) checks the source fingerprint and creates an in-memory SQLite database keyed by receipt, with an index on customer and date. Start with the `replay` view to trace January’s two denominators.

## Why I built it

After revisiting my Penn State STAT 508 [classification project](https://github.com/NicholasWay27/customer-satisfaction-ml), I used the same simulation to explore a separate reporting problem. I developed the SQL replay with AI assistance.

The data come from [Starbucks Customer Ordering Patterns, version 1](https://www.kaggle.com/datasets/likithagedipudi/starbucks-customer-ordering-patterns/versions/1), likithagedipudi, listed as CC0. All records are simulated. Only summaries are included.
