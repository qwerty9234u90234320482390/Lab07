# Лабораторна робота №7 — functools та operator

**Варіант 11:** Складські запаси (sku, name, category, qty, price).

Конвеєр: завантаження → нормалізація → відбір наявних/дефіцитних позицій →
обчислення `inventory_value` → ранжування (↓ вартість, ↑ sku) → Top-N.
`reduce` рахує загальну вартість запасів; `StockItem` має `@total_ordering`.

## Структура
- `core.py` — `pipeline` (reduce), `partial`, `operator`, `rank_inventory`, `total_value`
- `loaders.py` — `load_inventory` на `singledispatch` (str / Path / файл / list; JSON і CSV)
- `models.py` — `StockItem` з `@total_ordering`
- `main.py` — демонстрація
- `tests/test_lab07.py` — pytest-тести
- `report/report.pdf` — звіт

## Запуск
```bash
pip install -r requirements.txt
python main.py
pytest
mypy core.py loaders.py models.py main.py
black --check . && ruff check .
```
