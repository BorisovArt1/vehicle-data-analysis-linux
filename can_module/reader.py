import os
import pandas as pd


def read_can_csv(file_path: str) -> pd.DataFrame:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Файл не найден: {file_path}")

    df = pd.read_csv(file_path, parse_dates=["timestamp"])

    required_columns = {"timestamp", "can_id", "data", "dlc"}
    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(f"В файле отсутствуют колонки: {missing}")

    return df
