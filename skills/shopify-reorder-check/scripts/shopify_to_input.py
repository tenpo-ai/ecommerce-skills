#!/usr/bin/env python3
"""Build reorder.py's input CSV from Shopify admin exports.

Joins an inventory export (Products > Inventory > Export, either "All states"
or "Available" format, or a single-location products export) with a sales
export (Analytics > Reports: "Total sales by product variant" or "Inventory
sold daily by product"), plus an optional lead-times file the owner provides.

  python3 shopify_to_input.py --inventory inv.csv --sales sales.csv \\
      --sales-days 30 [--lead-times leads.csv | --lead-days 14] \\
      [--location "Main warehouse"] -o reorder-input.csv

Variants are matched by SKU, then by product title + variant (option values).
Locations are added together unless --location picks some. Lead times are
never guessed: rows without one are left blank and reorder.py reports them.
Standard library only. Exit 2 on an input problem.
"""
import argparse
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reorder import InputError, norm, parse_number, read_table  # noqa: E402

SKU_COLS = ["sku", "variantsku", "productvariantsku"]
TITLE_COLS = ["producttitle", "title", "product", "name"]
VARIANT_COLS = ["varianttitle", "productvarianttitle", "variant"]
OPTION_COLS = ["option1value", "option2value", "option3value"]
AVAILABLE_COLS = ["availablenoteditable", "available"]
INCOMING_COLS = ["incomingnoteditable", "incoming"]
SINGLE_LOCATION_QTY = ["inventoryquantity", "variantinventoryqty"]
SOLD_COLS = ["netquantity", "quantitysold", "netitemssold", "unitssold"]
# Columns in Shopify's inventory export that are not location names (used to
# find the per-location columns in the "Available" format).
NON_LOCATION = set(SKU_COLS + TITLE_COLS + VARIANT_COLS + OPTION_COLS + [
    "handle", "urlhandle", "option1name", "option2name", "option3name", "hscode", "coo",
    "binname", "location", "barcode", "variantbarcode", "variantpackedlength",
    "variantpackedwidth", "variantpackedheight", "variantpackeddimensionunit",
    "onhandcurrent", "onhandnew", "committednoteditable", "unavailablenoteditable",
] + AVAILABLE_COLS + INCOMING_COLS)
TOTAL_LABELS = {"total", "totals", "summary", "grand total"}


def pick(headers_norm, candidates):
    return next((c for c in candidates if c in headers_norm), None)


def clean(s):
    return re.sub(r"\s+", " ", (s or "").strip()).casefold()


def name_key(title, variant):
    variant = "" if clean(variant) == "default title" else variant
    return clean(f"{title} / {variant}" if variant and variant.strip() else title)


def row_keys(row, cols):
    sku = (row.get(cols["sku"]) or "").strip() if cols["sku"] else ""
    title = (row.get(cols["title"]) or "").strip() if cols["title"] else ""
    if cols.get("variant"):
        variant = row.get(cols["variant"]) or ""
    else:
        variant = " / ".join(v.strip() for v in (row.get(c) or "" for c in cols.get("options", []))
                             if v.strip() and clean(v) != "default title")
    label = title + (f" - {variant}" if variant and clean(variant) != "default title" else "")
    return sku, (name_key(title, variant) if title else ""), label


def number(row, col, line, path, dec):
    try:
        return parse_number(row.get(col), dec) or 0.0
    except ValueError as e:
        raise InputError(f"{os.path.basename(path)} line {line}: {col} {row.get(col)!r} {e}")


