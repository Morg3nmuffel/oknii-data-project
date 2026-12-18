"""Чтение CSV-файла с метеоритами."""

import csv
import sys
from pathlib import Path

# Чтобы русский текст правильно выводился в консоли Windows.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "source.csv"

# Числовые столбцы файла.
NUMBER_COLUMNS = ("mass", "lat", "long")


def parse_number(text):
    """Превращает строку в число, а 'NA' и пустую строку — в None."""
    text = text.strip()
    if text in ("", "NA"):
        return None
    return float(text)


def parse_year(text):
    """Год в файле — целое число или 'NA'."""
    value = parse_number(text)
    if value is None:
        return None
    return int(value)


def load_meteorites(path):
    """Читает CSV и возвращает список словарей (по одному на метеорит)."""
    meteorites = []
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        for row in reader:
            meteorite = {
                "name": row["name"],
                "name_type": row["name_type"],
                "class": row["class"],
                "fall": row["fall"],
                "year": parse_year(row["year"]),
            }
            for column in NUMBER_COLUMNS:
                meteorite[column] = parse_number(row[column])
            meteorites.append(meteorite)
    return meteorites


if __name__ == "__main__":
    meteorites = load_meteorites(DATA_PATH)
    print("Прочитано строк:", len(meteorites))
