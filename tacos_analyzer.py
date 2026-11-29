#!/usr/bin/env python3
"""Local, read-only TACOS analysis for a normalized marketplace CSV export."""
from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

REQUIRED = {"date", "marketplace", "sku", "total_sales", "ad_spend"}
OPTIONAL = {"ad_attributed_sales"}
ZERO = Decimal("0")


class InputError(ValueError):
    """Raised when the CSV cannot be safely interpreted."""


def amount(value: str, *, field: str, line: int) -> Decimal:
    try:
        result = Decimal(value.strip())
    except (InvalidOperation, AttributeError):
        raise InputError(f"line {line}: {field} must be a number using a dot decimal")
    if not result.is_finite() or result < ZERO:
        raise InputError(f"line {line}: {field} must be finite and non-negative")
    return result


def analyze(path: Path, target: Decimal = Decimal("0.075")) -> list[dict[str, object]]:
    if not target.is_finite() or target < ZERO:
        raise InputError("target must be finite and non-negative")
    try:
        handle = path.open("r", encoding="utf-8-sig", newline="")
    except OSError as exc:
        raise InputError(f"cannot open input: {exc}") from exc

    groups: dict[tuple[str, str], dict[str, Decimal | int]] = defaultdict(
        lambda: {"total_sales": ZERO, "ad_spend": ZERO, "ad_attributed_sales": ZERO, "rows": 0}
    )
    with handle:
        reader = csv.DictReader(handle)
        headers = {h.strip() for h in (reader.fieldnames or []) if h}
        missing = REQUIRED - headers
        if missing:
            raise InputError("missing required column(s): " + ", ".join(sorted(missing)))
        if len(headers) != len(reader.fieldnames or []):
            raise InputError("CSV has blank or duplicate column names")
        has_attribution = "ad_attributed_sales" in headers
        for line, row in enumerate(reader, start=2):
            if None in row:
                raise InputError(f"line {line}: extra value(s) beyond the header")
            normalized = {(key or "").strip(): (value or "").strip() for key, value in row.items()}
            try:
                day = date.fromisoformat(normalized["date"])
            except (ValueError, TypeError):
                raise InputError(f"line {line}: date must use YYYY-MM-DD")
            marketplace = normalized["marketplace"]
            sku = normalized["sku"]
            if not marketplace or not sku:
                raise InputError(f"line {line}: marketplace and sku cannot be blank")
            total_sales = amount(normalized["total_sales"], field="total_sales", line=line)
            ad_spend = amount(normalized["ad_spend"], field="ad_spend", line=line)
            # Missing attribution is unknown, not zero. Refuse incomplete columns
            # so that the resulting ACOS cannot misrepresent partial data.
            attributed = amount(normalized.get("ad_attributed_sales", ""), field="ad_attributed_sales", line=line) if has_attribution else ZERO
            key = (day.strftime("%Y-%m"), marketplace)
            groups[key]["total_sales"] += total_sales  # type: ignore[operator]
            groups[key]["ad_spend"] += ad_spend  # type: ignore[operator]
            groups[key]["ad_attributed_sales"] += attributed  # type: ignore[operator]
            groups[key]["rows"] += 1  # type: ignore[operator]

    if not groups:
        raise InputError("CSV contains no data rows")

    results = []
    for (month, marketplace), values in sorted(groups.items()):
        sales = values["total_sales"]
        spend = values["ad_spend"]
        attributed = values["ad_attributed_sales"]
        assert isinstance(sales, Decimal) and isinstance(spend, Decimal) and isinstance(attributed, Decimal)
        tacos = spend / sales if sales else None
        acos = spend / attributed if attributed else None
        results.append({
            "month": month,
            "marketplace": marketplace,
            "rows": values["rows"],
            "total_sales": sales,
            "ad_spend": spend,
            "tacos": tacos,
            "target": target,
            "status": "NO SALES" if tacos is None else ("ON TARGET" if tacos <= target else "ABOVE TARGET"),
            "ad_attributed_sales": attributed if "ad_attributed_sales" in headers else None,
            "acos": acos if "ad_attributed_sales" in headers else None,
        })
    return results


def render(results: list[dict[str, object]]) -> str:
    lines = ["Month     Marketplace       Rows    Total sales    Ad spend    TACOS     Target    Status"]
    for r in results:
        tacos = "n/a" if r["tacos"] is None else f"{r['tacos']:.2%}"
        lines.append(f"{r['month']:<9} {r['marketplace']:<17} {r['rows']:>4} {r['total_sales']:>14,.2f} {r['ad_spend']:>11,.2f} {tacos:>8} {r['target']:>9.2%}  {r['status']}")
        if r["ad_attributed_sales"] is not None:
            acos = "n/a" if r["acos"] is None else f"{r['acos']:.2%}"
            lines.append(f"           Ad-attributed sales: {r['ad_attributed_sales']:,.2f} | ACOS (diagnostic only): {acos}")
    lines.append("\nTACOS = ad spend / total sales. ACOS uses platform-attributed ad sales and is not TACOS.")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path, help="normalized CSV export; this tool only reads it")
    parser.add_argument("--target", default="7.5%", help="TACOS target, e.g. 7.5%% (default) or 0.075")
    args = parser.parse_args()
    raw = args.target.strip()
    try:
        target = Decimal(raw[:-1]) / Decimal(100) if raw.endswith("%") else Decimal(raw)
        print(render(analyze(args.csv_file, target)))
    except (InputError, InvalidOperation) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
