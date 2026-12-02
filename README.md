# offer-break-even-per-order

Works out what each offer leaves per order after costs, and the sales-to-ad-spend ratio it needs to break even.

A Claude Code skill. It is part of [cosmisk-skills](https://github.com/vishant-art/cosmisk-skills), a set of skills for running Meta ads for D2C brands. The lessons come from Smashed, our performance marketing agency. Published by [Cosmisk](https://cosmisk.com).

## Install

```bash
git clone https://github.com/vishant-art/offer-break-even-per-order ~/.claude/skills/offer-break-even-per-order
```

Start a new Claude Code session and the skill loads. To use it in one project only, clone it into that project's `.claude/skills/` folder.

## Needs

- Python 3 (standard library only).
- Your costs: fixed cost per order (shipping, COD or payment fee, packing, returns allowance) and landed cost per unit. The skill makes no API calls.
- A browser to open `templates/offer-breakeven.html` if you want the page layout.

## First run

```bash
cd ~/.claude/skills/offer-break-even-per-order
python3 scripts/breakeven.py --fixed 350 --unit-cost 110 --offer "1 unit=899,1,0" --offer "1 unit at 699=699,1,0" --offer "2 units=1399,2,60" --offer "Buy 1 Get 1=899,2,0" --mix "1 unit:0.8,2 units:0.2"
```

You should see one row per offer: 899 leaves 439 (break-even 2.05, 23 orders per 10,000 of ads), 699 leaves 239 (2.92, 42 orders), the 2-unit pack leaves 769 (1.82, 13 orders), Buy 1 Get 1 leaves 329 (2.73, 30 orders), then "Blended ladder ... average order 999, left 505, break-even 1.98". Then put in your own costs and prices. In Claude Code, say "work out the break-even ROAS for each of our offers".

## Inside

- `SKILL.md`: the method and the rules, with the reason for each.
- `scripts/`: helper scripts. Run any of them with `--help` first.

## Use with care

Read the rules in SKILL.md and check what Claude produces before you use it. Example numbers are labelled as examples. Nothing here promises a result.

## Licence

MIT. See [LICENSE](LICENSE).
