# shopify-reorder-check

A free Claude skill that tells a store owner what to reorder first. Give Claude your stock,
recent sales and supplier lead times; it ranks every product or variant as ORDER NOW, SOON,
OK, NEED LEAD TIME or NO SALES, with days of stock left, reorder point, a suggested order
quantity, and what a late delivery could cost.

**Advice only.** It reads files and does arithmetic. It never places orders, contacts
suppliers or changes your store. Every figure is an estimate from past sales.

## Install

- **Claude Code**: copy the folder so the file sits at
  `~/.claude/skills/shopify-reorder-check/SKILL.md`, then start `claude` and ask
  "what should I reorder?" with your CSV.
- **Claude app (claude.ai or desktop)**: upload `shopify-reorder-check-v2.zip` as a skill
  (Customize > Skills), turn it on, then ask in a chat with code execution enabled.
  The zip contains the `shopify-reorder-check/` folder at its top level, as Claude requires.

Needs Python 3.8 or newer; standard library only.

## Prepare your data

Either a simple CSV (one row per variant):

```csv
sku,name,on_hand,on_order,units_sold,sales_days,lead_days,unit_margin
LS-M,Linen shirt - M,64,0,180,30,10,20
```

or your Shopify exports: the inventory CSV export plus the "Total sales by product variant"
report for a known date range, and your supplier lead times (Shopify does not store these).
Claude joins them with `scripts/shopify_to_input.py`. Details: `references/shopify-exports.md`.

Use real recent delivery times, not the supplier's quote. Missing lead times are never
guessed; those items are marked NEED LEAD TIME.

## Example

```text
$ python3 scripts/reorder.py examples/sample-inventory.csv --late-days 7
ITEM                        STATUS            /DAY COVER d +INBOUND d REORDER AT REORDER IN d ORDER QTY  NOTES
LS-M Linen shirt - M        ORDER NOW         6.00    10.7       10.7         78          now       284
TOTE Canvas tote            ORDER NOW         3.00    11.7       11.7         51          now       151
SCARF Silk scarf            NEED LEAD TIME    0.80     0.0        0.0          -            -         -  oversold: 4 units owed to customers; ...
...
If deliveries arrive 7 days late, about 59 more units of sales could be missed than with
on-time delivery, roughly 928.00 of gross profit (estimate).
```

Add `--out ranked.csv` for a spreadsheet of every row, or `--json` for other tools.

## Limits

- Uses a flat average of past sales: no seasonality, promotions, trend or forecasting.
- A product that was out of stock during the sales window will look slower than it is.
- Ignores supplier minimum order quantities, case packs, price breaks and cash on hand.
- Assumes stock already on order arrives before you run out.
- Low-volume items (under 5 sold in the window) are flagged as low confidence.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Licence

MIT. See `LICENSE`.