def load_inventory(path, locations):
    headers, rows, dec = read_table(path)
    hn = [norm(h) for h in headers]
    cols = dict(sku=pick(hn, SKU_COLS), title=pick(hn, TITLE_COLS),
                options=[c for c in OPTION_COLS if c in hn], variant=pick(hn, VARIANT_COLS))
    if not cols["sku"] and not cols["title"]:
        raise InputError(f"Inventory file has no SKU or Title column. Columns found: {', '.join(headers)}")
    wanted = {clean(x) for x in locations}
    avail, incoming = pick(hn, AVAILABLE_COLS), pick(hn, INCOMING_COLS)
    notes = []
    if "location" in hn:                                  # "All states" format: row per location
        if not avail:
            raise InputError("Inventory file has a Location column but no Available column. "
                             f"Columns found: {', '.join(headers)}")
        seen_locs = {clean(r.get("location")) for r in rows}
        if wanted - seen_locs:
            raise InputError(f"Location(s) not found: {', '.join(sorted(wanted - seen_locs))}. "
                             f"Locations in file: {', '.join(sorted(seen_locs))}")
        def qty(r):
            if wanted and clean(r.get("location")) not in wanted:
                return None
            return (number(r, avail, r["_line"], path, dec),
                    number(r, incoming, r["_line"], path, dec) if incoming else 0.0)
        notes.append(f"Format: all states; locations used: "
                     f"{', '.join(sorted(wanted or seen_locs))}")
    elif pick(hn, SINGLE_LOCATION_QTY):                   # products export, single location
        qcol = pick(hn, SINGLE_LOCATION_QTY)
        def qty(r):
            return (number(r, qcol, r["_line"], path, dec), 0.0)
        notes.append(f"Format: products export; quantity from {qcol}")
    else:                                                 # "Available" format: column per location
        loc_cols = {norm(h): h for h in headers if norm(h) and norm(h) not in NON_LOCATION}
        if wanted:
            missing = wanted - {clean(h) for h in loc_cols.values()}
            if missing:
                raise InputError(f"Location column(s) not found: {', '.join(sorted(missing))}. "
                                 f"Candidate location columns: {', '.join(loc_cols.values())}")
            loc_cols = {k: h for k, h in loc_cols.items() if clean(h) in wanted}
        if not loc_cols:
            raise InputError("Could not find any quantity column in the inventory file. "
                             f"Columns found: {', '.join(headers)}")
        def qty(r):
            return (sum(number(r, k, r["_line"], path, dec) for k in loc_cols), 0.0)
        notes.append("Format: available (one column per location); summed columns: "
                     + ", ".join(loc_cols.values()) + ". Check these are all locations.")

    items = {}
    for r in rows:
        sku, nkey, label = row_keys(r, cols)
        if not (sku or nkey):
            continue
        q = qty(r)
        if q is None:
            continue
        key = ("sku", sku.casefold()) if sku else ("name", nkey)
        it = items.setdefault(key, dict(sku=sku, name=label, nkey=nkey, on_hand=0.0, on_order=0.0))
        it["on_hand"] += q[0]
        it["on_order"] += q[1]
    return list(items.values()), notes


def load_keyed(path, value_cols, what):
    """Read a sales or lead-times file into {('sku'|'name', key): {col: total}}."""
    headers, rows, dec = read_table(path)
    hn = [norm(h) for h in headers]
    cols = dict(sku=pick(hn, SKU_COLS), title=pick(hn, TITLE_COLS),
                variant=pick(hn, VARIANT_COLS), options=[c for c in OPTION_COLS if c in hn])
    if not cols["sku"] and not cols["title"]:
        raise InputError(f"{what} file has no SKU or product title column. "
                         f"Columns found: {', '.join(headers)}")
    present = {field: pick(hn, names) for field, names in value_cols.items()}
    if not any(present.values()):
        accepted = "; ".join(f"{f}: {', '.join(n)}" for f, n in value_cols.items())
        raise InputError(f"{what} file has none of the expected columns ({accepted}). "
                         f"Columns found: {', '.join(headers)}")
    out = {}
    for r in rows:
        sku, nkey, label = row_keys(r, cols)
        if not (sku or nkey) or clean(label) in TOTAL_LABELS or clean(sku) in TOTAL_LABELS:
            continue
        rec = out.setdefault(("sku", sku.casefold()) if sku else ("name", nkey),
                             dict(label=sku or label, nkey=nkey))
        for field, col in present.items():
            if col and (r.get(col) or "").strip():
                v = number(r, col, r["_line"], path, dec)
                rec[field] = rec.get(field, 0.0) + v if field == "units_sold" else v
    return out


