# SQL Queries for ZIP Code Analysis

Raw SQL for each task. Column names (e.g. `zip_code`, `home_price`) may differ in your schema; the ORM in `zipcode_analysis.py` resolves columns by name patterns. Tables are in schema `public` unless noted.

---

## Task 1: Fetch Home Prices by ZIP Code

Retrieve all rows from `home_prices_tbl` for a given ZIP code.

```sql
SELECT *
FROM public.home_prices_tbl
WHERE zip_code = :zip_code;
```

---

## Task 2: Average Home Price per ZIP Code

Calculate and return the average home price per ZIP code.

```sql
SELECT zip_code,
       AVG(home_price) AS avg_home_price
FROM public.home_prices_tbl
GROUP BY zip_code;
```

---

## Task 3: Class for Home Prices

Same data as Task 1; application code converts each row into a `HomePrice` object (see `results_to_home_prices` in `zipcode_analysis.py`).

```sql
SELECT *
FROM public.home_prices_tbl
WHERE zip_code = :zip_code;
```

---

## Task 4: Compare Rent vs Home Prices

Join `home_prices_tbl` and `home_rents_tbl` by ZIP; return ZIP, average home price, average rent.

```sql
SELECT h.zip_code,
       AVG(h.home_price) AS average_home_price,
       AVG(r.rent) AS average_rent
FROM public.home_prices_tbl h
JOIN public.home_rents_tbl r ON h.zip_code = r.zip_code
GROUP BY h.zip_code;
```

---

## Task 5: San Francisco Home Price Filter

All records from `sf_home_prices_tbl` where home price is above a threshold.

```sql
SELECT *
FROM public.sf_home_prices_tbl
WHERE home_price > :threshold;
```

---

## Task 6: ZIP Code Demographics Aggregation

Join `zip_code_race_tbl` and `zip_code_incpov_tbl` for one ZIP; return demographic and income data as one row.

```sql
SELECT r.*, i.col2, i.col3, ...
FROM public.zip_code_race_tbl r
JOIN public.zip_code_incpov_tbl i ON r.zip_code = i.zip_code
WHERE r.zip_code = :zip_code;
```

*(In ORM we select all columns from both tables, omitting duplicate join key from the second table.)*

---

## Task 7: Employment vs Home Prices

Join `zip_code_employment_tbl` with `home_prices_tbl`; return employment rate and average home price per ZIP.

```sql
SELECT e.zip_code,
       e.employment_rate AS employment_rate,
       AVG(h.home_price) AS avg_home_price
FROM public.zip_code_employment_tbl e
JOIN public.home_prices_tbl h ON e.zip_code = h.zip_code
GROUP BY e.zip_code, e.employment_rate;
```

---

## Task 8: Mobility and Geography Analysis

Data from `zip_code_mobility_tbl` and `zip_code_geography_tbl` for a given ZIP; combined into one result object.

**Mobility:**
```sql
SELECT *
FROM public.zip_code_mobility_tbl
WHERE zip_code = :zip_code;
```

**Geography:**
```sql
SELECT *
FROM public.zip_code_geography_tbl
WHERE zip_code = :zip_code;
```

---

## Task 9: Forecast vs Actual Prices

Compare actual (avg from `home_prices_tbl`) with forecast (avg from `home_prices_forecast_tbl`); return ZIPs where percentage difference exceeds a given value.

```sql
WITH actual AS (
    SELECT zip_code,
           AVG(home_price) AS avg_actual
    FROM public.home_prices_tbl
    GROUP BY zip_code
),
forecast AS (
    SELECT zip_code,
           AVG(forecast_price) AS avg_forecast
    FROM public.home_prices_forecast_tbl
    GROUP BY zip_code
)
SELECT a.zip_code,
       a.avg_actual,
       f.avg_forecast,
       ABS(a.avg_actual - f.avg_forecast) / NULLIF(a.avg_actual, 0) * 100 AS pct_diff
FROM actual a
JOIN forecast f ON a.zip_code = f.zip_code
WHERE ABS(a.avg_actual - f.avg_forecast) / NULLIF(a.avg_actual, 0) * 100 > :percentage;
```

---

## Task 10: Repository Class for ZIP Code Analysis

### 10a: Retrieve all ZIP codes

```sql
SELECT DISTINCT zip_code
FROM public.home_prices_tbl
ORDER BY zip_code;
```

### 10b: Full ZIP code profile (prices, rent, employment, race, income)

Uses results from Task 2 (avg home price), Task 4 (rent), Task 7 (employment), and Task 6 (demographics) for the given ZIP; combined in application code.

### 10c: Summary statistics for a ZIP code

Uses Task 1 (all rows for ZIP), then application code computes count, min, max, and average of home price.

```sql
SELECT *
FROM public.home_prices_tbl
WHERE zip_code = :zip_code;
```

---

*The implementation in `zipcode_analysis.py` uses **pure SQLAlchemy ORM** (e.g. `select()`, `join()`, `func.avg()`, `subquery()`) so no raw SQL strings are executed; the above SQL documents the intended behavior.*
