---
name: store-calculators
description: Exact sums for online sellers, run by a script and not guessed. Works out fees and profit on Amazon, eBay, Etsy, TikTok Shop, Walmart, Whatnot and Shopify, plus break-even ROAS, reorder point, safety stock, order quantity, landed cost, shipment volume and dimensional weight. Use when a seller asks what they keep on a sale, what a marketplace charges, what to charge, when to reorder or how much to order.
license: MIT
compatibility: Needs Node.js 18 or later. No packages, no network.
---

# Store calculators

21 sums that language models often get slightly wrong, done by code. Marketplace rates are for US sellers and were read from each marketplace's own pages on December 23, 2026.

## Use it

```bash
node scripts/run.mjs                                   # list every calculator
node scripts/run.mjs etsy-fee-calculator               # show its inputs and their defaults
node scripts/run.mjs etsy-fee-calculator price=40 ship=6 cost=14 post=7.2
```

1. Pick the calculator. For "where should I sell this", use `marketplace-fee-comparison`.
2. Run it with no values to see the inputs. Lists are chosen by number, such as `cat=3`.
3. Ask the owner for any input that changes the answer. Do not leave a default in place without saying so: defaults are examples.
4. Report the result with the inputs beside it, and the date of the rates.

## The calculators

- `reorder-point-calculator`: When to reorder, how much, and what a late delivery could cost.
- `safety-stock-calculator`: How many spare units to hold, by two methods.
- `order-quantity-calculator`: Units to buy now, in full cases, against the supplier’s minimum.
- `landed-cost-calculator`: What one unit really costs once it is on your shelf.
- `shopify-profit-margin-calculator`: What is left after discounts, fees, refunds, shipping and ads.
- `break-even-roas-calculator`: The return where an ad stops losing money.
- `chinese-new-year-order-deadline-calculator`: The last day to order and still ship before factories close.
- `dimensional-weight-calculator`: What a carrier will charge for: the scale, or the size of the box.
- `cbm-calculator`: The volume of your shipment, and how many cartons fit a container.
- `shopify-fee-calculator`: What Shopify and the card take from each sale, on every plan.
- `marketplace-fee-comparison`: One product, seven places to sell it, best first.
- `amazon-fee-calculator`: The referral fee, FBA or shipping, ads, and what is left.
- `ebay-fee-calculator`: Final value fee, order fee and promoted listings, with tax counted.
- `etsy-fee-calculator`: Listing, transaction, processing and offsite ads on one sale.
- `tiktok-shop-fee-calculator`: The referral fee and the creator’s cut, and what you keep.
- `whatnot-fee-calculator`: Commission by category and sales, plus processing, on one sale.
- `walmart-fee-calculator`: The referral fee by category, and what a sale leaves.
- `card-break-calculator`: Spot price, fees and how many spots you must sell.
- `whatnot-show-profit-calculator`: What one live show kept, and what that is an hour.
- `poshmark-fee-calculator`: The flat $2.95 or the 20%, and what you keep.
- `mercari-fee-calculator`: The 10% selling fee, on the shipping too.

## Rules

- Never replace the script's answer with your own arithmetic.
- Rates change. If a decision rests on one, ask the owner to check it on the marketplace's fee page.
- Fees outside the US differ, and are not covered.

The same calculators with sliders: https://www.tenpo.ai/tools
