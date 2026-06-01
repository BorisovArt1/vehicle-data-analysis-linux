import pandas as pd


def build_timeline(can_df, gps_df, calls_df):
    events = []

    # Начало поездки
    events.append({
        "timestamp": can_df["timestamp"].min(),
        "event": "Начало поездки"
    })

    # Начало движения
    moving = can_df[can_df["speed_kmh"] > 5]

    if not moving.empty:
        row = moving.iloc[0]

        events.append({
            "timestamp": row["timestamp"],
            "event": f"Начало движения ({row['speed_kmh']:.1f} км/ч)"
        })

    # Высокая скорость
    fast = can_df[can_df["speed_kmh"] > 100]

    if not fast.empty:
        row = fast.iloc[0]

        events.append({
            "timestamp": row["timestamp"],
            "event": f"Достигнута высокая скорость ({row['speed_kmh']:.1f} км/ч)"
        })

    # Резкие торможения
    can_df = can_df.copy()

    can_df["speed_diff"] = can_df["speed_kmh"].diff()

    hard_brakes = can_df[can_df["speed_diff"] < -20]

    for _, row in hard_brakes.head(10).iterrows():
        events.append({
            "timestamp": row["timestamp"],
            "event": f"Резкое торможение ({row['speed_diff']:.1f} км/ч)"
        })

    # Звонки
    for _, row in calls_df.iterrows():

        if row["event"] == "incoming_call":
            event_text = (
                f"Входящий звонок "
                f"({row['duration_sec']} сек)"
            )

        elif row["event"] == "outgoing_call":
            event_text = (
                f"Исходящий звонок "
                f"({row['duration_sec']} сек)"
            )

        else:
            event_text = "Пропущенный звонок"

        events.append({
            "timestamp": row["timestamp"],
            "event": event_text
        })

    # Конец поездки
    events.append({
        "timestamp": can_df["timestamp"].max(),
        "event": "Конец поездки"
    })

    timeline_df = pd.DataFrame(events)

    return timeline_df.sort_values("timestamp")
