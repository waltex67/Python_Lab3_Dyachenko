# Національний технічний університет "Харківський політехнічний інститут"

## Звіт про виконання лабораторної роботи №3

**з курсу "Прикладне програмування на Python"**

<br>

**Тема:** Робота з файлами користувацьких даних

<br>

**Виконав:** студент групи ІКМ-724в Д'яченко С. А.  
**Перевірив:** Дмитро Григорович Караман

<br>

**Харків, 2026**

---

## Мета роботи

Вивчити методи роботи з файлами користувацьких даних у Python. Навчитися зчитувати вимірювання з CSV, завантажувати налаштування з INI, виконувати статистичну обробку та зберігати результати у JSON. Закріпити використання функцій, модулів, словників і конструкцій обробки помилок.

## 1. Опис завдання

Створити програму для аналізу показів температури, вологості та атмосферного тиску системи «розумний будинок». Початкові дані зчитуються з `data.csv`, а перелік потрібних статистичних характеристик задається у `config.ini`.

Програма повинна:

- зчитати CSV з часовими мітками і трьома показниками;
- сформувати словник показників із вкладеними словниками виду `{часова_мітка: значення}`;
- завантажити перелік потрібних характеристик із INI;
- обчислити обрані середнє значення, мінімум, максимум, медіану та різкі перепади;
- вивести таблиці всіх початкових показів і результати обраних обчислень;
- зберегти тільки замовлені характеристики та показники у `results.json`;
- обробляти відсутність файлів і неправильні дані.

Пороги різких перепадів: **7 °C**, **20 %**, **5000 Па**. Порівнюються сусідні вимірювання; різниця повинна бути строго більшою за поріг. До JSON записується час другого вимірювання відповідної пари.

Підготовлено **власний навчальний набір із 12 вимірювань** за 18 листопада 2026 року, від 06:00 до 17:00. Значення з прикладу методичних вказівок не використано. У кожному показнику є щонайменше один перепад понад відповідний поріг. Ці дані є тестовими, а не результатами реального спостереження.

### Структура проєкту

```text
Python_Lab3_Dyachenko/
├── README.md
├── .gitignore
├── Python_Lab3_Dyachenko.slnx
├── Python_Lab3_Dyachenko.pyproj
├── main.py
├── stats_utils.py
├── data.csv
├── config.ini
├── config_partial.ini
├── config_selected.ini
├── results.json
├── results_partial.json
├── results_selected.json
├── console.log
├── console_partial.log
└── console_selected.log
```

`results*.json` створені програмою під час перевірки. `console*.log` містять фактичний консольний вивід відповідних запусків. Файли надано окремо, без архівування.

### Запуск програми

Потрібен **Python 3.10 або новіший**. Використовуються тільки стандартні бібліотеки, встановлювати сторонні пакети не потрібно.

Із каталогу проєкту:

```console
python main.py
```

Три варіанти конфігурації можна перевірити такими командами:

```console
python main.py --config config.ini --output results.json
python main.py --config config_partial.ini --output results_partial.json
python main.py --config config_selected.ini --output results_selected.json
```

Змінити файл показів, конфігурацію, файл результатів та пороги можна через командний рядок:

```console
python main.py --data data.csv --config config.ini --output custom_results.json -t 8 -H 25 -p 6000
python main.py --help
```

Параметр `-H` задає поріг вологості; `-h` використовується для довідки. Пороги мають бути скінченними невід'ємними числами. Без аргументів файли шукаються поруч із `main.py`; відносні шляхи з аргументів відраховуються від поточного каталогу термінала. Каталог для запису результату повинен існувати.

Для збереження консольного виводу в Windows:

```cmd
set PYTHONIOENCODING=utf-8
python main.py > console.log
```

У Visual Studio можна відкрити `.slnx` за наявності підтримки Python і цього формату рішення. У Visual Studio Code достатньо відкрити каталог проєкту, а для перегляду звіту — натиснути `Ctrl+Shift+V`.

### Реалізовані покращення

