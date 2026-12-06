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
