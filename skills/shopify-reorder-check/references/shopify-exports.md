# Building the input from Shopify exports

Column names below are as listed in Shopify's Help Center ("Exporting and importing
inventory with a CSV file", "Sales reports", "Inventory reports"). Shopify changes exports
from time to time, so the scripts match headers loosely and stop with the list of columns
they found when something is missing. Which reports a store can see may depend on its plan.

## What to ask the owner for

1. **Inventory export** (inventory CSV). Either format works:
   - *All states*: one row per variant per location, with `Location`,
     `Available (not editable)`, `Incoming (not editable)`, `Committed (not editable)`,
     `On hand (current)`. The script uses Available (sellable now) and Incoming (on order).
   - *Available*: one row per variant, one column per location name. The script adds the
     location columns up and prints which columns it summed; confirm they are all locations.
   - A products CSV with an `Inventory quantity` column also works for single-location stores.
   Variants are identified by `SKU`, else by `Title` plus `Option1 Value`..`Option3 Value`.
2. **Sales export** broken down by variant: the "Total sales by product variant" report
   (`Product title`, `Variant title`, `Variant SKU`, `Net quantity`), or "Inventory sold daily
   by product" (`Quantity sold`). Net quantity is sold minus returned. Note the date range
   the owner picked: that number of days is `--sales-days`. A product-level report
   (no variant columns) will not match variants; ask for the variant report.
3. **Lead times**, which Shopify does not store. Ask the owner, per supplier or product,
   how many days recent orders took from placing to shelf. Put them in a small CSV
   (`sku,lead_days`, optionally `buffer_days,unit_margin,order_days`; a `name` or `title`
   column works instead of `sku`). If the owner gives one figure for everything, use
   `--lead-days`. If they cannot say, leave it out: those rows come back NEED LEAD TIME.

## Run

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/shopify_to_input.py \
  --inventory inventory_export.csv --sales sales_by_variant.csv --sales-days 30 \
  --lead-times lead_times.csv -o reorder-input.csv
python3 ${CLAUDE_SKILL_DIR}/scripts/reorder.py reorder-input.csv --late-days 7
```

Add `--location "Name"` (repeatable) to plan for one location only; by default all
locations are added together.

## Read the report it prints (stderr)

- **No sales row (units_sold set to 0)**: inventory items with no matching sales row.
  Normal for items that did not sell; if many best-sellers appear here, the files do not
  match (different SKUs, or a product-level report).
- **Sales rows with no inventory match**: sold items missing from the inventory file
  (deleted, untracked, or SKU changed). Tell the owner.
- More than half the sales rows unmatched stops the run: the files are probably from
  different stores or reports.

## Doing it by hand instead

If the exports are unusual, build the CSV yourself: one row per variant, `on_hand` from
Available summed across the locations being planned, `on_order` from Incoming, `units_sold`
from Net quantity summed per variant over the window, `sales_days` = window length. Join on
SKU; for variants without a SKU, join on product title + variant title, treating
"Default Title" as no variant. Never fill a lead time the owner did not give.

## Cross-check

Shopify's own "Inventory remaining per product" report shows `Days of inventory remaining`
(ending quantity divided by average daily sales, averaged over the last 28 days). It should
be close to this skill's days of cover when run with `--sales-days 28` on the same period.
