"""Модель предметної області: складські запаси (варіант 11)."""

from __future__ import annotations

from dataclasses import dataclass
from functools import total_ordering
from typing import Any


@total_ordering
@dataclass(frozen=True, eq=False)
class StockItem:
    """Складська позиція; порядок: inventory_value, qty, sku."""

    sku: str
    name: str
    category: str
    qty: int
    price: float

    @property
    def inventory_value(self) -> float:
        return round(self.qty * self.price, 2)

    def _key(self) -> tuple[float, int, str]:
        return (self.inventory_value, self.qty, self.sku)

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, StockItem):
            return NotImplemented
        return self._key() == other._key()

    def __lt__(self, other: Any) -> bool:
        if not isinstance(other, StockItem):
            return NotImplemented
        return self._key() < other._key()

    def __hash__(self) -> int:
        return hash(self._key())
