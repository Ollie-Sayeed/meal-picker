---
name: spot-check
description: Verify a random sample of the meal picker's nutrition figures and prices against shop and restaurant sources. Use when the user asks for a spot check, or to check, verify or audit list entries.
---

# Spot check

1. Pull the latest default branch (the live site commits `lists.json` there).
2. Run `python3 tools/spotcheck.py sample` (about 5% of each of the five lists, minimum 3, unchecked rows first).
   The main aim is catching recipe changes and price rises. Broken rows and typos are low priority: deal with them
   when they come up in a sample. Don't report `scan` output unless the user asks for it.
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

## Fast food construction (from the user)

- **Domino's pizzas:** always extra sauce, no cheese, garlic spread and herbs. Individual pizza rows include a dip
  (half pizzas are exactly half of the whole row).
- **Domino's lunch deals:** not simply personal pizza + side, because the dips differ. With garlic dippers: one garlic
  and herb dip. With wedges: one BBQ dip. With fries: no dip (user's belief).
  The stored rows fit this exactly: deal = personal classic pizza row - 169 kcal, 1.3g sat fat, 0.4g sugar, 0.2g salt
  + side row. That difference is the implied pizza dip; the dippers and wedges side rows already include theirs.
  If one of these rows changes, check the related ones.
- **Pizza Hut:** the plant-based cheese pizzas, unchanged from the menu.
- **Wetherspoon:** basic menu prices. Mains come with a drink at a single price (user thinks there is no cheaper
  drink-free price).
- **Subway:** basic unmodified sandwich of each type from the website. A slight underestimate is accepted.
- **Domino's and Pizza Hut prices:** branch-specific deals at Hoddesdon, never regular menu prices. Don't judge them
  against menu prices. Check nutrition as usual, and list any sampled rows for the user to check the price manually.
  Until they reply, log the row as `unverified` with a note saying what was checked.
