# Method

All quantities are units; all durations are days. Defaults: sales window 30, buffer 3,
order period 45, SOON window 7.

## Formulas

| Name | Formula |
|---|---|
| Daily sales | `units_sold / sales_days` |
| Position | `on_hand + on_order` (negative `on_hand` = units owed to customers, so it lowers the position) |
| Days of cover | `max(on_hand, 0) / daily` (stock on the shelf only) |
| Cover with inbound | `max(position, 0) / daily` (assumes inbound stock lands before you run out) |
| Reorder point | `daily x (lead_days + buffer_days)`, rounded up |
| Days until reorder | `(position - reorder point) / daily` |
| Status | ORDER NOW if days until reorder is 0 or less; SOON if within the SOON window; else OK |
| Suggested order | `daily x (lead_days + buffer_days + order_days) - position`, rounded up, never below 0, only for ORDER NOW and SOON |
| Units short, on time | `max(0, daily x lead_days - max(position, 0))` |
| Units short, late | `max(0, daily x (lead_days + late_days) - max(position, 0))` |
| Profit at risk from lateness | `(short late - short on time) x unit_margin` |

Why the suggested order includes lead days: an order placed today lands after `lead_days`,
and sales continue meanwhile. Including them means the shelf holds `buffer_days + order_days`
of sales when the delivery arrives. (Ordering only `daily x order_days - position` would
land with lead-time sales already gone.)

Profit at risk counts only the extra sales lost because of the delay, not shortages that
would happen even with on-time delivery, and not units already owed to customers.

## Special cases

| Case | Result |
|---|---|
| No sales in the window | NO SALES; no cover or order figures (no division by zero). Flagged as possible dead stock, or "demand unknown" if also out of stock |
| No lead time | NEED LEAD TIME; cover is shown, no reorder advice |
| Negative `on_hand` | Cover 0, flagged "oversold"; suggested order also replaces the owed units |
| `on_hand` 0 or less with sales | Flagged: the sales rate may be understated |
| Negative net sales (returns) | Treated as 0 and flagged |
| Under 5 units sold | Flagged low confidence |
| Duplicate SKU | Stops with the two line numbers; add locations together first |
| Unparseable or negative lead/buffer/on-order value | Row skipped and listed with the reason |

## Worked example (Linen shirt - M in examples/sample-inventory.csv)

180 sold in 30 days = 6 a day. Lead 10, buffer 3: reorder point 6 x 13 = 78.
Stock 64 is below 78, so ORDER NOW. Days of cover 64 / 6 = 10.7.
Suggested order 6 x (10 + 3 + 45) - 64 = 284. Check: after 10 days, 64 - 60 + 284 = 288
units = 48 days (3 buffer + 45 order).
7 days late: short 6 x 17 - 64 = 38 units versus 0 on time; at 20 margin, about 760 at risk.

## Ranking

ORDER NOW, SOON, NEED LEAD TIME, OK, NO SALES; within each, fewest days of cover
(with inbound) first.
