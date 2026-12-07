# Courier Ops

**The fleet average is not your pocket.**

Pet-project showcase for a car courier who takes jobs from a delivery aggregator through a fleet. Own facts from the shift, then a model that does not pretend gross earnings are the money left.

Public-safe on purpose. Not a product for sale. No production data.

## One-liner

A personal shift record for a courier who cannot trust fleet averages: odometer, order screens, fuel, and a wallet remainder that is a different fact from gross earnings.

## Problem

The fleet dashboard and the aggregator's driver app are built around totals and averages. They do not answer the questions that decide whether a shift was worth driving:

- What did the odometer do?
- What did each order screen say at the time?
- What did fuel cost that day?
- After the shift, what is left — and does it match the wallet?

Those are different numbers. An average across the fleet hides the gap.

The author already keeps a private ritual for this: a Telegram bot that collects facts on the line, and a calculator. That stack is the reason for this showcase. It is not copied here.

## What this repo is

A public slice you can read in about a minute, for a [Grok for Builders](https://grok.com/builders) application:

- this README;
- a one-page landing in `site/`;
- a short flow note in `docs/ARCHITECTURE.md`;
- a tiny calculator on two synthetic DEMO days.

## What this repo is not

- Not the private ledger, bot token, screenshots, or balances.
- Not a product for sale, a marketplace, or a tool "for every courier."
- Not an official aggregator tariff. The demo commission is an illustrative placeholder.
- Not a native app. A thin capture client is only a later idea.

## Product direction

1. **Line ritual.** Write down odometer, order screens, fuel, and a reconcile while the shift is still fresh.
2. **Model.** Add the order screens, subtract fuel and the wallet change. That observed gap is the check. A commission rate is only a what-if on top, not a fee the shift recorded.
3. **Later.** A thin capture client that writes into the same facts. Not started. Not a heavy mobile app.

## Why Grok for Builders

One next step. This repository does not call the Grok API.

A messy note at the end of a shift becomes a list of events. The demo math shows the observed gap. Grok says, in one sentence, that the numbers disagree and that it cannot see why.

A Grok bot, or a thin capture client, would come after that. Neither is started here. The private Telegram collector is only the habit this idea came from.

## Demo

From the repo root, on the Python you want to use:

```bash
python -m pip install -e ".[dev]"
python -m courier_ops
```

That prints two synthetic days from `fixtures/demo/shifts.json`. The file is labeled `DEMO`. Amounts are demo units. Each day has order-screen amounts, fuel, and a wallet delta. There is no pre-baked gross.

Observed gap = screens total − fuel − wallet delta. `commission_rate_bps` is 500 (5.00%). The report prints it as a what-if: how much of the gap that placeholder rate would cover. It is not an observed fee and not an official aggregator tariff.

The landing is separate from the numbers. Open `site/index.html` (`start site/index.html` on Windows). The GitHub button points at the public repo.

Checks, same interpreter:

```bash
ruff check .
pytest -q
```

## Privacy

Do not add real shifts, receipt photos, tokens, `.env`, or `events.jsonl` from the private stack. `.gitignore` blocks those paths. The only shifts in the repo are synthetic round numbers labeled DEMO.

## Layout

| Path | Role |
| --- | --- |
| `site/` | Landing page |
| `docs/APPLICATION.md` | Builders form draft |
| `docs/ARCHITECTURE.md` | Flow: ritual → events → pocket |
| `fixtures/demo/` | Two synthetic shift days, labeled DEMO |
| `src/courier_ops/` | Illustrative calculator |
| `tests/` | Tests for that calculator |

## License

MIT. Personal pet project.
