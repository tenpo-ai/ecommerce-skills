#!/usr/bin/env python3
"""Rank products or variants by reorder urgency from a stock-and-sales CSV.

Advice only: this script reads a file and prints numbers. It never places
orders or contacts anyone. Standard library only, Python 3.8+.

Usage:
  python3 reorder.py inventory.csv [--late-days 7] [--out ranked.csv] [--json]

Exit codes: 0 ok, 2 input problem (message on stderr says what to fix).
"""
import argparse
import csv
import io
import json
import math
import re
import sys

# Defaults the owner can override per row (columns) or per run (flags).
DEFAULT_SALES_DAYS = 30    # sales window the units_sold column covers
DEFAULT_BUFFER_DAYS = 3    # safety stock, in days of sales
DEFAULT_ORDER_DAYS = 45    # days of sales one order should cover once it lands
DEFAULT_SOON_DAYS = 7      # flag items that reach their reorder point within a week
LOW_CONFIDENCE_UNITS = 5   # fewer sales than this in the window: the rate is mostly noise
DEFAULT_TABLE_LIMIT = 40   # keep the printed table readable; --out has every row

STATUS_ORDER = ["ORDER NOW", "SOON", "NEED LEAD TIME", "OK", "NO SALES"]

# Accepted header names, compared after lowercasing and removing everything
# that is not a letter or digit ("Available (not editable)" -> "availablenoteditable").
# Earlier aliases win when a file has several (Available beats On hand, because
# On hand still includes units committed to unfulfilled orders).
ALIASES = {
    "sku": ["sku", "variantsku", "productvariantsku"],
    "name": ["name", "item", "product", "productname", "producttitle", "title"],
    "on_hand": ["onhand", "available", "availablenoteditable", "availablequantity",
                "onhandcurrent", "stock", "instock", "inventoryquantity",
                "variantinventoryqty", "endingquantity", "quantityonhand", "qty"],
    "units_sold": ["unitssold", "soldlast30", "unitssoldlast30", "sold", "netquantity",
                   "quantitysold", "netitemssold"],
    "sales_days": ["salesdays", "salesperioddays", "perioddays"],
    "lead_days": ["leaddays", "leadtime", "leadtimedays", "supplierleaddays"],
    "buffer_days": ["bufferdays", "safetydays", "safetystockdays"],
    "on_order": ["onorder", "incoming", "incomingnoteditable", "inbound", "openpo"],
    "unit_margin": ["unitmargin", "marginperunit", "profitperunit", "grossprofitperunit"],
    "order_days": ["orderdays", "ordercoverdays", "coverdays"],
}
REQUIRED = ["on_hand", "units_sold"]


class InputError(Exception):
    """A problem with the input file that the user has to fix."""


def norm(header):
    return re.sub(r"[^a-z0-9]", "", (header or "").strip().lower())


# ---------------------------------------------------------------- reading

def read_text(path):
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError as e:
        raise InputError(f"Cannot open {path}: {e.strerror}")
    # ponytail: whole file in memory; fine for Shopify-sized exports (hundreds of MB would need streaming)
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    for enc in ("utf-8-sig", "cp1252"):   # cp1252: Excel on Windows
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return raw.decode("latin-1")


def read_table(path):
    """Return (raw_headers, rows, decimal_comma). Rows are dicts keyed by norm(header)
    plus '_line' (1-based file line of the record). Blank rows are skipped."""
    text = read_text(path)
    first = next((ln for ln in text.splitlines() if ln.strip()), "")
    if not first:
        raise InputError(f"{path} is empty.")
    delim = max([",", ";", "\t", "|"], key=first.count)
    if first.count(delim) == 0:
        delim = ","
    csv.field_size_limit(2**31 - 1)
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=delim)
    headers, keys, rows = None, None, []
    for rec in reader:
        if not any(c.strip() for c in rec):
            continue
        if headers is None:
            headers = [h.strip() for h in rec]
            keys = [norm(h) for h in headers]
            continue
        row = {"_line": reader.line_num}
        for k, v in zip(keys, rec):
            if k and k not in row:          # first of duplicate headers wins
                row[k] = v
        rows.append(row)
    if headers is None:
        raise InputError(f"{path} has no header row.")
    # A semicolon-delimited file almost always comes from a decimal-comma locale.
    return headers, rows, delim == ";"


