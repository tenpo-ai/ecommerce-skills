---
name: google-ads-audit
description: "Audits Google Ads and Shopping for an online store from exports. Use when a store owner asks to audit or review Google Ads, Performance Max or Merchant Center, or shares a search terms or product report. Read only; it changes nothing in any account."
license: MIT
---

# Google Ads audit for online stores

A Google Ads audit for a store checks that purchases are the only goal bidding works towards, that Merchant Center shows your real stock and prices, that search terms match what you sell, that searches for your own name are not hiding weak campaigns, and that each product earns more than its ads cost.

## 1. Ask for what you need

- Google Ads exports: campaigns, search terms and products for the last 90 days
- The list of conversion actions and which are primary
- Shopify orders for the same dates
- Margin before ads, as a percentage

Work with what you are given. If something is missing, say which steps it stops and carry on with the rest. Never fill a gap with a typical figure without saying so.

## 2. Work through the steps

### What is Google told to go after?

- **List your primary conversions.** Goals, Conversions, Summary. Primary ones steer the bidding. For most stores that should be the purchase and nothing else.
- **Move the rest to secondary.** Page views, sign-ups and carts can still be seen there without being paid for.
- **Make sure purchases are not counted twice.** A Google tag and an imported Analytics purchase, both primary, count one sale as two.
- **Check the count setting.** Purchases should be "Every". "One" misses the second order after the same click.

### Is Merchant Center healthy?

- **Read the products that need attention.** A refused product cannot show, whatever you bid.
- **Check price and stock on ten products.** Against the live page. A mismatch gets products refused.
- **Check when the feed last updated.** Products drop out of Merchant Center when they are not refreshed for 30 days.
- **Match the product IDs.** The ID in your conversion tag and the ID in Merchant Center must be the same, or sales cannot be tied to products.

### What are people typing?

- **Open the search terms report for 90 days.** Sort by cost. Read the top fifty yourself.
- **Block what you do not sell.** "Free", "jobs", "repair" and "second hand" are the usual ones.
- **Remember it is not everything.** Google leaves out terms with too few searches, so the list will not add up to your spend.
- **Move winners into titles.** If people buy after typing "linen duvet cover king", those words belong in the product title.

### Where is the money going?

- **Split off searches for your own name.** People who type your name were coming anyway. Look at ROAS without them.
- **Exclude your brand in Performance Max.** There is a setting for it, for Search and Shopping. Without it, brand sales make the campaign look better than it is.
- **Check the location setting.** The default also reaches people who only showed interest in your country. Choose "Presence" if you ship to one place.
- **Look at products with spend and no sales.** Shopping campaigns, Products tab. A few items usually hold most of the waste.

### Is there any profit?

- **Set the target from your margin.** Target ROAS should sit above break-even. Last month's average is not a reason.
- **Split products by margin.** One target across a 20% product and a 70% product is wrong for both.
- **Take refunds off.** Unless you send returns back to Google, it counts them as sales.
- **Read what was applied for you.** Recommendations, Auto-apply. Turn off the ones you would not have said yes to.

## 3. Do this sum

**The target to set.** 1 / margin before ads = break-even ROAS. A product that keeps 40% breaks even at 2.5. To keep 10% for yourself: 1 / (0.40 - 0.10) = 3.33. Set the target there, or 333% as Google writes it.

Show the owner's own numbers in it, not the example's.

## 4. Hand back

Findings in the order of the steps, each with the rows behind it, then the five changes worth the most money.

Lead with what matters most in money. Keep it to one page unless asked for more.

## Messages to adapt

Fill in every bracket you can from what you were given, and leave the rest in brackets for the owner. Do not send anything.

### To your agency

```text
Hi [name],

I am going through our Google Ads account this week. Could you send me:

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

- [Google: Primary and secondary conversions](https://support.google.com/google-ads/answer/11461796)
- [Google: Conversion counting](https://support.google.com/google-ads/answer/3438531)
- [Google: Search terms report](https://support.google.com/google-ads/answer/2472708)
- [Google: Location options](https://support.google.com/google-ads/answer/1722038)
- [Google: Brand settings](https://support.google.com/google-ads/answer/13721847)
- [Google: Monitor Shopping campaigns](https://support.google.com/google-ads/answer/3455573)
- [Google: Fix purchase conversions and cart data](https://support.google.com/merchants/answer/16798067)

The same list to tick off by hand: https://www.tenpo.ai/playbooks/google-ads-audit
