import io
import sys
from functools import partial, reduce
from operator import attrgetter, itemgetter, methodcaller, mul
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import (  # noqa: E402
    is_deficit,
    normalize,
    pipeline,
    rank_inventory,
    total_value,
)
from loaders import load_inventory  # noqa: E402
from models import StockItem  # noqa: E402

JSON_P = ROOT / "sample_data.json"
CSV_P = ROOT / "sample_data.csv"


def test_pipeline_order() -> None:
    assert pipeline(3, lambda x: x + 1, lambda x: x * 2, lambda x: x + 1) == 9


def test_reduce_initial() -> None:
    assert reduce(mul, [], 1) == 1


def test_partial() -> None:
    cube = partial(lambda b, exp: b**exp, exp=3)
    assert cube(2) == 8
    assert is_deficit(normalize(_row(qty="3")), threshold=5)
    assert not partial(is_deficit, threshold=2)(normalize(_row(qty="3")))


def _row(**kw: str) -> dict[str, str]:
    base = {"sku": " x-1 ", "name": " abc ", "category": "c", "qty": "5", "price": "2"}
    base.update(kw)
    return base


def test_operator() -> None:
    assert itemgetter("a", "b")({"a": 1, "b": 2}) == (1, 2)
    assert methodcaller("strip")("  x ") == "x"
    items = [StockItem("a", "A", "c", 1, 5.0), StockItem("b", "B", "c", 1, 1.0)]
    assert [i.sku for i in sorted(items, key=attrgetter("price"))] == ["b", "a"]


def test_normalize() -> None:
    i = normalize(_row())
    assert (i.sku, i.name, i.qty, i.price) == ("X-1", "Abc", 5, 2.0)


def test_singledispatch_all_sources() -> None:
    expected = load_inventory(JSON_P)
    assert len(expected) == 6
    assert load_inventory(str(JSON_P)) == expected
    assert load_inventory(JSON_P.read_text(encoding="utf-8")) == expected
    assert load_inventory(expected) == expected
    with open(JSON_P, encoding="utf-8") as f:
        assert load_inventory(f) == expected
    assert len(load_inventory(CSV_P)) == 6
    assert len(load_inventory(str(CSV_P))) == 6
    assert len(load_inventory(io.StringIO(CSV_P.read_text(encoding="utf-8")))) == 6
    assert len(load_inventory(CSV_P.read_text(encoding="utf-8"))) == 6


def test_dispatch_errors() -> None:
    with pytest.raises(TypeError):
        load_inventory(42)
    with pytest.raises(ValueError):
        load_inventory([1, 2])


def test_rank_inventory() -> None:
    top = rank_inventory(JSON_P, top=3)
    assert [i.sku for i in top] == ["C-300", "E-500", "A-100"]
    assert rank_inventory(CSV_P, top=3) == top


def test_deficit() -> None:
    skus = [i.sku for i in rank_inventory(JSON_P, top=10, only_deficit=True)]
    assert skus == ["C-300", "F-600", "B-200"]


def test_total_value() -> None:
    items = rank_inventory(JSON_P, top=100)
    assert total_value(items) == pytest.approx(4068.46, abs=0.01)
    assert total_value([]) == 0.0


def test_total_ordering() -> None:
    a = StockItem("a", "A", "c", 2, 5.0)  # 10
    b = StockItem("b", "B", "c", 1, 20.0)  # 20
    c = StockItem("c", "C", "c", 2, 5.0)  # 10, sku більший
    assert a < b and b > a and a <= b and b >= a
    assert a < c and a != c and a == StockItem("a", "X", "y", 2, 5.0)
    assert sorted([b, c, a]) == [a, c, b]
    assert max([a, b, c]) is b
    assert (a == 5) is False
    with pytest.raises(TypeError):
        a < 5  # noqa: B015