- Додано анотації типів до функцій бібліотеки та головної програми.
- Створено `print_results()` для виведення результатів обчислень.
- Реалізовано вибір вхідного CSV, INI і вихідного JSON через аргументи командного рядка.
- Додано можливість змінювати пороги перепадів через `-t`, `-H`, `-p`.
- Перевіряються скінченність чисел, заголовки CSV, часові мітки, порядок записів та назви характеристик. Файл результатів не може збігатися з CSV або INI.

## 2. Алгоритм роботи програми

```mermaid
graph TD
    A([Початок]) --> B[Розбір аргументів командного рядка]
    B --> C[Перевірка шляхів файлів]
    C --> D[read_csv: читання CSV та перевірка вимірювань]
    D --> E{Дані коректні?}
    E -- Ні --> X[/Виведення помилки/]
    E -- Так --> F[Формування вкладених словників]
    F --> G[read_config: читання та перевірка INI]
    G --> H{Налаштування коректні?}
    H -- Ні --> X
    H -- Так --> I[calculate_results: цикл за обраними показниками]
    I --> J[Виклик функцій stats_utils для обраних характеристик]
    J --> K[print_table: таблиці всіх початкових даних]
    K --> L[print_results: обрані результати]
    L --> M[Формування JSON у пам'яті]
    M --> N[Запис результатів у файл]
    N --> O{Запис успішний?}
    O -- Ні --> X
    O -- Так --> P[/Повідомлення про збереження/]
    P --> Q([Завершення з кодом 0])
    X --> R([Завершення з ненульовим кодом])
```

### Алгоритм виявлення перепадів

```mermaid
graph TD
    A([Початок detect_jumps]) --> B{Кількість значень і міток однакова?}
    B -- Ні --> X[Помилка ValueError]
    B -- Так --> C[Створення порожнього списку jumps]
    C --> D[Перегляд сусідніх пар від другого вимірювання]
    D --> E{Абсолютна різниця більша за поріг?}
    E -- Так --> F[Додати мітку поточного вимірювання]
    E -- Ні --> G{Є наступна пара?}
    F --> G
    G -- Так --> D
    G -- Ні --> H[/Повернути jumps/]
    H --> I([Кінець])
```

`read_csv()` перевіряє заголовки й кількість стовпців, перетворює числові поля на `float`, перевіряє скінченність значень і формат часу `РРРР-ММ-ДДTГГ:ХХ`. Мітки повинні строго зростати, щоб не втрачати вимірювання через повторення ключів словника. Некоректні рядки не пропускаються мовчки.

`read_config()` формує словник `{показник: [характеристики]}`. Пропущений розділ означає, що цей показник не потрібно обчислювати. Назви невідомих показників, характеристик, порожній перелік та дублювання характеристик вважаються помилками. Службовий розділ `DEFAULT` не використовується.

`calculate_results()` обходить тільки розділи налаштувань. Середнє та медіана округлюються до двох знаків. Для порожнього списку статистичні функції повертають `None`, а пошук перепадів — `[]`; порожній набір вимірювань із CSV відхиляється перед обчисленнями.

## 3. Код програми та початкові файли

### 3.1. Файл `data.csv`

```csv
timestamp,temperature,humidity,pressure
2026-11-18T06:00,17.2,44,100320
2026-11-18T07:00,18.6,47,100550
2026-11-18T08:00,26.4,71,106100
2026-11-18T09:00,25.1,68,105850
2026-11-18T10:00,16.8,43,100400
2026-11-18T11:00,19.3,49,100900
2026-11-18T12:00,21.7,52,101250
2026-11-18T13:00,22.5,76,106700
2026-11-18T14:00,14.1,54,101100
2026-11-18T15:00,15.8,50,100850
2026-11-18T16:00,18.9,46,100600
2026-11-18T17:00,20.2,48,100750
```

### 3.2. Файл `config.ini`

```ini
[temperature]
stats = average, min, max, median, jumps

[humidity]
stats = average, min, max, median, jumps

[pressure]
stats = average, min, max, median, jumps
```

### 3.3. Файл `config_partial.ini`

```ini
[temperature]
stats = average, median, jumps

[humidity]
stats = min, max

[pressure]
stats = average, jumps
```

### 3.4. Файл `config_selected.ini`