def lookup(table, item, used):
    """Match by SKU, then by product title + variant. Each row is used once."""
    if "_by_name" not in table:
        table["_by_name"] = {}
        for key, rec in list(table.items()):
            if key != "_by_name" and rec.get("nkey"):
                table["_by_name"].setdefault(rec["nkey"], key)
    keys = [("sku", item["sku"].casefold())] if item["sku"] else []
    keys += [("name", item["nkey"]), table["_by_name"].get(item["nkey"])]
    for key in keys:
        if key and key in table and key not in used:
            used.add(key)
            return table[key]
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--inventory", required=True, help="Shopify inventory (or products) export")
    ap.add_argument("--sales", required=True, help="Shopify sales by variant export")
    ap.add_argument("--sales-days", type=float, required=True,
                    help="number of days the sales export covers (no default on purpose)")
    ap.add_argument("--lead-times", help="CSV with sku (or title) and lead_days; may also "
                    "carry buffer_days, unit_margin, order_days")
    ap.add_argument("--lead-days", type=float,
                    help="one lead time for every item without its own (only if the owner said so)")
    ap.add_argument("--location", action="append", default=[],
                    help="use only this location (repeatable); default adds all locations")
    ap.add_argument("-o", "--out", help="output CSV (default: stdout)")
    a = ap.parse_args(argv)
    if a.sales_days <= 0:
        ap.error("--sales-days must be above 0")
    if a.lead_days is not None and a.lead_days < 0:
        ap.error("--lead-days cannot be negative")
    try:
        items, notes = load_inventory(a.inventory, a.location)
        sales = load_keyed(a.sales, {"units_sold": SOLD_COLS}, "Sales")
        leads = load_keyed(a.lead_times, {
            "lead_days": ["leaddays", "leadtime", "leadtimedays"],
            "buffer_days": ["bufferdays", "safetydays"],
            "unit_margin": ["unitmargin", "marginperunit", "profitperunit"],
            "order_days": ["orderdays", "coverdays"]}, "Lead-times") if a.lead_times else {}
    except InputError as e:
        print(f"Input problem: {e}", file=sys.stderr)
        return 2
    if not items:
        print("Input problem: no products found in the inventory file.", file=sys.stderr)
        return 2

    used_sales, used_leads, unmatched_inv = set(), set(), 0
    fields = ["sku", "name", "on_hand", "on_order", "units_sold", "sales_days",
              "lead_days", "buffer_days", "unit_margin", "order_days"]
    out_rows = []
    for it in items:
        s = lookup(sales, it, used_sales)
        if s is None:
            unmatched_inv += 1
        lt = lookup(leads, it, used_leads) or {}
        lead = lt.get("lead_days", a.lead_days)
        out_rows.append(dict(sku=it["sku"], name=it["name"], on_hand=f"{it['on_hand']:g}",
                             on_order=f"{it['on_order']:g}",
                             units_sold=f"{(s or {}).get('units_sold', 0.0):g}",
                             sales_days=f"{a.sales_days:g}",
                             lead_days="" if lead is None else f"{lead:g}",
                             buffer_days=_g(lt.get("buffer_days")),
                             unit_margin=_g(lt.get("unit_margin")),
                             order_days=_g(lt.get("order_days"))))

    unmatched_sales = [rec["label"] for k, rec in sales.items()
                       if k != "_by_name" and k not in used_sales]
    n_sales = len([k for k in sales if k != "_by_name"])
    if n_sales and len(unmatched_sales) > n_sales / 2:
        print("Input problem: most sales rows did not match any inventory item "
              f"({len(unmatched_sales)} of {n_sales}), e.g. {unmatched_sales[:5]}. "
              "Use a sales report broken down by variant with Variant SKU, and check both files "
              "come from the same store.", file=sys.stderr)
        return 2

    f = open(a.out, "w", newline="", encoding="utf-8") if a.out else sys.stdout
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(out_rows)
    if a.out:
        f.close()

    missing_lead = sum(1 for r in out_rows if not r["lead_days"])
    report = notes + [f"Items: {len(out_rows)}. With sales: {len(out_rows) - unmatched_inv}. "
                      f"No sales row (units_sold set to 0): {unmatched_inv}."]
    if unmatched_sales:
        report.append(f"Sales rows with no inventory match ({len(unmatched_sales)}): "
                      + ", ".join(unmatched_sales[:10]) + (" ..." if len(unmatched_sales) > 10 else ""))
    unmatched_leads = [rec["label"] for k, rec in leads.items()
                       if k != "_by_name" and k not in used_leads]
    if unmatched_leads:
        report.append(f"Lead-time rows with no inventory match: {', '.join(unmatched_leads[:10])}")
    if missing_lead:
        report.append(f"Items without a lead time: {missing_lead}. Ask the owner; do not guess.")
    if a.out:
        report.append(f"Wrote {a.out}")
    print("\n".join(report), file=sys.stderr)
    return 0


def _g(v):
    return "" if v is None else f"{v:g}"


if __name__ == "__main__":
    sys.exit(main())
