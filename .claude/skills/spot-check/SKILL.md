---
name: spot-check
description: Verify a random sample of the meal picker's nutrition figures and prices against shop and restaurant sources. Use when the user asks for a spot check, or to check, verify or audit list entries.
---

# Spot check

1. Pull the latest default branch (the live site commits `lists.json` there).
2. Run `python3 tools/spotcheck.py scan` (errors findable without a source) and
   `python3 tools/spotcheck.py sample` (about 5% of each of the five lists, minimum 3, unchecked rows first).
3. Verify each sampled row using the conventions below.
4. Ask the user, in one batch, about rows whose product or construction is unclear. Add lasting answers to this file.
5. Report which look good and which need editing: old row, corrected row, reason, source link.
   Keep "could not verify" separate; never present it as OK.
6. Edit `lists.json` only after the user approves. Pull again first, change only those rows, keep valid JSON.
7. Log every sampled row with `python3 tools/spotcheck.py record FILE`. For a corrected row, log the NEW text
   (an edited row that doesn't match its log entry counts as unchecked). Commit `checks.json`.

## Conventions (from the user)

- Columns: name, calories_kcal, sat_fat_g, sugars_g, salt_g, price_gbp, shop.
- Shop "other" means available at both Tesco and Sainsbury's.
- A row is normally a whole pack, sometimes a half or other fraction. If it doesn't fit, try scaling;
  the same factor must fit calories, nutrition and price.
- Some items, including "with spread" / "with olive oil", include one portion of olive spread or olive oil.
  Olive oil: 120 kcal, 2g sat fat, 0g sugar, 0.01g salt. Olive spread: 38 kcal, 1.1g sat fat, 0.1g sugar, 0.11g salt.
  Both are free. Subtract them before comparing with the pack.

## Matching

- Suggested tolerance: 5% on calories; the larger of 10% or 0.2g on nutrients; the larger of 5p or 5% on price.
- Match the exact product and pack size. Search summaries mix up similar products, so cite the product page
  and call a row unverified if the match is unsure.
- Direct access to Tesco, Sainsbury's and Open Food Facts was refused (Jan 2027): use web search, don't work
  around the block. Trolley.co.uk loads and lists prices by shop (and Clubcard prices), but no nutrition.

## Fast food construction

Not yet recorded. Ask the user how their Domino's, Pizza Hut, Subway and Wetherspoon orders are built
(toppings, cheese, sauces, dips, which deal prices) and write the answers here before judging those rows.
