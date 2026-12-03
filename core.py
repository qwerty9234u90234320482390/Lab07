"""Конвеєр partial + reduce + operator для складських запасів."""

from __future__ import annotations

from functools import partial, reduce
from operator import add, itemgetter, methodcaller
from typing import Any, Callable, Iterable

from loaders import load_inventory
from models import StockItem

Record = dict[str, Any]

get_sku, get_name, get_category = (
    itemgetter("sku"),
    itemgetter("name"),
    itemgetter("category"),
)
get_qty, get_price = itemgetter("qty"), itemgetter("price")
strip, title, upper = (
    methodcaller("strip"),
    methodcaller("title"),
    methodcaller("upper"),
)


def pipeline(value: Any, *funcs: Callable[[Any], Any]) -> Any:
    """Пропускає значення крізь функції послідовно (через reduce)."""
    return reduce(lambda acc, f: f(acc), funcs, value)


def mapf(fn: Callable[[Any], Any]) -> Callable[[Iterable[Any]], Any]:
    return partial(map, fn)


def filt(pred: Callable[[Any], bool]) -> Callable[[Iterable[Any]], Any]:
    return partial(filter, pred)


def normalize(r: Record) -> StockItem:
    return StockItem(
        sku=upper(strip(get_sku(r))),
        name=title(strip(get_name(r))),
        category=title(strip(get_category(r))),
        qty=int(get_qty(r)),
        price=float(get_price(r)),
    )


def in_stock(item: StockItem) -> bool:
    return item.qty > 0


def is_deficit(item: StockItem, threshold: int) -> bool:
    return 0 < item.qty < threshold


def total_value(items: Iterable[StockItem]) -> float:
    """Загальна вартість запасів через reduce (початкове значення 0.0)."""
    return round(
        reduce(add, map(lambda i: i.inventory_value, items), 0.0), 2
    )


def top_n(n: int) -> Callable[[Iterable[Any]], list[Any]]:
    return lambda it: list(it)[:n]


def rank_inventory(
    src: Any, top: int = 3, only_deficit: bool = False, threshold: int = 10
) -> list[StockItem]:
    """Завантажити → нормалізувати → відфільтрувати → ранжувати → Top-N."""
    keep = partial(is_deficit, threshold=threshold) if only_deficit else in_stock
    return pipeline(  # type: ignore[no-any-return]
        src,
        load_inventory,
        mapf(normalize),
        filt(keep),
        list,
        partial(sorted, key=lambda i: (-i.inventory_value, i.sku)),
        top_n(top),
    )
