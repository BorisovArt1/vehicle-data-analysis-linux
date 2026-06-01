import os
import pandas as pd


def read_gps_csv(file_path: str) -> pd.DataFrame:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"GPS-файл не найден: {file_path}")

    df = pd.read_csv(file_path, parse_dates=["timestamp"])

    required_columns = {
        "timestamp",
        "latitude",
        "longitude",
        "gps_speed_kmh",
        "course_deg"
    }

    missing = required_columns - set(df.columns)

    if missing:
        raise ValueError(f"В GPS-файле отсутствуют колонки: {missing}")

    return df
