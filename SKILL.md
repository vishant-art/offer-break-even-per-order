---
name: offer-break-even-per-order
description: Work out what each order leaves after shipping, COD, returns, product and gifts, and the sales / ad-spend ratio each offer needs to break even. Compares single-unit prices, packs, Buy 1 Get 1 and gift ladders, blends them by real buying mix, and turns the result into orders needed per block of ad spend. Use for "what's our break-even ROAS", "should we drop the price", "BOGO or a 2-pack", "price ladder", "is this offer profitable".
---

# Offer break-even per order

Every order carries a fixed cost before the product goes in the box: shipping, the COD fee, payment fees, packing and an allowance for returns. That fixed cost decides which offers make money. A lower single-unit price eats almost all the margin, while extra units inside the same order are cheap, because the fixed cost is paid once.

This skill prices each offer down to "money left to pay for ads", and from that the break-even ratio (store sales / ad spend) the ads must beat.

## When to use

- Before a price cut, a new pack, Buy 1 Get 1, or a free-gift ladder goes live.
- When someone quotes "our ROAS target" and nobody can say where the number came from.
- When ads look fine on ratio but the business is not making money.
- As the margin input for a growth plan (pair with [`revenue-target-growth-plan`](https://github.com/vishant-art/revenue-target-growth-plan)) or a creator commission (pair with [`creator-program-builder`](https://github.com/vishant-art/creator-program-builder)).

## Inputs you need

- **Fixed cost per order**: shipping (forward), COD fee or payment-gateway fee, packing, and a returns/RTO allowance (cancelled COD orders still cost forward and return shipping). If you only know the parts, add them.
- **Landed cost per unit**: making, packaging, inbound freight.
- **Gift cost** for each gift you add (a sample, a mask, a pouch).
- **The offers**: price, units in the order, gifts.
- **Buying mix**: what share of orders take each option. Use real order data from the last similar offer. If you have none, say so and show 80/20 and 60/40.
- **Tax**: whether the price includes GST/VAT. If it does, take costs off the net price (`--gst`).

If the brand will not share costs but will share its own break-even numbers for two offers with different unit counts, the script can solve for fixed cost and unit cost (`--calibrate`). Label the result as an estimate and ask the brand to confirm.

## Method

1. **Write the cost lines down with a source for each.** "Shipping 70 (courier invoice, Oct)", "COD fee 40", "RTO allowance 90 (25% of COD orders x return cost)". Unsourced numbers get the word "estimate" next to them on the page.
2. **List every offer the shopper can actually choose**, as the site shows it today and as proposed. Include the ones the ads still promise. In one account the ads still said Buy 1 Get 1 while the site had switched to a tier ladder, which spoiled the test.
3. **Run the script** for all offers at once:
   ```
   python3 scripts/breakeven.py --fixed 350 --unit-cost 110 \
     --offer "1 unit=899,1,0" --offer "2 units + gift=1399,2,60" \
     --offer "Buy 1 Get 1=899,2,0"
   ```
4. **Blend by buying mix.** A ladder's real break-even is the blend, not the best rung. Most first-time buyers take one unit; in one ladder test we ran, single units were the large majority of orders. Use `--mix`.
5. **Turn break-even into orders.** "Orders needed per 10,000 of ads" is the number a founder remembers. At 239 left per order you need 42 orders per 10,000; at 439 you need 23.
6. **Compare against the evidence you already have.** If the brand ran a similar offer before, put its daily orders and ratio next to the maths. A ladder with a better break-even can still lose to a simple Buy 1 Get 1 that sells several times as many orders. The maths says what each order leaves; past tests say how many orders you get.
7. **Recommend one option and a fallback, with a review date.** For example: "Option A while stock is short. Option B only if the lower entry price clearly brings more orders. Judge after 4-5 days on store sales / spend."
8. **Show it as a page** (see "What good output looks like"). `templates/offer-breakeven.html` is a starting layout.

## The rules, with the reason for each

- **Charge the fixed cost per order, never per unit.** Spreading shipping and COD across units makes single-unit offers look far better than they are.
- **Include returns and cancelled COD in the fixed cost.** On COD-heavy stores a large share of orders never get paid for, and each one still costs shipping both ways. Leaving it out flatters every offer.
- **Do not stack a percentage discount on the entry price.** A 10% cut on a 699 single drops the money left from 239 to 169 in the worked example: the break-even jumps from 2.9 to 3.7. Put the discount on the second and third unit instead.
- **Gifts belong to the bigger orders.** A 60 gift on a 2-unit order barely moves the break-even; the same gift on a 699 single takes a quarter of the 239 it leaves.
- **Break-even is the floor. The target sits above it.** Running at break-even makes no profit, and agency fees, creative and salaries are not in these costs. Agree a target ratio with the founder (for example break-even + 0.5) and say what it pays for.
- **Recalculate when costs change.** Courier rate changes, a new gift, or a move to prepaid-only changes every row.
- **Use one currency and one tax treatment for every row.** Mixing gross prices with net costs is the most common silent error.

## Common traps

- Quoting Meta's ROAS against a store break-even. Use store sales / ad spend for both sides.
- Using the list price when most orders use a coupon. Use the price actually paid.
- Forgetting the free unit in Buy 1 Get 1 costs a full unit cost.
- Letting a "Most popular" badge sit on an option almost nobody buys. It misleads the shopper and the mix.
- Treating calibrated costs as facts. They are a back-solve from two numbers; one wrong input moves both.

## Worked example

Example brand (made up): a skincare brand selling one hero cream. Fixed cost per order 350 (shipping 70, COD and payment 60, packing 30, returns and RTO allowance 190). Unit cost 110.

| Offer | Price | Left for ads | Break-even | Orders per 10,000 of ads |
|---|---|---|---|---|
| 1 unit | 899 | 439 | 2.05 | 23 |
| 1 unit at a lower price | 699 | 239 | 2.92 | 42 |
| 699 less 10% | 629 | 169 | 3.72 | 59 |
| 2 units + 60 gift | 1,399 | 769 | 1.82 | 13 |
| 3 units + 120 gifts | 1,899 | 1,099 | 1.73 | 9 |
| Buy 1 Get 1 | 899 | 329 | 2.73 | 30 |

Blend at 80% single, 20% two-pack: average order 999, left 505, break-even 1.98.

Read-out: dropping the single price from 899 to 699 almost doubles the orders the ads must bring for the same profit. Packs lower the break-even. Buy 1 Get 1 needs 2.73, so it only works if it brings far more orders, which the brand's last Buy 1 Get 1 week did. Recommendation: keep 899 as the entry, push the 2-unit pack in ads, review after 5 days.

## What good output looks like

A one-screen section a founder can read in a meeting:
- One line on why: "Every order costs about 350 before the product."
- One stacked bar per offer: fixed cost, product, gifts, left for ads, with the break-even ratio at the end of the row. Colour the rows above the account's current ratio as a warning.
- Three big numbers: orders needed per 10,000 of ads for the main options.
- The recommendation and the date it will be judged.
- A footnote listing every cost line, its source, and which ones are estimates to confirm.

Files: `scripts/breakeven.py` (run with `--help`), `templates/offer-breakeven.html` (static page with placeholder numbers).
