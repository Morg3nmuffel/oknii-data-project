# Анализ продаж видеоигр

**Автор:** Morg3nmuffel

Учебный проект по анализу открытого CSV-файла с продажами видеоигр.
Программа читает данные на Python (без pandas), затем использует NumPy,
строит графики в Matplotlib и готовит дашборд в Yandex DataLens.

## Исследовательский вопрос

**Какие жанры, платформы и регионы давали больше всего продаж и как рынок
менялся по годам?**

## Использованный CSV

- Файл: `data/source.csv`
- Набор: Video Game Sales (VGChartz), зеркало Kaggle-датасета
  `<https://raw.githubusercontent.com/ItsKong/vgsales.csv/main/vgsales.csv>`
- Размер: 16 598 строк, 11 столбцов
- Период: 1980–2020 годы (у 271 строки год не указан — `N/A`)
- Столбцы: `Rank`, `Name`, `Platform`, `Year`, `Genre`, `Publisher`,
  `NA_Sales`, `EU_Sales`, `JP_Sales`, `Other_Sales`, `Global_Sales`
- Продажи измеряются в миллионах копий

## Что считается в программе

1. Сколько строк прочитано из файла.
2. Общие продажи (`Global_Sales`).
3. Жанр с наибольшими продажами.
4. Продажи по годам.
5. Сравнение двух жанров: Action и Sports.
6. Вычисляемое число, которого нет в CSV: продажи вне Северной Америки
   (`Global_Sales − NA_Sales`) и их среднее значение на одну игру.

Дополнительно в блоке NumPy считаются форма массива продаж, среднее,
максимум, количество значений выше среднего и таблица из двух столбцов
(`NA_Sales` и `EU_Sales`).

## Как запустить

Нужен Python 3 с установленными библиотеками NumPy и Matplotlib.
Из корневой папки проекта выполните:

```powershell
py src/analysis.py
```

Если команда `python` доступна в PATH, можно так:

```powershell
python src/analysis.py
```

После запуска:

- результаты печатаются в консоль;
- числа записываются в `results/answers.txt`;
- четыре графика сохраняются в `charts/`.

Отдельно проверить только чтение CSV:

```powershell
py src/load_data.py
```

## Структура проекта

```text
OKNII_Project/
├── README.md
├── report.md
├── data/
│   └── source.csv
├── src/
│   ├── load_data.py
│   └── analysis.py
├── results/
│   └── answers.txt
├── charts/
│   ├── sales_by_year.png
│   ├── sales_by_genre.png
│   ├── sales_histogram.png
│   └── na_vs_eu.png
└── dashboard/
    ├── LINK.txt
    └── dashboard.png
```

## Графики

- `charts/sales_by_year.png` — линейный график продаж по годам;
- `charts/sales_by_genre.png` — столбчатая диаграмма продаж по жанрам;
- `charts/sales_histogram.png` — гистограмма распределения мировых продаж
  (показаны игры с продажами до 10 млн копий);
- `charts/na_vs_eu.png` — диаграмма рассеяния: продажи в Северной Америке
  и Европе.

## Дашборд

Дашборд собран в Yandex DataLens по тому же CSV-файлу.

- Публичная ссылка: `dashboard/LINK.txt`
- Скриншот: `dashboard/dashboard.png`

## Выводы

Краткие выводы и ограничение данных описаны в `report.md`.