```ini
[temperature]
stats = min, max, jumps

[pressure]
stats = median
```

### 3.5. Файл `stats_utils.py`

```python
# Підпрограми для статистичної обробки показників мікроклімату

import statistics


def get_average(values: list[float]) -> float | None:
    """Повертає середнє значення або None для порожнього списку."""
    return round(statistics.mean(values), 2) if values else None


def get_min(values: list[float]) -> float | None:
    """Повертає мінімальне значення або None для порожнього списку."""
    return min(values) if values else None


def get_max(values: list[float]) -> float | None:
    """Повертає максимальне значення або None для порожнього списку."""
    return max(values) if values else None


def get_median(values: list[float]) -> float | None:
    """Повертає медіану або None для порожнього списку."""
    return round(statistics.median(values), 2) if values else None


def detect_jumps(values: list[float], timestamps: list[str], threshold: float) -> list[str]:
    """Повертає мітки другого вимірювання у парах з перепадом понад поріг."""
    if len(values) != len(timestamps):
        raise ValueError("кількість значень і часових міток не збігається.")
    jumps = []
    for i in range(1, len(values)):
        if abs(values[i] - values[i - 1]) > threshold:
            jumps.append(timestamps[i])
    return jumps


def print_table(parameter_name: str, data_dict: dict[str, float]) -> None:
    """Виводить початкові вимірювання у вигляді таблиці Markdown."""
    print(f"\nПоказники для параметра: {parameter_name}")
    print(f"| {'Timestamp':<16} | {parameter_name:>12} |")
    print("| " + "-" * 16 + " | " + "-" * 11 + ": |")
    for timestamp, value in data_dict.items():
        print(f"| {timestamp:<16} | {value:>12.2f} |")


def print_results(parameter_name: str, results: dict[str, float | list[str] | None]) -> None:
    """Виводить лише характеристики, обрані у файлі налаштувань."""
    names = {
        "average": "Середнє значення",
        "min": "Мінімум",
        "max": "Максимум",
        "median": "Медіана",
        "jumps": "Різкі перепади (мітки часу)",
    }
    print(f"\nРезультати для параметра: {parameter_name}")
    for name, value in results.items():
        if name == "jumps":
            text = ", ".join(value) if value else "не виявлено"
        else:
            text = f"{value:.2f}" if value is not None else "немає даних"
        print(f"{names[name]}: {text}")
```

### 3.6. Файл `main.py`

