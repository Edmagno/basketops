"""BasketOps v1: single-period store/item assignment.

Exact solver for the simplified model by enumerating store subsets:
for each subset of stores, every item is bought at its cheapest store
in the subset (or left short, paying the shortage penalty), and the
subset is feasible when each used store meets its minimum order.
Household scale (a handful of stores) makes enumeration trivial;
the full multi-day MIP with shelf-life windows lives in docs/model.md
and will be solved with OR-Tools/PuLP.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field


@dataclass
class Item:
    name: str
    demand: int
    stock: int = 0
    shortage_penalty: float = 50.0

    @property
    def need(self) -> int:
        return max(0, self.demand - self.stock)


@dataclass
class Store:
    name: str
    fee: float = 0.0  # delivery fee or trip cost of using the store once
    min_order: float = 0.0


@dataclass
class Solution:
    total_cost: float
    stores_used: list[str]
    purchases: dict[str, dict[str, int]] = field(default_factory=dict)  # store -> item -> qty
    shortages: dict[str, int] = field(default_factory=dict)


def solve(
    items: list[Item],
    stores: list[Store],
    prices: dict[tuple[str, str], float],
    budget: float | None = None,
) -> Solution:
    """Return the minimum-cost plan.

    prices maps (item_name, store_name) -> unit price; a missing key
    means the store does not sell that item.
    """
    best: Solution | None = None
    for r in range(len(stores) + 1):
        for subset in itertools.combinations(stores, r):
            purchases: dict[str, dict[str, int]] = {s.name: {} for s in subset}
            shortages: dict[str, int] = {}
            cost = sum(s.fee for s in subset)
            for item in items:
                if item.need == 0:
                    continue
                options = [
                    (prices[(item.name, s.name)], s.name)
                    for s in subset
                    if (item.name, s.name) in prices
                ]
                if not options:
                    shortages[item.name] = item.need
                    cost += item.shortage_penalty * item.need
                    continue
                unit_price, store_name = min(options)
                purchases[store_name][item.name] = item.need
                cost += unit_price * item.need
            # Minimum order per used store
            feasible = True
            for s in subset:
                subtotal = sum(
                    prices[(name, s.name)] * qty
                    for name, qty in purchases[s.name].items()
                )
                if purchases[s.name] and subtotal < s.min_order:
                    feasible = False
                    break
            if not feasible:
                continue
            if budget is not None and cost > budget:
                continue
            used = [s.name for s in subset if purchases[s.name]]
            # Fees of stores in the subset that ended up unused should not count:
            # recompute cost with only the stores actually used.
            unused_fees = sum(s.fee for s in subset if not purchases[s.name])
            cost -= unused_fees
            purchases = {k: v for k, v in purchases.items() if v}
            if best is None or cost < best.total_cost:
                best = Solution(
                    total_cost=round(cost, 2),
                    stores_used=used,
                    purchases=purchases,
                    shortages=shortages,
                )
    if best is None:
        raise ValueError("No feasible plan within the given budget")
    return best
