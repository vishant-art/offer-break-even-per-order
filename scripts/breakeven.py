#!/usr/bin/env python3
"""What each order leaves after costs, and the break-even sales / ad-spend ratio.

For every offer (price, units in the order, gift cost) it prints:
  - fixed cost per order (shipping, COD fee, payment fee, packing, return allowance)
  - product cost (units x unit cost)
  - gift cost and optional affiliate commission
  - money left to pay for ads
  - break-even ratio = price / money left   (sales / ad spend needed to break even)
  - orders needed per --spend of ads just to break even

Optional:
  --mix      weights for a blended ladder ("1 unit:0.8,2 units:0.2")
  --gst      price includes this tax %; costs are taken off the net price
  --calibrate  solve fixed cost and unit cost from two offers whose
               break-even ratio you already know (e.g. from the brand's finance team)

Examples:
  python3 breakeven.py --fixed 350 --unit-cost 110 \\
      --offer "1 unit=899,1,0" --offer "1 unit at 699=699,1,0" \\
      --offer "2 units + gift=1399,2,60" --offer "Buy 1 Get 1=899,2,0"

  python3 breakeven.py --fixed 350 --unit-cost 110 \\
      --offer "1 unit=899,1,0" --offer "2 units=1399,2,60" \\
      --mix "1 unit:0.8,2 units:0.2"

  python3 breakeven.py --calibrate "899,1,2.05" --calibrate "899,2,2.73"

Standard library only. All numbers are in one currency; the script does not care which.
"""
import argparse
import sys


def parse_offer(s):
    try:
        label, rest = s.split("=", 1)
        parts = [p.strip() for p in rest.split(",")]
        price = float(parts[0])
        units = float(parts[1]) if len(parts) > 1 else 1.0
        gift = float(parts[2]) if len(parts) > 2 else 0.0
        return label.strip(), price, units, gift
    except (ValueError, IndexError):
        sys.exit(f"Bad --offer '{s}'. Use \"label=price,units,gift_cost\".")


def calibrate(rows):
    # left = price / be ; left = price - fixed - units*u  (gift assumed 0 here)
    (p1, n1, b1), (p2, n2, b2) = rows
    l1, l2 = p1 / b1, p2 / b2
    if n1 == n2:
        sys.exit("Calibration needs two offers with different unit counts.")
    # p1 - l1 = F + n1*u ; p2 - l2 = F + n2*u
    u = ((p2 - l2) - (p1 - l1)) / (n2 - n1)
    f = (p1 - l1) - n1 * u
    return f, u


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fixed", type=float, help="cost every order carries, whatever is in it")
    ap.add_argument("--unit-cost", type=float, help="landed cost of one unit")
    ap.add_argument("--offer", action="append", default=[], help='"label=price,units,gift_cost"')
    ap.add_argument("--mix", help='blend weights, e.g. "1 unit:0.8,2 units:0.2"')
    ap.add_argument("--gst", type=float, default=0.0, help="tax %% included in the price (0 if costs are already gross)")
    ap.add_argument("--commission", type=float, default=0.0, help="affiliate commission %% of price, if the order came through a creator link")
    ap.add_argument("--spend", type=float, default=10000, help="ad spend block for the orders-needed column (default 10000)")
    ap.add_argument("--calibrate", action="append", default=[], help='"price,units,known_break_even" (give two)')
    a = ap.parse_args()

    if a.calibrate:
        if len(a.calibrate) != 2:
            sys.exit("Give exactly two --calibrate rows.")
        rows = []
        for c in a.calibrate:
            try:
                p, n, b = (float(x) for x in c.split(","))
            except ValueError:
                sys.exit(f"Bad --calibrate '{c}'. Use \"price,units,known_break_even\".")
            if b <= 0:
                sys.exit("Break-even in --calibrate must be above 0.")
            rows.append((p, n, b))
        f, u = calibrate(rows)
        print(f"Estimated fixed cost per order: {f:,.0f}")
        print(f"Estimated cost per unit:        {u:,.0f}")
        print("These are estimates from two break-evens. Confirm with the brand's real costs.")
        if not a.offer:
            return
        a.fixed = a.fixed if a.fixed is not None else f
        a.unit_cost = a.unit_cost if a.unit_cost is not None else u

    if not a.offer:
        ap.print_help()
        return
    if a.fixed is None or a.unit_cost is None:
        sys.exit("Need --fixed and --unit-cost (or two --calibrate rows).")

    rows = []
    for o in a.offer:
        label, price, units, gift = parse_offer(o)
        net = price / (1 + a.gst / 100)
        product = units * a.unit_cost
        comm = price * a.commission / 100
        left = net - a.fixed - product - gift - comm
        be = price / left if left > 0 else float("inf")
        need = a.spend / left if left > 0 else float("inf")
        rows.append((label, price, net, product, gift, comm, left, be, need))

    w = max(len(r[0]) for r in rows) + 2
    # Whole numbers for rupee-sized prices; two decimals for small prices such as 29.50 dollars.
    d = 2 if any(r[1] != int(r[1]) or r[1] < 100 for r in rows) else 0
    head = f"{'Offer':<{w}}{'Price':>9}{'Net':>9}{'Fixed':>8}{'Product':>9}{'Gifts':>7}{'Comm.':>7}{'Left':>8}{'B/E':>7}{'Orders/' + format(a.spend, ',.0f'):>15}"
    print(head)
    print("-" * len(head))
    for label, price, net, product, gift, comm, left, be, need in rows:
        be_s = f"{be:.2f}" if be != float("inf") else "never"
        need_s = f"{need:,.0f}" if need != float("inf") else "-"
        flag = "  <- loses money on every order" if left <= 0 else ""
        print(f"{label:<{w}}{price:>9,.{d}f}{net:>9,.{d}f}{a.fixed:>8,.{d}f}{product:>9,.{d}f}{gift:>7,.{d}f}{comm:>7,.{d}f}{left:>8,.{d}f}{be_s:>7}{need_s:>15}{flag}")

    if a.mix:
        weights = {}
        for part in a.mix.split(","):
            try:
                k, v = part.rsplit(":", 1)
                weights[k.strip()] = float(v)
            except ValueError:
                sys.exit(f"Bad --mix part '{part}'. Use \"label:weight,label:weight\".")
        by = {r[0]: r for r in rows}
        missing = [k for k in weights if k not in by]
        if missing:
            sys.exit(f"--mix names not found in offers: {missing}")
        tot = sum(weights.values())
        if tot <= 0:
            sys.exit("--mix weights must add up to more than 0.")
        sales = sum(by[k][1] * v for k, v in weights.items()) / tot
        left = sum(by[k][6] * v for k, v in weights.items()) / tot
        print()
        print(f"Blended ladder ({a.mix}): average order {sales:,.{d}f}, left {left:,.{d}f}, "
              f"break-even {sales / left:.2f}" if left > 0 else "Blended ladder loses money.")


if __name__ == "__main__":
    main()