```python
# Обробка даних розумного будинку: CSV -> обчислення за INI -> JSON

import argparse
import configparser
import csv
from datetime import datetime
import json
import math
from pathlib import Path

import stats_utils as su


THRESHOLDS = {"temperature": 7, "humidity": 20, "pressure": 5000}
STAT_FUNCTIONS = {
    "average": su.get_average,
    "min": su.get_min,
    "max": su.get_max,
    "median": su.get_median,
}
BASE_DIR = Path(__file__).resolve().parent


def read_csv(filename: str | Path) -> dict[str, dict[str, float]]:
    """Зчитує CSV та перевіряє заголовки, час і числові значення."""
    data = {parameter: {} for parameter in THRESHOLDS}
    previous_time = None
    with open(filename, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        if reader.fieldnames != ["timestamp", "temperature", "humidity", "pressure"]:
            raise ValueError("CSV має містити заголовок timestamp,temperature,humidity,pressure.")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"рядок {reader.line_num}: неправильна кількість стовпців.")
            timestamp = row["timestamp"].strip()
            try:
                moment = datetime.strptime(timestamp, "%Y-%m-%dT%H:%M")
            except ValueError:
                raise ValueError(f"рядок {reader.line_num}: неправильна часова мітка '{timestamp}'.") from None
            if moment.strftime("%Y-%m-%dT%H:%M") != timestamp:
                raise ValueError(f"рядок {reader.line_num}: очікується формат часу РРРР-ММ-ДДTГГ:ХХ.")
            if previous_time is not None and moment <= previous_time:
                raise ValueError(f"рядок {reader.line_num}: часові мітки мають строго зростати без повторень.")
            previous_time = moment
            for parameter in data:
                try:
                    value = float(row[parameter])
                except ValueError:
                    raise ValueError(f"рядок {reader.line_num}: '{row[parameter]}' у {parameter} не є числом.") from None
                if not math.isfinite(value):
                    raise ValueError(f"рядок {reader.line_num}: значення {parameter} має бути скінченним.")
                data[parameter][timestamp] = value
    if not data["temperature"]:
        raise ValueError("файл CSV не містить вимірювань.")
    return data


def read_config(filename: str | Path) -> dict[str, list[str]]:
    """Зчитує INI та повертає обрані характеристики для наявних розділів."""
    config = configparser.ConfigParser(interpolation=None)
    with open(filename, encoding="utf-8-sig") as file:
        config.read_file(file)
    if config.defaults():
        raise ValueError("налаштування потрібно задавати в розділах показників, без DEFAULT.")
    if not config.sections():
        raise ValueError("файл INI не містить жодного розділу показників.")

    settings = {}
    for parameter in config.sections():
        if parameter not in THRESHOLDS:
            raise ValueError(f"невідомий показник у налаштуваннях: {parameter}.")
        if set(config[parameter]) != {"stats"}:
            raise ValueError(f"розділ {parameter} повинен містити лише параметр stats.")
        stats = [name.strip() for name in config[parameter]["stats"].split(",")]
        for name in stats:
            if name not in STAT_FUNCTIONS and name != "jumps":
                raise ValueError(f"невідома характеристика '{name}' у розділі {parameter}.")
        if len(stats) != len(set(stats)):
            raise ValueError(f"розділ {parameter} містить повторні характеристики.")
        settings[parameter] = stats
    return settings


def calculate_results(data: dict[str, dict[str, float]], settings: dict[str, list[str]],
                      thresholds: dict[str, float]) -> dict:
    """Обчислює лише показники та характеристики, вказані у налаштуваннях."""
    results = {}
    for parameter, stats in settings.items():
        values = list(data[parameter].values())
        timestamps = list(data[parameter])
        results[parameter] = {}
        for name in stats:
            if name == "jumps":
                result = su.detect_jumps(values, timestamps, thresholds[parameter])
            else:
                result = STAT_FUNCTIONS[name](values)
            results[parameter][name] = result
    return results


def nonnegative_number(text: str) -> float:
    """Перевіряє поріг перепаду, переданий у командному рядку."""
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError("поріг має бути числом.") from None
    if not math.isfinite(value) or value < 0:
        raise argparse.ArgumentTypeError("поріг має бути скінченним невід'ємним числом.")
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description="Статистична обробка показів розумного будинку")
    parser.add_argument("--data", type=Path, default=BASE_DIR / "data.csv", help="файл показів CSV")
    parser.add_argument("--config", type=Path, default=BASE_DIR / "config.ini", help="файл налаштувань INI")
    parser.add_argument("--output", type=Path, default=BASE_DIR / "results.json", help="файл результатів JSON")
    parser.add_argument("-t", "--temperature-threshold", type=nonnegative_number, default=7)
    parser.add_argument("-H", "--humidity-threshold", type=nonnegative_number, default=20)
    parser.add_argument("-p", "--pressure-threshold", type=nonnegative_number, default=5000)
    args = parser.parse_args()
    thresholds = {"temperature": args.temperature_threshold,
                  "humidity": args.humidity_threshold,
                  "pressure": args.pressure_threshold}

    try:
        # Не дозволяємо випадково перезаписати файл даних або налаштувань.
        if args.output.resolve() in {args.data.resolve(), args.config.resolve()}:
            raise ValueError("файл результатів повинен відрізнятися від файлів даних і налаштувань.")
        data = read_csv(args.data)
        settings = read_config(args.config)
        results = calculate_results(data, settings, thresholds)
        for parameter, measurements in data.items():
            su.print_table(parameter, measurements)
        for parameter, stats in results.items():
            su.print_results(parameter, stats)

        # Спочатку формуємо JSON у пам'яті, потім відкриваємо файл на запис.
        json_text = json.dumps(results, ensure_ascii=False, indent=4, allow_nan=False)
        with open(args.output, "w", encoding="utf-8") as file:
            file.write(json_text + "\n")
    except (OSError, UnicodeError, ValueError, csv.Error, configparser.Error) as error:
        print(f"Помилка: {error}")
        return 1

    print(f"\nРезультати збережено у файлі {args.output.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

## 4. Приклади тестових варіантів та результати роботи

Перевірку виконано на Python 3.12.10. Нижче наведено фактичні результати запусків. Текст консольного виводу використано замість знімків екрана відповідно до методичних вказівок.

### Тест 1: повний набір характеристик для всіх показників

Використано `config.ini`: для всіх трьох показників обчислюються середнє, мінімум, максимум, медіана та перепади.

**Команда запуску:**

```console
python main.py --config config.ini --output results.json
```

**Отриманий консольний вивід:**

```text
Показники для параметра: temperature
| Timestamp        |  temperature |
| ---------------- | -----------: |
| 2026-11-18T06:00 |        17.20 |
| 2026-11-18T07:00 |        18.60 |
| 2026-11-18T08:00 |        26.40 |
| 2026-11-18T09:00 |        25.10 |
| 2026-11-18T10:00 |        16.80 |
| 2026-11-18T11:00 |        19.30 |
| 2026-11-18T12:00 |        21.70 |
| 2026-11-18T13:00 |        22.50 |
| 2026-11-18T14:00 |        14.10 |
| 2026-11-18T15:00 |        15.80 |
| 2026-11-18T16:00 |        18.90 |
| 2026-11-18T17:00 |        20.20 |

