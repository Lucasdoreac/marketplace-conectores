# Local marketplace TACOS starter

A small, read-only Python CSV analyzer for Amazon/Mercado Livre marketplace exports. It makes no network calls, does not access accounts, and does not contain credentials or client data. It does **not** integrate with either marketplace API.

## Run locally

Requires Python 3.10+; standard library only.

```sh
python3 tacos_analyzer.py sample.csv
python3 tacos_analyzer.py your_normalized_export.csv --target 7.5%
```

The included `sample.csv` is entirely fictitious. Its values are currency-neutral illustrative amounts (not actual marketplace results). Run from this directory, or supply a path to a CSV.

## CSV format

Required headers: `date,marketplace,sku,total_sales,ad_spend`

Optional: `ad_attributed_sales`. If included, every row must contain a number; omit the whole column if attribution is unavailable. Never substitute zero for unknown values.

- One row per marketplace/SKU/day (multiple rows are summed).
- Dates must be ISO `YYYY-MM-DD`; numbers must use dot decimals, with no thousands separators.
- Amounts in a CSV must all use the same currency and scale. Currency is not inferred or converted; label/confirm it outside this report before comparing marketplaces.
- `total_sales` must be each SKU's total marketplace sales counted once, including ad-driven and organic sales. Do not add `ad_attributed_sales` to it.
- Map columns manually from your export. Do not assume different sellers' reports or marketplace exports define “sales” identically.

## Metrics

- **TACOS** = ad spend ÷ total sales. Aggregated per calendar month and marketplace. If sales are zero, reports `n/a` and `NO SALES`.
- **Target** defaults to 7.5%; `ON TARGET` means TACOS is at or below it, not that the advertising is profitable.
- If provided, **ACOS** = ad spend ÷ platform-attributed ad sales, shown only as a diagnostic. Attribution windows, returns, taxes, cancellations, and reporting definitions can differ; attributed sales can overlap with marketplace total sales and must not be summed or treated as independently verified revenue.

The report is descriptive, not a bid/budget recommendation. Check export currency, time zone/date boundaries, sales definition, attribution window, refunds/returns, and fees before acting. A blended monthly result can hide product-level differences.

## Safety and limits

The program opens the supplied CSV in read-only mode and prints a summary; it writes no files, makes no API calls, and has no credentials or external dependencies. Use a copy with personal/customer data removed. It does not authenticate, sync, publish, change campaigns, or manage listings. This is a safe initial analysis scaffold, not a verified connector for Amazon or Mercado Livre.

## Tests

```sh
python3 -m unittest -v
```
