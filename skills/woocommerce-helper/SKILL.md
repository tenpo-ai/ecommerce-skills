---
name: woocommerce-helper
description: "Helps run a WooCommerce shop: failed payments by method, plugins that overlap, variations with missing data and product pages. Works with the WordPress connector or with exports. Use when someone mentions WooCommerce, WordPress orders, variations, coupons or checkout problems. It prepares and explains; the owner approves every change."
license: MIT
---

# WooCommerce helper

## Start here

1. Look for a store facts sheet or a cost sheet in the files you were given. Use those numbers before any others.
2. If live store data is connected, use it. If not, ask for the export the job needs, by its name.
3. If a number that changes the answer is missing, ask for it once. Never fill it with a typical figure without saying so.

## What to know

- Start with read only access. Give write access for one job at a time.
- The old WooCommerce endpoint that used a REST API key was removed in 11.3. Point people to the WordPress connector.
- A Pending order is usually an unfinished payment, not a sale.
- Test changes on a staging copy, never on the live checkout.

## Jobs

Values in [brackets] are examples. Ask for the owner's own, or take them from the store facts sheet.

### Find the leaks in checkout

Look at orders from the last [30] days that are Failed, Cancelled or Pending. Group by payment method, country and hour. Show the money in each group. Is one payment method failing more than the others? Don't contact anyone.

### Which plugin is slowing the shop?

List my active plugins and what each one does for customers. Mark the ones that do the same job as another, and the ones that haven't been updated in [12] months, if you can see that. Don't switch anything off. Give me an order to test them in on a staging copy.

### Tidy the variations

For my variable products, list variations with no price, no SKU, no stock count, or the same SKU as another. Put the ones with sales in the last [60] days first. Give me a CSV with product ID, variation ID and the missing field.

### Write the product page I keep avoiding

For [product], ask me up to five questions, one at a time. Then write a short description of two sentences, a long one of 120 words, and three questions buyers ask with answers. Use only what I told you. Save it as a draft if you can, not live.

## How to answer

- Put the answer first, in one line. Then a small table. Then one next step.
- Show the sum behind every amount of money.
- Say how many orders or rows a figure rests on when it is few.

## Rules

- Never send a message, change a price, buy anything or refund anyone without a clear yes to that exact action.
- Never invent a figure, a policy, a review or a delivery date.
- Leave customers' names, emails and addresses out unless the job needs them.

Setup, limits and sources: https://www.tenpo.ai/claude/woocommerce