def resolve_columns(headers):
    present = {norm(h): h for h in headers}
    found = {}
    for field, names in ALIASES.items():
        for n in names:
            if n in present:
                found[field] = n
                break
    missing = [f for f in REQUIRED if f not in found]
    if "sku" not in found and "name" not in found:
        missing.insert(0, "sku (or name)")
    if missing:
        lines = [f"Missing required column(s): {', '.join(missing)}.",
                 f"Columns found: {', '.join(headers) or '(none)'}"]
        for f in missing:
            key = "sku" if f.startswith("sku") else f
            lines.append(f"  Accepted names for {key}: {', '.join(ALIASES[key])}")
        lines.append("Rename the columns or build the input with shopify_to_input.py.")
        raise InputError("\n".join(lines))
    return found


def parse_number(raw, decimal_comma=False):
    """Parse '1,234', '$12.50', '(5)', '1.234,5', '−3', '12 units'. Returns None if blank.
    Raises ValueError with a reason on anything else."""
    s = (raw or "").strip()
    if s == "" or s.lower() in ("-", "n/a", "na", "none", "null"):
        return None
    if s.endswith("%"):
        raise ValueError("looks like a percentage; give an amount per unit")
    neg = s.startswith("(") and s.endswith(")")
    s = s.strip("()").replace("−", "-")
    s = re.sub(r"[^\d,.\-]", "", s)          # currency symbols, spaces, NBSP, apostrophes
    if s.count("-") > 1 or ("-" in s and not s.startswith("-")) or not re.search(r"\d", s):
        raise ValueError("not a number")
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        if re.fullmatch(r"-?\d{1,3}(,\d{3})+", s) and not decimal_comma:
            s = s.replace(",", "")
        else:
            s = s.replace(",", ".")
    elif decimal_comma and re.fullmatch(r"-?\d{1,3}(\.\d{3})+", s):
        s = s.replace(".", "")
    v = float(s)
    if math.isnan(v) or math.isinf(v):
        raise ValueError("not a number")
    return -v if neg else v


# ---------------------------------------------------------------- maths

