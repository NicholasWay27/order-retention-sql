-- SQLite 3.45.3. Input grain is one row per order.
-- Collapse duplicates in the unit of analysis, not in the source data.
CREATE VIEW customer_days AS
SELECT customer, ordered_on, COUNT(*) AS orders
FROM orders GROUP BY customer, ordered_on;

-- LEAD is evaluated before filtering so same-day baskets cannot count as a return.
CREATE VIEW journeys AS
WITH days AS (
    SELECT customer, ordered_on, orders,
           ROW_NUMBER() OVER w AS visit,
           LEAD(ordered_on) OVER w AS next_day
    FROM customer_days
    WINDOW w AS (PARTITION BY customer ORDER BY ordered_on)
)
SELECT customer, ordered_on AS first_seen, orders AS first_day_orders,
       next_day AS returned_on, substr(ordered_on, 1, 7) AS cohort
FROM days WHERE visit = 1;

-- Compare the same customers at several horizons, including those without returns.
CREATE VIEW follow_up AS
WITH horizons(days) AS (VALUES (7), (30), (60)),
     cutoff AS (SELECT MAX(ordered_on) AS last_day FROM orders)
SELECT j.*, h.days,
       date(first_seen, '+' || h.days || ' days') <= last_day AS mature,
       COALESCE(returned_on <= date(first_seen, '+' || h.days || ' days'), 0) AS repeat
FROM journeys AS j CROSS JOIN horizons AS h CROSS JOIN cutoff;

CREATE VIEW monthly AS
SELECT cohort, days, COUNT(*) AS starters,
       SUM(mature) AS eligible,
       SUM(repeat) AS observed_returns,
       SUM(mature * repeat) AS eligible_returns,
       ROUND(100.0 * AVG(repeat), 2) AS naive_pct,
       ROUND(100.0 * SUM(mature * repeat) / NULLIF(SUM(mature), 0), 2) AS eligible_pct,
       CASE WHEN MIN(mature) = 1 THEN ROUND(100.0 * AVG(repeat), 2) END AS complete_pct
FROM follow_up GROUP BY cohort, days;

-- Compare quarter groups without averaging month percentages.
CREATE VIEW quarterly AS
SELECT substr(cohort, 1, 4) || '-Q' ||
       (1 + (CAST(substr(cohort, 6) AS INTEGER) - 1) / 3) AS quarter,
       days, SUM(starters) AS starters, SUM(eligible) AS eligible,
       SUM(eligible_returns) AS eligible_returns,
       ROUND(100.0 * SUM(observed_returns) / SUM(starters), 2) AS naive_pct,
       ROUND(100.0 * SUM(eligible_returns) / NULLIF(SUM(eligible), 0), 2) AS eligible_pct
FROM monthly GROUP BY 1, days;

-- Replay January's report on several as-of dates. The cohort stays fixed.
-- A future return is only visible if it has happened by the reporting date.
CREATE VIEW replay AS
WITH RECURSIVE snapshots(as_of) AS (
    SELECT '2024-01-31'
    UNION ALL
    SELECT date(as_of, '+1 day') FROM snapshots WHERE as_of < '2024-03-01'
), states AS (
    SELECT as_of, first_seen,
           date(first_seen, '+30 days') <= as_of AS mature,
           COALESCE(returned_on <= MIN(as_of, date(first_seen, '+30 days')), 0) AS seen
    FROM journeys CROSS JOIN snapshots
    WHERE cohort = '2024-01' AND as_of <= (SELECT MAX(ordered_on) FROM orders)
)
SELECT as_of, COUNT(*) AS starters, SUM(mature) AS eligible,
       SUM(seen) AS observed, SUM(seen * mature) AS eligible_returns,
       ROUND(100.0 * AVG(seen), 2) AS naive_pct,
       ROUND(100.0 * SUM(seen * mature) / NULLIF(SUM(mature), 0), 2) AS eligible_pct
FROM states GROUP BY as_of;