Показники для параметра: humidity
| Timestamp        |     humidity |
| ---------------- | -----------: |
| 2026-11-18T06:00 |        44.00 |
| 2026-11-18T07:00 |        47.00 |
| 2026-11-18T08:00 |        71.00 |
| 2026-11-18T09:00 |        68.00 |
| 2026-11-18T10:00 |        43.00 |
| 2026-11-18T11:00 |        49.00 |
| 2026-11-18T12:00 |        52.00 |
| 2026-11-18T13:00 |        76.00 |
| 2026-11-18T14:00 |        54.00 |
| 2026-11-18T15:00 |        50.00 |
| 2026-11-18T16:00 |        46.00 |
| 2026-11-18T17:00 |        48.00 |

Показники для параметра: pressure
| Timestamp        |     pressure |
| ---------------- | -----------: |
| 2026-11-18T06:00 |    100320.00 |
| 2026-11-18T07:00 |    100550.00 |
| 2026-11-18T08:00 |    106100.00 |
| 2026-11-18T09:00 |    105850.00 |
| 2026-11-18T10:00 |    100400.00 |
| 2026-11-18T11:00 |    100900.00 |
| 2026-11-18T12:00 |    101250.00 |
| 2026-11-18T13:00 |    106700.00 |
| 2026-11-18T14:00 |    101100.00 |
| 2026-11-18T15:00 |    100850.00 |
| 2026-11-18T16:00 |    100600.00 |
| 2026-11-18T17:00 |    100750.00 |

Результати для параметра: temperature
Середнє значення: 19.72
Мінімум: 14.10
Максимум: 26.40
Медіана: 19.10
Різкі перепади (мітки часу): 2026-11-18T08:00, 2026-11-18T10:00, 2026-11-18T14:00

Результати для параметра: humidity
Середнє значення: 54.00
Мінімум: 43.00
Максимум: 76.00
Медіана: 49.50
Різкі перепади (мітки часу): 2026-11-18T08:00, 2026-11-18T10:00, 2026-11-18T13:00, 2026-11-18T14:00

Результати для параметра: pressure
Середнє значення: 102114.17
Мінімум: 100320.00
Максимум: 106700.00
Медіана: 100875.00
Різкі перепади (мітки часу): 2026-11-18T08:00, 2026-11-18T10:00, 2026-11-18T13:00, 2026-11-18T14:00

