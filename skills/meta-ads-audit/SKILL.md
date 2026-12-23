---
name: meta-ads-audit
description: "Audits Facebook and Instagram ads for an online store from exports. Use when a store owner asks to audit or review Meta ads, asks where ad money is wasted, or shares a Meta Ads Manager export. Read only; it changes nothing in any account."
license: MIT
---

# Meta ads audit, step by step

To audit Meta ads, check five things in order: purchases are counted once, each ad set gets about 50 results a week, no single ad carries the account, the catalog only shows what you can ship, and each product clears its own break-even. Fix tracking first, since Meta spends your money on what it is told.

## 1. Ask for what you need

- A Meta Ads Manager export by ad set and by ad for the last 30 days
- Shopify orders for the same dates
- Margin before ads, as a percentage

Work with what you are given. If something is missing, say which steps it stops and carry on with the rest. Never fill a gap with a typical figure without saying so.

## 2. Work through the steps

### Is every sale counted once?

- **Compare one week with Shopify.** Same days, same time zone. A gap is normal. Twice as many is not.
- **Look for the same event from two places.** In Events Manager, open Purchase and see what sends it. A browser pixel and a server feed are fine together only if they are matched.
- **Check the match.** Meta removes the copy when the event name and the event ID are the same and both arrive within 48 hours. No shared ID, no matching.
- **Check value and currency.** Buy something with a discount code. Meta should receive what you were paid, not the full price.

### Can each ad set learn?

- **Look for "Learning limited".** Meta shows it when an ad set is unlikely to reach about 50 results in the week after its last big edit.
- **Merge ad sets that sell the same thing.** It is the first fix Meta suggests, and it costs nothing.
- **Count the edits in the last 14 days.** A new audience, a new ad, a new goal or a pause can start learning again.
- **Check the goal is purchases.** Traffic campaigns find people who click. They are good at it.

### Are the ads doing the work?

- **Find the share of spend on your top ad.** If one ad takes most of the money, your sales depend on it staying fresh.
- **Check frequency against click rate.** One going up while the other goes down is the plainest sign of a tired ad.
- **Count the ideas, not the ads.** Ten versions of one photo is one idea.
- **Open every landing page on a phone.** Look for a dead link, an old price or a sold-out size.

### Is the catalog right?

- **Open the catalog's issues page.** Fix products that were refused before you touch a bid.
- **Limit catalog ads to products in stock.** Catalog ads read the availability field, not your stock count.
- **Check single-product ads by hand.** The catalog filter does not reach them, and they are the ones that keep running.
- **Leave out what cannot make money.** Low price and heavy parcel, mostly.

### Is there any profit?

- **Work out break-even ROAS per product.** Then mark each ad above or below it.
- **Take refunds off Meta's number.** Meta counts the sale, not the return.
- **Split new customers from old.** Ads to people who already buy from you look brilliant and change little.
- **List spend with no sales in 14 days.** Add it up. That is what this audit was worth.

## 3. Do this sum

**How many ad sets you can afford.** Weekly budget / (cost per sale x 50). With $3,000 a week and $25 a sale: 3,000 / (25 x 50) = 2.4. Run two ad sets, not nine.

Show the owner's own numbers in it, not the example's.

## 4. Hand back

Findings in the order of the steps, each with the rows behind it, then the five changes worth the most money.

Lead with what matters most in money. Keep it to one page unless asked for more.

## Messages to adapt

Fill in every bracket you can from what you were given, and leave the rest in brackets for the owner. Do not send anything.

### To your agency

```text
Hi [name],

I am going through our Meta ads account this week. Could you send me:

1. Viewer access, if I do not have it yet
2. The change history for the last 30 days
3. Which conversion each campaign is set to go after, and why
4. The three things you would switch off if the budget were halved

Nothing is wrong. I want to understand it before we plan next month.

[Your name]
```

## Rules

- Never invent a figure, a date or a policy. Mark an estimate as an estimate.
- If two sources disagree, show both. Do not average them.
- Never change an account, send a message or place an order. The owner does that.
- Leave customers' names, emails and addresses out of the report unless they are needed.

## Checked against

Read on December 23, 2026. Platforms change; open these if a rule matters.

- [Meta: Deduplicate pixel and server events](https://developers.facebook.com/docs/marketing-api/conversions-api/deduplicate-pixel-and-server-events)
- [Meta: About learning limited](https://www.facebook.com/business/help/269269737396981)
- [Meta: Inventory best practices](https://developers.facebook.com/documentation/ads-commerce/commerce-platform/best-practices/inventory)

The same list to tick off by hand: https://www.tenpo.ai/playbooks/meta-ads-audit
