"""Демонстрація лабораторної роботи №7 (варіант 11: складські запаси)."""

import io
from pathlib import Path

from core import rank_inventory, total_value
from loaders import load_inventory

BASE = Path(__file__).parent


def main() -> None:
    json_path = BASE / "sample_data.json"
    csv_path = BASE / "sample_data.csv"

    print("Top-3 за вартістю запасів:")
    for item in rank_inventory(json_path, top=3):
        print(f"  {item.sku:8} {item.name:18} {item.inventory_value:>10.2f}")

    print("\nДефіцитні позиції (qty < 10):")
    for item in rank_inventory(csv_path, top=5, only_deficit=True):
        print(f"  {item.sku:8} {item.name:18} qty={item.qty}")

    everything = rank_inventory(json_path, top=100)
    print(f"\nЗагальна вартість запасів: {total_value(everything):.2f}")

    sources = [
        json_path.read_text(encoding="utf-8"),
        str(json_path),
        json_path,
        csv_path,
        str(csv_path),
        io.StringIO(csv_path.read_text(encoding="utf-8")),
        load_inventory(json_path),
    ]
    sizes = {len(load_inventory(s)) for s in sources}
    print(f"Кількість записів з усіх джерел однакова: {sizes}")


if __name__ == "__main__":
    main()
