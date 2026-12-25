# BasketOps — model formulation

## Sets

- `I` — items (products or product categories)
- `S` — stores (physical and online)
- `D` — days in the planning horizon (typically one week)

## Parameters

- `price[i, s]` — unit price of item `i` at store `s` (missing = not sold there)
- `fee[s]` — fixed cost of using store `s` on a day: delivery fee (online) or trip cost/time value (physical)
- `min_order[s]` — minimum order value to use store `s` (0 for physical stores)
- `demand[i]` — units of item `i` consumed over the horizon
- `stock[i]` — units already at home
- `shelf_life[i]` — days item `i` stays good after purchase
- `budget` — spending cap for the period
- `open[s, d]` — whether store `s` can be used on day `d` (shopper availability / delivery lead time)

## Variables

- `x[i, s, d]` ∈ ℤ≥0 — quantity of item `i` bought at store `s` on day `d`
- `y[s, d]` ∈ {0, 1} — store `s` is used on day `d`
- `waste[i]` ∈ ℤ≥0 — units of item `i` expiring unconsumed
- `shortage[i]` ∈ ℤ≥0 — units of demand not covered

## Objective

Minimize:

```
Σ_{i,s,d} price[i,s] · x[i,s,d]
+ Σ_{s,d} fee[s] · y[s,d]
+ Σ_i waste_penalty[i] · waste[i]
+ Σ_i shortage_penalty[i] · shortage[i]
```

## Constraints

1. **Coverage:** `stock[i] + Σ_{s,d} x[i,s,d] + shortage[i] - waste[i] = demand[i]`
2. **Shelf life:** purchases of perishable `i` on day `d` cannot exceed consumption from `d` to `d + shelf_life[i]` (implemented with cumulative consumption windows in the full model; v1 uses a simpler per-item cap).
3. **Store activation:** `x[i,s,d] ≤ M · y[s,d]` for all `i` (big-M), and `y[s,d] ≤ open[s,d]`.
4. **Minimum order:** `Σ_i price[i,s] · x[i,s,d] ≥ min_order[s] · y[s,d]`.
5. **Budget:** `Σ_{i,s,d} price[i,s] · x[i,s,d] + Σ_{s,d} fee[s] · y[s,d] ≤ budget`.

## Notes

- This is a **mixed-integer program (MIP)**: binary store-use decisions plus integer quantities. NP-hard in general, but tiny at household scale — a free solver (OR-Tools CP-SAT, CBC via PuLP) solves it exactly in milliseconds.
- **Shadow prices** from the LP relaxation answer practical questions, e.g. how much an extra shopping day or a higher budget would save.
- Scenarios (cheapest / fewest trips / least waste) are produced by re-weighting `fee[s]` and the penalties, not by changing the model.
- Later phases add uncertainty: stochastic demand/prices, robust constraints, and a rolling horizon re-optimized weekly.