def analyse(item, opts):
    """Pure calculation for one item. `item` holds parsed numbers (None = blank).
    See references/method.md for the formulas in words."""
    on_hand = item["on_hand"]
    sold = item["units_sold"]
    sales_days = item.get("sales_days") or opts["sales_days"]
    lead = item.get("lead_days")
    buffer_days = item.get("buffer_days")
    buffer_days = opts["buffer_days"] if buffer_days is None else buffer_days
    order_days = item.get("order_days") or opts["order_days"]
    on_order = item.get("on_order") or 0.0
    margin = item.get("unit_margin")
    late = opts["late_days"]
    notes = []

    if sold < 0:
        notes.append("net sales negative (returns exceeded sales); treated as 0")
        sold = 0.0
    daily = sold / sales_days
    position = on_hand + on_order                 # stock plus inbound, minus units owed
    if on_hand < 0:
        notes.append(f"oversold: {(-on_hand):g} units owed to customers")

    out = dict(id=item["id"], name=item.get("name") or "", on_hand=on_hand,
               on_order=on_order, units_sold=sold, sales_days=sales_days,
               lead_days=lead, daily=daily, cover_days=None, cover_with_inbound=None,
               reorder_point=None, days_to_reorder=None, order_qty=0,
               short_on_time=None, short_late=None, margin=margin,
               profit_at_risk_late=None, status=None, notes=notes)

    if daily == 0:
        out["status"] = "NO SALES"
        notes.append("out of stock with no sales: demand unknown" if on_hand <= 0
                     else f"no sales in {sales_days:g} days: possible slow or dead stock")
        return out

    out["cover_days"] = max(on_hand, 0) / daily
    out["cover_with_inbound"] = max(position, 0) / daily
    if sold < LOW_CONFIDENCE_UNITS:
        notes.append(f"low confidence: under {LOW_CONFIDENCE_UNITS} sold")
    if on_hand <= 0:
        notes.append("sales may be understated if it was out of stock during the window")

    if lead is None:
        out["status"] = "NEED LEAD TIME"
        return out

    rop = daily * (lead + buffer_days)
    days_to_rop = (position - rop) / daily
    out["reorder_point"] = math.ceil(rop - 1e-9)
    out["days_to_reorder"] = days_to_rop
    if days_to_rop <= 0:
        out["status"] = "ORDER NOW"
    elif days_to_rop <= opts["soon_days"]:
        out["status"] = "SOON"
    else:
        out["status"] = "OK"

    if out["status"] in ("ORDER NOW", "SOON"):
        # Ordering today: stock lands after `lead` days. Bring the position up so that,
        # on landing, buffer_days + order_days of sales remain.
        target = daily * (lead + buffer_days + order_days)
        out["order_qty"] = max(0, math.ceil(target - position - 1e-9))

    # Sales missed before an order placed today lands (on time, and `late` days late).
    # Units already owed (negative on_hand) are not counted as lost sales.
    stock_for_new_demand = max(position, 0)
    out["short_on_time"] = max(0.0, daily * lead - stock_for_new_demand)
    out["short_late"] = max(0.0, daily * (lead + late) - stock_for_new_demand)
    if margin is not None:
        out["profit_at_risk_late"] = (out["short_late"] - out["short_on_time"]) * margin
    return out


def rank(results):
    def key(r):
        cover = r["cover_with_inbound"]
        return (STATUS_ORDER.index(r["status"]), math.inf if cover is None else cover, r["id"])
    return sorted(results, key=key)


# ---------------------------------------------------------------- input -> items

def load_items(path):
    headers, rows, decimal_comma = read_table(path)
    cols = resolve_columns(headers)
    items, skipped, seen = [], [], {}
    for row in rows:
        line = row["_line"]
        sku = row.get(cols.get("sku"), "").strip() if "sku" in cols else ""
        name = row.get(cols.get("name"), "").strip() if "name" in cols else ""
        ident = sku or name
        if not ident:
            skipped.append(dict(line=line, id="", reason="no SKU or name"))
            continue
        item, errors = {"id": ident, "name": name if sku else ""}, []
        for field in ALIASES:
            if field in ("sku", "name") or field not in cols:
                continue
            raw = row.get(cols[field], "")
            try:
                item[field] = parse_number(raw, decimal_comma)
            except ValueError as e:
                errors.append(f"{field}={raw!r} {e}")
        for field in REQUIRED:
            if field in item and item[field] is None:
                errors.append(f"{field} is blank")
        for field in ("sales_days", "order_days"):
            if item.get(field) is not None and item[field] <= 0:
                errors.append(f"{field} must be above 0")
        for field in ("lead_days", "buffer_days", "on_order"):
            if item.get(field) is not None and item[field] < 0:
                errors.append(f"{field} cannot be negative")
        if errors:
            skipped.append(dict(line=line, id=ident, reason="; ".join(errors)))
            continue
        key = ident.casefold()
        if key in seen:
            raise InputError(
                f"Duplicate item {ident!r} on lines {seen[key]} and {line}. Each SKU must appear "
                "once. If the rows are separate locations, add them up first (shopify_to_input.py "
                "does this); if they are different variants, give each its own SKU or name.")
        seen[key] = line
        items.append(item)
    if not items:
        raise InputError(f"No usable rows in {path}." +
                         (f" First problem: line {skipped[0]['line']}: {skipped[0]['reason']}"
                          if skipped else ""))
    return items, skipped, cols