Результати збережено у файлі results.json
```

**Створений файл `results.json`:**

```json
{
    "temperature": {
        "average": 19.72,
        "min": 14.1,
        "max": 26.4,
        "median": 19.1,
        "jumps": [
            "2026-11-18T08:00",
            "2026-11-18T10:00",
            "2026-11-18T14:00"
        ]
    },
    "humidity": {
        "average": 54.0,
        "min": 43.0,
        "max": 76.0,
        "median": 49.5,
        "jumps": [
            "2026-11-18T08:00",
            "2026-11-18T10:00",
            "2026-11-18T13:00",
            "2026-11-18T14:00"
        ]
    },
    "pressure": {
        "average": 102114.17,
        "min": 100320.0,
        "max": 106700.0,
        "median": 100875.0,
        "jumps": [
            "2026-11-18T08:00",
            "2026-11-18T10:00",
            "2026-11-18T13:00",
            "2026-11-18T14:00"
        ]
    }
}
```

Для перевірки вручну: між 07:00 та 08:00 температура змінюється з 18.6 до 26.4 °C, тобто на 7.8 °C; вологість — із 47 до 71 %, тобто на 24 %; тиск — зі 100550 до 106100 Па, тобто на 5550 Па. Усі три перепади перевищують задані пороги, тому мітка `2026-11-18T08:00` включена до відповідних списків.

### Тест 2: config_partial.ini

Скорочений набір характеристик: для температури — середнє, медіана та перепади; для вологості — мінімум і максимум; для тиску — середнє та перепади.

**Команда запуску:**

```console
python main.py --config config_partial.ini --output results_partial.json
```

**Отриманий вивід результатів (після таблиць):**

```text
Результати для параметра: temperature
Середнє значення: 19.72
Медіана: 19.10
Різкі перепади (мітки часу): 2026-11-18T08:00, 2026-11-18T10:00, 2026-11-18T14:00

Результати для параметра: humidity
Мінімум: 43.00
Максимум: 76.00

Результати для параметра: pressure
Середнє значення: 102114.17
Різкі перепади (мітки часу): 2026-11-18T08:00, 2026-11-18T10:00, 2026-11-18T13:00, 2026-11-18T14:00

Результати збережено у файлі results_partial.json
```

**Створений JSON:**

```json
{
    "temperature": {
        "average": 19.72,
        "median": 19.1,
        "jumps": [
            "2026-11-18T08:00",
            "2026-11-18T10:00",
            "2026-11-18T14:00"
        ]
    },
    "humidity": {
        "min": 43.0,
        "max": 76.0
    },
    "pressure": {
        "average": 102114.17,
        "jumps": [
            "2026-11-18T08:00",
            "2026-11-18T10:00",
            "2026-11-18T13:00",
            "2026-11-18T14:00"
        ]
    }
}
```

### Тест 3: config_selected.ini

Частина характеристик і показників: для температури — мінімум, максимум та перепади; для тиску — медіана. Розділ humidity відсутній, тому його немає у JSON. Таблиця початкової вологості все одно виводиться.

**Команда запуску:**

```console
python main.py --config config_selected.ini --output results_selected.json
```

**Отриманий вивід результатів (після таблиць):**

```text
Результати для параметра: temperature
Мінімум: 14.10
Максимум: 26.40
Різкі перепади (мітки часу): 2026-11-18T08:00, 2026-11-18T10:00, 2026-11-18T14:00

Результати для параметра: pressure
Медіана: 100875.00

