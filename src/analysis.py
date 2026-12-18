"""Анализ продаж видеоигр: расчёты, NumPy и графики."""

import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")  # Сохраняем графики в файлы без открытия окна.
import matplotlib.pyplot as plt

from load_data import BASE_DIR, DATA_PATH, load_games

# Чтобы русский текст правильно выводился в консоли Windows.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RESULTS_DIR = BASE_DIR / "results"
CHARTS_DIR = BASE_DIR / "charts"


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


def plot_sales_by_year(games, charts_dir):
    """Линейный график: мировые продажи по годам."""
    by_year = sales_by_year(games)
    years = list(by_year.keys())
    values = list(by_year.values())

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(years, values, marker="o", markersize=4, linewidth=1.5)
    ax.set_title("Мировые продажи видеоигр по годам")
    ax.set_xlabel("Год")
    ax.set_ylabel("Продажи, млн копий")
    fig.savefig(charts_dir / "sales_by_year.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_sales_by_genre(games, charts_dir):
    """Столбчатая диаграмма: мировые продажи по жанрам."""
    by_genre = sales_by_category(games, "genre")
    items = sorted(by_genre.items(), key=lambda item: item[1], reverse=True)
    genres = [item[0] for item in items]
    values = [item[1] for item in items]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(genres, values)
    ax.set_title("Мировые продажи по жанрам")
    ax.set_xlabel("Жанр")
    ax.set_ylabel("Продажи, млн копий")
    ax.set_ylim(bottom=0)  # Ось с числами начинается с нуля.
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    fig.savefig(charts_dir / "sales_by_genre.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_sales_histogram(games, charts_dir):
    """Гистограмма: распределение мировых продаж игр."""
    values = np.array([game["global_sales"] for game in games])
    # 62 игры с продажами больше 10 млн копий не помещаем на график,
    # чтобы была видна форма распределения основной части игр.
    shown = values[values <= 10]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.hist(shown, bins=30, edgecolor="white")
    ax.set_title("Распределение мировых продаж (игры до 10 млн копий)")
    ax.set_xlabel("Мировые продажи, млн копий")
    ax.set_ylabel("Число игр")
    fig.savefig(charts_dir / "sales_histogram.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_na_vs_eu(games, charts_dir):
    """Диаграмма рассеяния: продажи в Северной Америке и Европе."""
    na = [game["na_sales"] for game in games]
    eu = [game["eu_sales"] for game in games]

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.scatter(na, eu, alpha=0.3, s=12)
    ax.set_title("Продажи игр в Северной Америке и Европе")
    ax.set_xlabel("Северная Америка, млн копий")
    ax.set_ylabel("Европа, млн копий")
    fig.savefig(charts_dir / "na_vs_eu.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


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

    CHARTS_DIR.mkdir(exist_ok=True)
    plot_sales_by_year(games, CHARTS_DIR)
    plot_sales_by_genre(games, CHARTS_DIR)
    plot_sales_histogram(games, CHARTS_DIR)
    plot_na_vs_eu(games, CHARTS_DIR)


if __name__ == "__main__":
    main()