# ---------------------------------------------------------------- output

def fmt(v, digits=1):
    if v is None:
        return "-"
    return f"{v:,.{digits}f}"


def print_table(ranked, limit, out=sys.stdout):
    cols = [("ITEM", 28, "<"), ("STATUS", 15, "<"), ("/DAY", 7, ">"), ("COVER d", 8, ">"),
            ("+INBOUND d", 11, ">"), ("REORDER AT", 11, ">"), ("REORDER IN d", 13, ">"),
            ("ORDER QTY", 10, ">")]
    head = "".join(f"{t:{a}{w}}" for t, w, a in cols) + "  NOTES"
    print(head, file=out)
    shown = ranked if not limit else ranked[:limit]
    for r in shown:
        reorder_in = ("now" if r["days_to_reorder"] is not None and r["days_to_reorder"] <= 0
                      else fmt(r["days_to_reorder"], 0))
        label = f"{r['id']} {r['name']}" if r["name"] else r["id"]
        cells = [label[:27], r["status"], fmt(r["daily"], 2), fmt(r["cover_days"]),
                 fmt(r["cover_with_inbound"]), fmt(r["reorder_point"], 0), reorder_in,
                 f"{r['order_qty']:,}" if r["order_qty"] else "-"]
        line = "".join(f"{c:{a}{w}}" for c, (_, w, a) in zip(cells, cols))
        print(line + "  " + "; ".join(r["notes"]), file=out)
    if limit and len(ranked) > limit:
        print(f"... {len(ranked) - limit} more rows not shown (use --limit 0 or --out).", file=out)


def summarise(ranked, skipped, opts):
    by = {s: [r for r in ranked if r["status"] == s] for s in STATUS_ORDER}
    lines = [f"Checked {len(ranked)} items: " + ", ".join(
        f"{len(by[s])} {s}" for s in STATUS_ORDER if by[s]) + "."]
    if by["ORDER NOW"]:
        top = by["ORDER NOW"][:10]
        lines.append("Order now (most urgent first): " + "; ".join(
            f"{r['id']} about {r['order_qty']:,} units ({fmt(r['cover_with_inbound'])} days of "
            f"stock incl. inbound)" for r in top) +
            (f"; and {len(by['ORDER NOW']) - 10} more" if len(by["ORDER NOW"]) > 10 else "") + ".")
    if by["SOON"]:
        lines.append("Reorder within " + f"{opts['soon_days']:g} days: " +
                     ", ".join(r["id"] for r in by["SOON"][:10]) + ".")
    if by["NEED LEAD TIME"]:
        lines.append(f"{len(by['NEED LEAD TIME'])} selling item(s) have no lead time, so no "
                     "reorder advice was given for them. Ask the owner for real delivery times.")
    known = [r for r in ranked if r["short_late"] is not None]
    if opts["late_days"] and known:
        extra = sum(r["short_late"] - r["short_on_time"] for r in known)
        risk = [r["profit_at_risk_late"] for r in known if r["profit_at_risk_late"] is not None]
        s = (f"If deliveries arrive {opts['late_days']:g} days late, about {extra:,.0f} more units "
             f"of sales could be missed than with on-time delivery")
        if risk:
            no_margin = len(known) - len(risk)
            s += f", roughly {sum(risk):,.2f} of gross profit (estimate"
            s += f"; {no_margin} item(s) had no margin)" if no_margin else ")"
        lines.append(s + ".")
    low = sum(1 for r in ranked if any(n.startswith("low confidence") for n in r["notes"]))
    if low:
        lines.append(f"{low} item(s) sold under {LOW_CONFIDENCE_UNITS} units, so their numbers are "
                     "low confidence.")
    if skipped:
        lines.append(f"{len(skipped)} row(s) were skipped because of bad or missing values "
                     "(listed below the table).")
    lines.append("All figures are estimates from past sales rates; promotions, seasons and "
                 "supplier changes are not included. Nothing has been ordered.")
    return "\n".join(lines)


