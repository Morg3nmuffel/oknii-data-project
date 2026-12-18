"""Чтение CSV-файла с продажами видеоигр."""

import csv
import sys
from pathlib import Path

# Чтобы русский текст правильно выводился в консоли Windows.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "source.csv"

# Числовые столбцы файла: имя в CSV -> имя в словаре.
SALES_COLUMNS = {
    "NA_Sales": "na_sales",
    "EU_Sales": "eu_sales",
    "JP_Sales": "jp_sales",
    "Other_Sales": "other_sales",
    "Global_Sales": "global_sales",
}


def load_games(path):
    """Читает CSV и возвращает список словарей (по одному на игру)."""
    games = []
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        for row in reader:
            # В столбце Year у части строк стоит N/A.
            year = None
            if row["Year"] not in ("N/A", ""):
                year = int(row["Year"])

            game = {
                "rank": int(row["Rank"]),
                "name": row["Name"],
                "platform": row["Platform"],
                "year": year,
                "genre": row["Genre"],
                "publisher": row["Publisher"],
            }
            for csv_name, dict_name in SALES_COLUMNS.items():
                game[dict_name] = float(row[csv_name])
            games.append(game)
    return games


if __name__ == "__main__":
    games = load_games(DATA_PATH)
    print("Прочитано строк:", len(games))
