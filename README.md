# BasketOps 🛒

Supermarket purchase optimization with **operations research**: decide *what* to buy, *where*, *when* and *how much*, minimizing the real total cost — products + delivery fees + trips + waste + stockouts — under shelf-life, stock, consumption and budget constraints.

> The cheapest item is not always the cheapest decision: a lower price in a store that requires an extra trip, a delivery fee, or buying more perishables than you can consume before they expire can easily cost more overall. BasketOps models that trade-off explicitly.

## Status

Early stage, built in phases:

| Phase | Deliverable | Theory |
|---|---|---|
| 1. Dashboard | Private spending dashboard (prices, categories, insights) — live behind authentication, not in this repo | Descriptive statistics |
| 2. Data collection | Prices from multiple stores (physical + online), typical shelf life per category, weekly consumption | — |
| 3. Optimizer v1 | Where to buy each item this week | Mathematical modeling + mixed-integer programming (MIP) |
| 4. Scenarios | Cheapest × fewest trips × least waste | Sensitivity analysis, shadow prices |
| 5. Uncertainty | Variable consumption/prices, rolling horizon | Stochastic / robust optimization, Monte Carlo |

## The model (v1 sketch)

**Decision variables**

- `x[i, s, d]` ∈ ℤ≥0 — quantity of item `i` bought at store `s` on day `d`
- `y[s, d]` ∈ {0, 1} — whether store `s` is used on day `d` (activates delivery fee / trip cost / minimum order)

**Objective** — minimize total cost:

```
Σ price[i, s] · x[i, s, d]          (products)
+ Σ fee[s] · y[s, d]                (delivery fees / trip cost)
+ waste penalty                     (perishables expiring before consumption)
+ stockout penalty                  (running out of an item)
```

**Constraints**

- Demand/consumption coverage per item over the horizon, given current stock
- Shelf life: an item bought on day `d` must be consumed by `d + shelf_life[i]`
- Minimum order value per store-day when `y[s, d] = 1`
- Days the shopper is willing to go to a physical store; delivery lead times for online stores
- Budget cap for the period

Solved with a free MIP solver ([OR-Tools](https://developers.google.com/optimization) CP-SAT or PuLP/CBC).

See [`docs/model.md`](docs/model.md) for the full formulation and [`docs/rota-de-estudo.md`](docs/rota-de-estudo.md) for the operations-research study route behind this project (in Portuguese).

## Data policy

This repository is public, so it contains **only synthetic/sample data** (`data/sample_*.csv`). Real purchase history, receipts and personal consumption data stay private and are never committed here — see `.gitignore`.

## Layout

```
docs/     model formulation and study route
src/      optimizer code (Python)
data/     sample data only
tests/    model tests
```
