import pandas as pd


def analyze_calls(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df.sort_values("timestamp")

    if df.empty:
        return df

    df["duration_min"] = df["duration_sec"] / 60
    df["is_missed"] = df["event"] == "missed_call"

    return df


def calculate_calls_summary(df: pd.DataFrame) -> dict:
    if df.empty:
        return {
            "calls_count": 0,
            "total_call_duration_min": 0,
            "missed_calls": 0,
            "incoming_calls": 0,
            "outgoing_calls": 0,
        }

    return {
        "calls_count": len(df),
        "total_call_duration_min": df["duration_sec"].sum() / 60,
        "missed_calls": int((df["event"] == "missed_call").sum()),
        "incoming_calls": int((df["event"] == "incoming_call").sum()),
        "outgoing_calls": int((df["event"] == "outgoing_call").sum()),
    }
