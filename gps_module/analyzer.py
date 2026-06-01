import math
import pandas as pd


def haversine_distance(lat1, lon1, lat2, lon2) -> float:
    """
    Возвращает расстояние между двумя GPS-точками в метрах.
    """
    earth_radius = 6371000

    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)

    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1_rad)
        * math.cos(lat2_rad)
        * math.sin(delta_lon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return earth_radius * c


def analyze_gps(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df.sort_values("timestamp")

    distances = [0]

    for i in range(1, len(df)):
        prev = df.iloc[i - 1]
        curr = df.iloc[i]

        distance = haversine_distance(
            prev["latitude"],
            prev["longitude"],
            curr["latitude"],
            curr["longitude"]
        )

        distances.append(distance)

    df["distance_delta_m"] = distances
    df["distance_total_m"] = df["distance_delta_m"].cumsum()
    df["is_stopped"] = df["gps_speed_kmh"] < 3

    return df


def calculate_gps_summary(df: pd.DataFrame) -> dict:
    return {
        "max_gps_speed": df["gps_speed_kmh"].max(),
        "avg_gps_speed": df["gps_speed_kmh"].mean(),
        "total_distance_km": df["distance_total_m"].max() / 1000,
        "stopped_points": int(df["is_stopped"].sum()),
        "start_latitude": df["latitude"].iloc[0],
        "start_longitude": df["longitude"].iloc[0],
        "end_latitude": df["latitude"].iloc[-1],
        "end_longitude": df["longitude"].iloc[-1],
    }
