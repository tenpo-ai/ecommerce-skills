---
name: tiktok-ads-audit
description: "Audits TikTok ads for an online store from exports. Use when a store owner asks to audit or review TikTok ads, asks why TikTok and Shopify sales disagree, or shares a TikTok Ads Manager export. Read only; it changes nothing in any account."
license: MIT
---

# TikTok ads audit, step by step

A TikTok ads audit answers five questions in order: is each sale counted once, does each ad group get enough sales to learn, are the ads worn out, who is seeing them, and is there profit left? Start with tracking. If that is wrong, every other number on the page is wrong too.

## 1. Ask for what you need

- A TikTok Ads Manager export by ad group for the last 30 days
- Shopify orders for the same dates
- Margin before ads, as a percentage

Work with what you are given. If something is missing, say which steps it stops and carry on with the rest. Never fill a gap with a typical figure without saying so.

## 2. Work through the steps

### Is every sale counted once?

- **Compare one week with Shopify.** Put TikTok's purchases next to Shopify orders that came from TikTok. They never match exactly. TikTok showing double is a fault, not a rounding error.
- **Look for two pixels.** Open Events Manager and count the sources sending "purchase". An old app and a new one often both do.
- **Check the event ID if you use the Events API.** TikTok only removes the copy when the pixel and the server send the same event and the same event_id, within 48 hours.
- **Buy something yourself.** Then find that order in Events Manager with the right value and currency.

### Can each ad group learn?

- **Count last week's sales per ad group.** TikTok calls about 50 conversions the sign that learning is done. Far below that, results swing for no reason.
- **Merge the small ones.** Five ad groups with 8 sales each teach TikTok less than one with 40.
- **Read the change history.** New targeting, new ads, a new goal, a big budget change or a pause of more than 7 days can start learning again. Someone who edits daily never leaves it.
- **Check the goal.** If you sell things, the goal should be purchases. Move up to "add to cart" only if you cannot reach enough sales.

### Are the ads tired?

- **Sort ads by spend, then look at when each began.** If one old video takes most of the money, you have one ad, not a campaign.
- **Plot click rate week by week.** Falling clicks with a steady audience means people have seen it.
- **Watch the first three seconds with the sound off.** Say what is being sold. If you cannot, neither can they.
- **Open the page the ad leads to.** On your phone. Same product, same price, same offer, in stock.

### Who is seeing them?

- **Check countries against where you ship.** Clicks from places you do not deliver to are pure loss.
- **Leave out people who just bought.** Unless the product is one they buy again within weeks.
- **Look for ad groups chasing the same people.** They bid against each other with your money.
- **Read twenty comments.** "Is this a scam?" and "where is my order?" cost more than a bad bid.

### Is there any profit?

- **Work out your break-even ROAS per product.** One number for the whole shop hides the product that loses money.
- **Take refunds off.** TikTok counts the sale and never hears about the return.
- **List spend with no sales in 14 days.** Pause it, or write down why it stays.
- **Check nothing sold out is still advertised.** It happens most in the week a video does well.

## 3. Do this sum

**How much one ad group needs.** Cost per sale x 50 sales a week. At $20 a sale that is $1,000 a week, or about $143 a day, for one ad group. If you spend $150 a day across five, none of them can finish learning. Run one.

Show the owner's own numbers in it, not the example's.

## 4. Hand back

Findings in the order of the steps, each with the rows behind it, then the five changes worth the most money.

Lead with what matters most in money. Keep it to one page unless asked for more.

## Messages to adapt

Fill in every bracket you can from what you were given, and leave the rest in brackets for the owner. Do not send anything.

### To your agency

```text
Hi [name],

I am going through our TikTok ads account this week. Could you send me:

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

- [TikTok: About event deduplication](https://ads.tiktok.com/help/article/event-deduplication)
- [TikTok: About the learning phase](https://ads.tiktok.com/help/article/learning-phase)
- [TikTok: Troubleshooting ad delivery](https://ads.tiktok.com/help/article/troubleshooting-auction-ad-delivery-solutions)

The same list to tick off by hand: https://www.tenpo.ai/playbooks/tiktok-ads-audit
