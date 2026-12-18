"""Анализ продаж видеоигр: расчёты, NumPy и графики."""

import sys

import numpy as np

from load_data import BASE_DIR, DATA_PATH, load_games

# Чтобы русский текст правильно выводился в консоли Windows.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RESULTS_DIR = BASE_DIR / "results"


def format_number(value, digits=2):
    """Форматирует число: 1234.5 -> '1 234,50'."""
    text = f"{value:,.{digits}f}"
    return text.replace(",", " ").replace(".", ",")


def count_rows(games):
    """Сколько строк прочитано из файла."""
    return len(games)


def total_sales(games, column="global_sales"):
    """Сумма продаж по выбранному столбцу."""
    return sum(game[column] for game in games)


def sales_by_category(games, key, value_column="global_sales"):
    """Сумма продаж по категориям (жанры, платформы и т. п.)."""
    totals = {}
    for game in games:
        category = game[key]
        totals[category] = totals.get(category, 0.0) + game[value_column]
    return totals


def top_category(totals):
    """Категория с самым большим значением."""
    return max(totals, key=totals.get)


def sales_by_year(games):
    """Сумма мировых продаж по годам (строки без года пропускаются)."""
    totals = {}
    for game in games:
        year = game["year"]
        if year is None:
            continue
        totals[year] = totals.get(year, 0.0) + game["global_sales"]
    return dict(sorted(totals.items()))


def sales_outside_na(game):
    """Продажи за пределами Северной Америки: Global_Sales - NA_Sales."""
    return game["global_sales"] - game["na_sales"]


def average_outside_na(games):
    """Средние продажи вне Северной Америки на одну игру."""
    return sum(sales_outside_na(game) for game in games) / len(games)


def numpy_part(games):
    """Небольшой блок с NumPy: массив продаж и таблица из двух столбцов."""
    values = np.array([game["global_sales"] for game in games])

    print("\n--- NumPy ---")
    print("Форма массива:", values.shape)
    print("Среднее и максимум:", round(values.mean(), 3), values.max())

    above_average = values[values > values.mean()]
    print("Значений выше среднего:", len(above_average))

    # Таблица из двух числовых столбцов: продажи в Северной Америке и Европе.
    table = np.array([[game["na_sales"], game["eu_sales"]] for game in games])
    print("Форма таблицы:", table.shape)
    print("Первые три строки и два столбца:")
    print(table[:3, :2])


def build_answers(games):
    """Считает основные показатели и собирает текст для answers.txt."""
    rows_count = count_rows(games)
    total = total_sales(games)
    by_genre = sales_by_category(games, "genre")
    best_genre = top_category(by_genre)
    by_year = sales_by_year(games)
    best_year = max(by_year, key=by_year.get)

    lines = [
        f"Строк в файле: {rows_count}",
        f"Общие продажи: {format_number(total)} млн копий",
        f"Жанр с наибольшими продажами: {best_genre} — {format_number(by_genre[best_genre])} млн копий",
        "Продажи по годам:",
    ]
    for year, value in by_year.items():
        mark = " (максимум)" if year == best_year else ""
        lines.append(f"  {year}: {format_number(value)} млн копий{mark}")

    # Сравнение двух групп: жанры Action и Sports.
    action = by_genre["Action"]
    sports = by_genre["Sports"]
    lines.append(
        f"Сравнение жанров: Action — {format_number(action)} млн копий, "
        f"Sports — {format_number(sports)} млн копий"
    )

    # Число, которого нет в CSV: продажи вне Северной Америки.
    lines.append(
        f"Средние продажи вне Северной Америки: {format_number(average_outside_na(games))} млн копий на игру"
    )
    return "\n".join(lines) + "\n"


def main():
    games = load_games(DATA_PATH)
    RESULTS_DIR.mkdir(exist_ok=True)

    text = build_answers(games)
    print(text, end="")
    (RESULTS_DIR / "answers.txt").write_text(text, encoding="utf-8")

    numpy_part(games)


if __name__ == "__main__":
    main()
