# Architecture

The landing draws this flow. Nothing in the repo calls an API.

```mermaid
flowchart TD
  odo[Odometer] --> screens[Order screens]
  screens --> fuel[Fuel]
  fuel --> reconcile[Reconcile]
  reconcile --> earnings[Earnings]
  reconcile --> wallet[Wallet]
```

Earnings and the wallet stay on separate branches. The demo adds the order screens, then subtracts fuel and the wallet delta. That observed gap is the result. `commission_rate_bps` in the fixture is a what-if applied after the gap. It is not an observed fee and not an official aggregator rate.

Out of scope: the private Telegram bot, tokens, real events, a native app, Grok API calls.
