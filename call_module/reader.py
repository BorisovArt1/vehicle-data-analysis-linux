import os
import pandas as pd


def read_calls_csv(file_path: str) -> pd.DataFrame:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Файл звонков не найден: {file_path}")

    df = pd.read_csv(file_path, parse_dates=["timestamp"])

    required_columns = {
        "timestamp",
        "event",
        "contact",
        "duration_sec"
    }

    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(f"В файле звонков отсутствуют колонки: {missing}")

    return df
