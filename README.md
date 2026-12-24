# Ecommerce skills for Claude

Twenty-six free skills for people who run an online store on Shopify, Amazon, Etsy, eBay, TikTok Shop, Whatnot, WooCommerce, Squarespace, Wix or BigCommerce. Each one is a page of plain instructions, and two come with scripts so the sums are worked out by code and not guessed.

They read what you give them and hand back an answer. They are written never to change an account, send a message or place an order without your clear yes.

## Try this first

```bash
node skills/store-calculators/scripts/run.mjs etsy-fee-calculator price=44 ship=6 cost=11 post=6.5 tax=0
```

```text
All fees                 $5.20
Share of the sale        10.4 (%)
You keep                 $27.30
```

No packages, no network, Node.js 18 or later. Run it with no arguments to see all the calculators.

## The skills

| Skill | Ask it |
|---|---|
| [store-calculators](skills/store-calculators) | "What do I keep on a $40 sale on eBay, Etsy and TikTok Shop?" |
| [shopify-reorder-check](skills/shopify-reorder-check) | "What should I reorder this week?" |
| [google-ads-audit](skills/google-ads-audit) | "Audit my Google Ads from these exports." |
| [meta-ads-audit](skills/meta-ads-audit) | "Where is my Facebook ad money going?" |
| [tiktok-ads-audit](skills/tiktok-ads-audit) | "Why do TikTok and Shopify disagree about sales?" |
| [shopify-seo-audit](skills/shopify-seo-audit) | "Why aren't my products in Google?" |
| [late-supplier-playbook](skills/late-supplier-playbook) | "PO 1042 is nine days late. What do I send?" |
| [chargeback-response-template](skills/chargeback-response-template) | "Help me answer this dispute." |
| [return-policy-template](skills/return-policy-template) | "Write me a return policy." |
| [stock-count-checklist](skills/stock-count-checklist) | "Plan our stocktake for Sunday." |
| [monthly-close-checklist](skills/monthly-close-checklist) | "Was last month any good?" |
| [product-launch-checklist](skills/product-launch-checklist) | "We launch a candle in three weeks." |
| [black-friday-checklist](skills/black-friday-checklist) | "What do I need to do before Black Friday?" |
| [shopify-moving-checklist](skills/shopify-moving-checklist) | "We are moving from WooCommerce to Shopify." |

## One for each place you sell

Each covers four everyday jobs, with the fees and limits of that platform. The [guides](https://www.tenpo.ai/claude) explain how to connect Claude to each one.

| Skill | Ask it |
|---|---|
| [shopify-helper](skills/shopify-helper) | "Which discount paid for itself?" |
| [amazon-sellers-helper](skills/amazon-sellers-helper) | "What will this old stock cost me?" |
| [etsy-helper](skills/etsy-helper) | "What should I charge for this mug?" |
| [ebay-helper](skills/ebay-helper) | "What's the most I should pay for this lens?" |
| [whatnot-helper](skills/whatnot-helper) | "Which lots earn the most per minute?" |
| [tiktok-shop-helper](skills/tiktok-shop-helper) | "What will run out first?" |
| [woocommerce-helper](skills/woocommerce-helper) | "Where does checkout fail?" |
| [squarespace-helper](skills/squarespace-helper) | "Make my packing list." |
| [wix-helper](skills/wix-helper) | "Is 20% off still worth it?" |
| [bigcommerce-helper](skills/bigcommerce-helper) | "Can this promotion hurt me?" |
| [dropshipping-helper](skills/dropshipping-helper) | "Can this product ever pay?" |
| [online-store-helper](skills/online-store-helper) | "What needs me today?" |

## Install

**Claude Code, all of them:**

```text
/plugin marketplace add tenpo-ai/ecommerce-skills
/plugin install ecommerce-skills@tenpo
```

**Claude Code, one of them:** copy its folder into `~/.claude/skills`.

**Claude app:** zip one skill's folder and upload it: Plugins, Add, Upload plugin. In the older layout it's under Customize, Skills.

They are ordinary `SKILL.md` files, so other agents that read skills can use them too.

## Where the numbers come from

Marketplace rates are for US sellers. We read them on December 23, 2026 on the marketplaces' own fee pages, and they are in one file: [`fees.js`](skills/store-calculators/scripts/fees.js). If one has changed, open an issue with a link to the page and we will fix it.

The checklists have no invented statistics. Where a platform's rule matters, the skill links to the page it came from.

## More

- [146 free skills for ecommerce](https://www.tenpo.ai/skills), by many authors, sorted by job. We opened each one and noted which can change your store.
- [The same calculators with sliders](https://www.tenpo.ai/tools), plus file converters that run in your browser.
- [The checklists to tick off by hand](https://www.tenpo.ai/playbooks).

Made by [Tenpo AI](https://www.tenpo.ai), which builds AI employees for ecommerce businesses. You don't need Tenpo to use any of this. MIT license.
