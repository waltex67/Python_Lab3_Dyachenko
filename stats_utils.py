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