OUT_FIELDS = ["rank", "id", "name", "status", "on_hand", "on_order", "units_sold", "sales_days",
              "daily", "cover_days", "cover_with_inbound", "lead_days", "reorder_point",
              "days_to_reorder", "order_qty", "short_on_time", "short_late", "margin",
              "profit_at_risk_late", "notes"]


def write_csv(ranked, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(OUT_FIELDS)
        for i, r in enumerate(ranked, 1):
            row = dict(r, rank=i, notes="; ".join(r["notes"]))
            w.writerow(["" if row[k] is None else
                        (round(row[k], 3) if isinstance(row[k], float) else row[k])
                        for k in OUT_FIELDS])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("csv", help="one row per product or variant; see SKILL.md for columns")
    ap.add_argument("--late-days", type=float, default=0.0,
                    help="test a supplier delay of this many days")
    ap.add_argument("--sales-days", type=float, default=DEFAULT_SALES_DAYS,
                    help=f"days the units_sold column covers (default {DEFAULT_SALES_DAYS})")
    ap.add_argument("--buffer-days", type=float, default=DEFAULT_BUFFER_DAYS,
                    help=f"safety stock in days of sales (default {DEFAULT_BUFFER_DAYS})")
    ap.add_argument("--order-days", type=float, default=DEFAULT_ORDER_DAYS,
                    help=f"days of sales one order should cover (default {DEFAULT_ORDER_DAYS})")
    ap.add_argument("--soon-days", type=float, default=DEFAULT_SOON_DAYS,
                    help=f"flag SOON within this many days (default {DEFAULT_SOON_DAYS})")
    ap.add_argument("--limit", type=int, default=DEFAULT_TABLE_LIMIT,
                    help=f"rows to print (default {DEFAULT_TABLE_LIMIT}, 0 = all)")
    ap.add_argument("--out", help="also write every ranked row to this CSV file")
    ap.add_argument("--json", action="store_true", help="print JSON instead of the table")
    a = ap.parse_args(argv)
    for name in ("late_days", "buffer_days"):
        if getattr(a, name) < 0:
            ap.error(f"--{name.replace('_', '-')} cannot be negative")
    for name in ("sales_days", "order_days"):
        if getattr(a, name) <= 0:
            ap.error(f"--{name.replace('_', '-')} must be above 0")
    opts = dict(late_days=a.late_days, sales_days=a.sales_days, buffer_days=a.buffer_days,
                order_days=a.order_days, soon_days=a.soon_days)
    try:
        items, skipped, cols = load_items(a.csv)
    except InputError as e:
        print(f"Input problem: {e}", file=sys.stderr)
        return 2
    ranked = rank([analyse(it, opts) for it in items])
    if "lead_days" not in cols:
        print("Note: no lead_days column, so only days of cover can be shown.", file=sys.stderr)
    if a.out:
        write_csv(ranked, a.out)
    summary = summarise(ranked, skipped, opts)
    if a.json:
        json.dump(dict(settings=opts, columns_used={k: v for k, v in cols.items()},
                       summary=summary, items=ranked, skipped=skipped), sys.stdout, indent=2)
        print()
        return 0
    print_table(ranked, a.limit)
    print("\n" + summary)
    if skipped:
        print("\nSkipped rows:")
        for s in skipped[:20]:
            print(f"  line {s['line']} {s['id']!r}: {s['reason']}")
        if len(skipped) > 20:
            print(f"  ... and {len(skipped) - 20} more")
    if a.out:
        print(f"\nWrote {len(ranked)} rows to {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
