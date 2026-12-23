---
name: shopify-seo-audit
description: "Audits the technical SEO of a Shopify store. Use when a store owner asks for an SEO audit, asks why products are not in Google, or shares a Search Console export. Read only; it changes nothing in any account."
license: MIT
---

# Shopify technical SEO audit

A Shopify technical SEO audit checks four things: Google can reach and index the pages that sell, old addresses lead somewhere, pages load quickly on a phone, and your product data is complete enough for Google and AI assistants to quote. Search Console is free and answers most of it.

## 1. Ask for what you need

- The store's address
- Search Console exports for pages and queries, last three months
- A product export, if titles and descriptions are to be checked

Work with what you are given. If something is missing, say which steps it stops and carry on with the rest. Never fill a gap with a typical figure without saying so.

## 2. Work through the steps

### Can Google find your pages?

- **Open Search Console, Indexing, Pages.** Read the reasons, not the total. "Crawled, not indexed" on products usually means a thin page.
- **Check the sitemap is in.** Shopify makes one for you at yourstore.com/sitemap.xml and keeps it current. Submit it once.
- **Search for site:yourstore.com.** Look for pages you did not know you had: old campaigns, test products, empty collections.
- **Look at robots.txt only if you changed it.** Shopify's own version is sensible. A custom robots.txt.liquid is the usual cause of a store going missing.

### Do old addresses lead somewhere?

- **List pages not found.** Search Console, Indexing, Pages, "Not found (404)".
- **Redirect each to the closest match.** Online Store, Navigation, URL redirects. A product goes to its replacement, not to the home page.
- **Know what cannot be redirected.** A page that still loads cannot, and neither can addresses that begin with /cart, /orders or /apps.
- **Check for chains.** A to B to C should be A to C. Moves and renames build these up over the years.

### Are you competing with yourself?

- **Open a product through a collection.** View the page source and find "canonical". It should name the short /products/ address.
- **Check filtered pages.** Every mix of filters is an address. Link to a few that people search for, and leave the rest alone.
- **Find pages with the same title.** Two collections for one search split the vote. Merge them.
- **Remove tag pages with one product.** They say nothing the product page does not.

### Is it quick on a phone?

- **Read Core Web Vitals in Search Console.** Good is a main image within 2.5 seconds, a response to a tap within 200 milliseconds, and a layout shift of 0.1 or less.
- **Shrink the first image.** It is nearly always the slowest thing on the page.
- **Remove apps you stopped using.** Some leave code in the theme after you delete them. Look in theme.liquid.
- **Test a product page, not only the home page.** That is where people land.

### Can Google and AI quote you?

- **Test product data.** Paste a product into Google's Rich Results Test. It needs a name, an image, a price and a currency.
- **Fill in the parts people forget.** Brand, barcode, availability, shipping and returns.
- **Answer the question on the page.** Size, material, fit, who it is not for. In words, not in a picture.
- **Check your prices are in the page itself.** View source and search for the price. Some AI crawlers do not run scripts, so they miss anything added later.

## 3. Do this sum

**What one better position is worth.** Monthly searches x extra share of clicks x orders per visit x profit per order. 2,000 searches x 5% more clicks = 100 visits. At 2% buying, that is 2 orders, and $18 each is $36 a month. Do this sum before you pay anyone $2,000 for it.

Show the owner's own numbers in it, not the example's.

## 4. Hand back

Findings in the order of the steps with the addresses affected, then what to fix first.

Lead with what matters most in money. Keep it to one page unless asked for more.

## Messages to adapt

Fill in every bracket you can from what you were given, and leave the rest in brackets for the owner. Do not send anything.

### To your developer

```text
Hi [name],

Could you look at three things in our theme this week?

1. Code left behind by apps we removed
2. The size of the first image on product pages, on mobile
3. Whether product data includes brand, barcode, availability, shipping and returns

Please send me before and after numbers from PageSpeed Insights for one product page.

[Your name]
```

## Rules

- Never invent a figure, a date or a policy. Mark an estimate as an estimate.
- If two sources disagree, show both. Do not average them.
- Never change an account, send a message or place an order. The owner does that.
- Leave customers' names, emails and addresses out of the report unless they are needed.

## Checked against

Read on December 23, 2026. Platforms change; open these if a rule matters.

- [Shopify: Find your sitemap](https://help.shopify.com/en/manual/promoting-marketing/seo/find-site-map)
- [Shopify: Edit robots.txt](https://help.shopify.com/en/manual/promoting-marketing/seo/editing-robots-txt)
- [Shopify: URL redirects](https://help.shopify.com/en/manual/online-store/menus-and-links/url-redirect)
- [Google: Web Vitals](https://web.dev/articles/vitals)
- [Google: Merchant listing data](https://developers.google.com/search/docs/appearance/structured-data/merchant-listing)
- [Google: Filtered pages](https://developers.google.com/search/docs/crawling-indexing/crawling-managing-faceted-navigation)

The same list to tick off by hand: https://www.tenpo.ai/playbooks/shopify-seo-audit
