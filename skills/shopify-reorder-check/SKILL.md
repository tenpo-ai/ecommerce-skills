---
name: shopify-reorder-check
description: Ranks which Shopify products or variants to reorder first from current stock, recent unit sales and supplier lead times. Calculates days of stock left, reorder points, suggested order quantities, when to reorder, and the extra sales and gross profit at risk if a supplier delivers late. Use when a store owner asks what to reorder or restock, how many days of stock or inventory they have left, what will sell out or run out, stockout risk, safety stock or how much to order, or shares a Shopify inventory export, a sales by product variant report or any stock and sales CSV, from Shopify or another store. Advice only; it never places orders.
license: MIT
compatibility: Needs Python 3.8+ (standard library only) to run the bundled scripts.
---

# Shopify reorder check

Turns stock and sales numbers into a ranked reorder list the owner can check by hand.

## 1. Get the input into one CSV

One row per product or variant. Column names are matched loosely (case, spaces and
common Shopify names such as `Variant SKU`, `Available (not editable)`, `Incoming`,
`Net quantity` are accepted).

| Column | Meaning | Required |
|---|---|---|
| `sku` or `name` | Variant SKU, or product and variant name when there is no SKU | yes |
| `on_hand` | Units available to sell now (can be negative if oversold) | yes |
| `units_sold` | Net units sold in the sales window (`sold_last_30` also works) | yes |
| `sales_days` | Days that window covers (default 30, or `--sales-days`) | no |
| `lead_days` | Days from placing an order to stock on the shelf, from recent real deliveries | for reorder advice |
| `on_order` | Units ordered and not yet received | no |
| `buffer_days` | Safety stock in days of sales (default 3) | no |
| `order_days` | Days of sales one order should cover after it lands (default 45) | no |
| `unit_margin` | Gross profit per unit, in money (not a %) | no |

**If the user has Shopify exports instead**, read [references/shopify-exports.md](references/shopify-exports.md)
and build the CSV with `scripts/shopify_to_input.py`. It joins the inventory export and a
sales-by-variant report, adds up locations and lists anything it could not match.

## 2. Run the check

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/reorder.py input.csv --late-days 7 --out ranked.csv
```

On claude.ai the path is `scripts/reorder.py` relative to this file. Useful flags:
`--late-days N` (delay scenario), `--sales-days N`, `--buffer-days N`, `--order-days N`,
`--soon-days N`, `--out FILE` (every row as CSV), `--json`, `--limit N` (rows printed, 0 = all).

If the script exits with "Input problem", fix what the message names (it lists the columns it
found) and run again. Rows with bad values are skipped and listed, not silently dropped.

## 3. Report back

1. Lead with the ORDER NOW items: for each, days of stock left, reorder point and suggested
   quantity. Then SOON items (reorder point reached within `--soon-days`).
2. Paste or adapt the plain-language summary the script prints after the table.
3. If `--late-days` was used and margins exist, give the profit at risk and call it an estimate.
4. Name the flagged rows: NEED LEAD TIME, NO SALES, low confidence, oversold.
5. Offer `ranked.csv` if the list is long.

## Rules

- Never place, draft-send or submit an order, or contact a supplier. The owner approves every purchase.
- Never invent lead times, sales or margins. Missing lead time means NEED LEAD TIME: ask the owner.
  Use `--lead-days` on `shopify_to_input.py` only when the owner states one lead time for everything.
- Call every quantity, date and money figure an estimate based on past sales.
- Say what the numbers cannot see: planned promotions, seasonality, a product that was out of
  stock for part of the window (its sales rate is understated), supplier minimum order
  quantities and case packs, and cash available. Rerun when any of these change.
- Fewer than 5 units sold in the window is low confidence; say so instead of presenting a precise number.

## How the numbers work

Daily sales = units sold / sales days. Reorder when stock plus inbound is at or below
daily sales x (lead days + buffer days). Suggested order brings stock up to cover lead
time, buffer and the order period. Full formulas, rounding and edge cases with a worked
example: [references/method.md](references/method.md).
