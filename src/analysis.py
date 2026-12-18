"""Анализ метеоритов: расчёты по CSV, NumPy и графики."""

import sys

import numpy as np

from load_data import BASE_DIR, DATA_PATH, load_meteorites

# Чтобы русский текст правильно выводился в консоли Windows.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RESULTS_DIR = BASE_DIR / "results"
CHARTS_DIR = BASE_DIR / "charts"

# Период для разбивки по годам: в эти годы укладывается почти 98% записей
# с известным годом (ранние века и опечатка 2101 года не показываем).
YEAR_START = 1900
YEAR_END = 2013


def format_number(value, digits=2):
    """Форматирует число: 1234.5 -> '1 234,50'."""
    text = f"{value:,.{digits}f}"
    return text.replace(",", " ").replace(".", ",")


def count_rows(meteorites):
    """Сколько строк прочитано из файла."""
    return len(meteorites)


def total_mass(meteorites):
    """Общая масса всех метеоритов в граммах (строки без массы пропускаем)."""
    return sum(m["mass"] for m in meteorites if m["mass"] is not None)


def mass_by_category(meteorites, key):
    """Суммарная масса по категориям (например, по классам метеоритов)."""
    totals = {}
    for meteorite in meteorites:
        if meteorite["mass"] is None:
            continue
        category = meteorite[key]
        totals[category] = totals.get(category, 0.0) + meteorite["mass"]
    return totals


def count_by_category(meteorites, key):
    """Число метеоритов по категориям."""
    counts = {}
    for meteorite in meteorites:
        category = meteorite[key]
        counts[category] = counts.get(category, 0) + 1
    return counts


def top_category(totals):
    """Категория с самым большим значением."""
    return max(totals, key=totals.get)


def counts_by_year(meteorites, start_year=YEAR_START, end_year=YEAR_END):
    """Число метеоритов по годам за выбранный период."""
    counts = {}
    for meteorite in meteorites:
        year = meteorite["year"]
        if year is None or year < start_year or year > end_year:
            continue
        counts[year] = counts.get(year, 0) + 1
    return dict(sorted(counts.items()))


def group_stats(meteorites, key, value):
    """Число записей, общая и средняя масса для одной группы."""
    rows = [m for m in meteorites if m[key] == value]
    masses = [m["mass"] for m in rows if m["mass"] is not None]
    return {
        "rows": len(rows),
        "total_mass": sum(masses),
        "average_mass": sum(masses) / len(masses),
    }


def mass_kg(meteorite):
    """Вычисляемое поле: масса в килограммах (в CSV масса в граммах)."""
    return meteorite["mass"] / 1000


def average_mass_kg(meteorites):
    """Средняя масса одного метеорита в килограммах."""
    values = [mass_kg(m) for m in meteorites if m["mass"] is not None]
    return sum(values) / len(values)


def numpy_part(meteorites):
    """Блок NumPy: массив масс, маска выше среднего и таблица из двух столбцов."""
    values = np.array([m["mass"] for m in meteorites if m["mass"] is not None])

    print("\n--- NumPy ---")
    print("Форма массива:", values.shape)
    print("Среднее и максимум:", round(values.mean(), 2), values.max())

    above_average = values[values > values.mean()]
    print("Значений выше среднего:", len(above_average))

    # Таблица из двух числовых столбцов: масса (г) и год.
    table = np.array([
        [m["mass"], m["year"]]
        for m in meteorites
        if m["mass"] is not None and m["year"] is not None
    ])
    print("Форма таблицы:", table.shape)
    print("Первые три строки и два столбца:")
    print(table[:3, :2])


def build_answers(meteorites):
    """Считает основные показатели и собирает текст для answers.txt."""
    rows_count = count_rows(meteorites)
    total = total_mass(meteorites)

    by_class_mass = mass_by_category(meteorites, "class")
    best_class_mass = top_category(by_class_mass)

    by_class_count = count_by_category(meteorites, "class")
    best_class_count = top_category(by_class_count)

    by_year = counts_by_year(meteorites)
    best_year = max(by_year, key=by_year.get)

    fell = group_stats(meteorites, "fall", "Fell")
    found = group_stats(meteorites, "fall", "Found")

    lines = [
        f"Строк в файле: {rows_count}",
        f"Общая масса метеоритов: {format_number(total)} г ({format_number(total / 1_000_000)} т)",
        f"Класс с наибольшей суммарной массой: {best_class_mass} — "
        f"{format_number(by_class_mass[best_class_mass])} г",
        f"Самый частый класс: {best_class_count} — "
        f"{format_number(by_class_count[best_class_count], 0)} метеоритов",
        f"Число метеоритов по годам ({YEAR_START}–{YEAR_END}):",
    ]
    for year, count in by_year.items():
        mark = " (максимум)" if year == best_year else ""
        lines.append(f"  {year}: {format_number(count, 0)}{mark}")

    # Сравнение двух групп: упавшие (Fell) и найденные (Found) метеориты.
    lines.append("Сравнение групп:")
    lines.append(
        f"  Fell: {format_number(fell['rows'], 0)} метеоритов, "
        f"общая масса {format_number(fell['total_mass'])} г, "
        f"средняя масса {format_number(fell['average_mass'])} г"
    )
    lines.append(
        f"  Found: {format_number(found['rows'], 0)} метеоритов, "
        f"общая масса {format_number(found['total_mass'])} г, "
        f"средняя масса {format_number(found['average_mass'])} г"
    )

    # Вычисляемое поле, которого нет в CSV: масса в килограммах.
    lines.append(
        f"Средняя масса метеорита в килограммах (mass / 1000): "
        f"{format_number(average_mass_kg(meteorites))} кг"
    )
    return "\n".join(lines) + "\n"


def main():
    meteorites = load_meteorites(DATA_PATH)
    RESULTS_DIR.mkdir(exist_ok=True)

    text = build_answers(meteorites)
    print(text, end="")
    (RESULTS_DIR / "answers.txt").write_text(text, encoding="utf-8")

    numpy_part(meteorites)


if __name__ == "__main__":
    main()
