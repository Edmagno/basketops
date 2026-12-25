import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from basketops import Item, Store, solve


def test_fee_can_outweigh_cheaper_prices():
    items = [Item("milk", demand=2)]
    stores = [Store("near", fee=0), Store("far", fee=20)]
    prices = {("milk", "near"): 6.0, ("milk", "far"): 5.0}
    sol = solve(items, stores, prices)
    assert sol.stores_used == ["near"]
    assert sol.total_cost == 12.0


def test_min_order_blocks_small_online_basket():
    items = [Item("coffee", demand=1)]
    stores = [Store("online", fee=10, min_order=80), Store("market", fee=0)]
    prices = {("coffee", "online"): 15.0, ("coffee", "market"): 19.0}
    sol = solve(items, stores, prices)
    assert sol.stores_used == ["market"]


def test_stock_reduces_need_and_shortage_is_penalized():
    items = [Item("rice", demand=2, stock=2), Item("saffron", demand=1)]
    stores = [Store("market", fee=0)]
    prices = {("rice", "market"): 25.0}
    sol = solve(items, stores, prices)
    assert sol.purchases == {}
    assert sol.shortages == {"saffron": 1}
    assert sol.total_cost == 50.0