Результати збережено у файлі results_selected.json
```

**Створений JSON:**

```json
{
    "temperature": {
        "min": 14.1,
        "max": 26.4,
        "jumps": [
            "2026-11-18T08:00",
            "2026-11-18T10:00",
            "2026-11-18T14:00"
        ]
    },
    "pressure": {
        "median": 100875.0
    }
}
```

### Тест 4: Нечислове значення

У копії CSV перше значення температури замінено з `17.2` на `oops`.

**Команда запуску:**

```console
python main.py --data bad.csv
```

**Отриманий результат:**

```text
Помилка: рядок 2: 'oops' у temperature не є числом.
```

Програма завершилася з кодом 1. Попередній файл результатів не змінено. Тестові помилкові файли створювалися окремо, основні дані залишилися коректними.

### Тест 5: Невідома характеристика

В окремому INI задано `[temperature]` і `stats = sum`.

**Команда запуску:**

```console
python main.py --config bad.ini
```

**Отриманий результат:**

```text
Помилка: невідома характеристика 'sum' у розділі temperature.
```

Програма завершилася з кодом 1. Попередній файл результатів не змінено. Тестові помилкові файли створювалися окремо, основні дані залишилися коректними.

### Тест 6: Повторена мітка

У копії CSV мітку другого вимірювання замінено на `2026-11-18T06:00`, як у першому.

**Команда запуску:**

```console
python main.py --data bad.csv
```

**Отриманий результат:**

```text
Помилка: рядок 3: часові мітки мають строго зростати без повторень.
```

Програма завершилася з кодом 1. Попередній файл результатів не змінено. Тестові помилкові файли створювалися окремо, основні дані залишилися коректними.

### Підсумок перевірок

Успішно виконано **125 автоматичних перевірок**: три конфігурації, 23 сценарії помилок, обчислення бібліотечних функцій та аргументи командного рядка. Значення JSON порівняно з незалежним розрахунком через `Decimal` за початковими даними.

| Перевірка | Результат |
| --- | --- |
| 12 власних записів і перепади всіх показників | Виконано |
| Повний, скорочений і вибірковий INI | JSON містить лише обрані розділи й характеристики |
| Порожні списки статистичних функцій | `None`; для перепадів — `[]` |
| Від'ємні числа, парна та непарна медіана | Правильні результати |
| Перепад дорівнює 7, 20 або 5000 | Не включається до списку |
| Падіння значення понад поріг | Виявляється за абсолютною різницею |
| Відсутні CSV або INI | Повідомлення про помилку |
| Порожній CSV, неправильні заголовки або кількість стовпців | Відхилено |
| Нечислове значення, `nan`, `inf` | Відхилено |
| Неправильна дата, повтор або порушений порядок часу | Відхилено |
| Невідомий показник, характеристика, порожній або повторний stats | Відхилено |
| Неправильний INI | Повідомлення про помилку |
| Від'ємний чи нескінченний поріг командного рядка | Відхилено з довідкою argparse |
| Збільшення всіх порогів через командний рядок | Списки перепадів стають порожніми |
| Запуск без аргументів з іншого каталогу | Використовуються файли поруч із програмою |
| Вихідний JSON збігається з CSV або INI | Запис заборонено |
| Неіснуючий каталог для запису | Повідомлення про помилку |
| Помилки вхідних даних | Попередній JSON не перезаписується |

Конфігурацію Visual Studio перевірено на правильність XML та наявність зазначених файлів. Запуск через інтерфейс Visual Studio окремо не перевірявся.

## 5. Висновки

Під час виконання лабораторної роботи створено програму статистичної обробки показів мікроклімату з використанням файлів CSV, INI та JSON. Підготовлено власний набір із 12 вимірювань, який містить різкі зміни температури, вологості й тиску.

Застосовано стандартні бібліотеки `csv`, `configparser`, `json`, `statistics`, `argparse`, `datetime`, `math` та `pathlib`. Читання й запис організовано через контекстний менеджер `with`, який закриває файли після завершення операцій. Для текстових файлів використовується UTF-8; читання CSV та INI також підтримує початковий BOM.

Власний модуль `stats_utils.py` містить універсальні функції обчислення статистичних характеристик, пошуку перепадів, виведення початкових таблиць і результатів. Головна програма відповідає за читання файлів, перевірку даних, застосування налаштувань і збереження JSON. Такий поділ дозволяє повторно використовувати статистичні функції та змінювати конфігурацію без редагування коду.

CSV зручний для табличних вимірювань, але потребує перевірки заголовків, формату значень і порядку часу. INI дає простий спосіб обирати характеристики, проте назви розділів та параметрів повинні відповідати домовленій структурі. JSON зберігає вкладені результати й списки часових міток у формі, придатній для подальшої обробки.

Перевірено три режими конфігурації, роботу аргументів командного рядка та обробку помилок. Мету роботи досягнуто: опановано завантаження, аналітичну обробку та збереження користувацьких даних у файлах Python.
