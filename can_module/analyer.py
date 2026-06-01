import pandas as pd


def decode_u16(hex_data: str) -> int:
    return int(hex_data[0:4], 16)


def decode_i16(hex_data: str) -> int:
    raw = bytes.fromhex(hex_data[0:4])
    return int.from_bytes(raw, byteorder="big", signed=True)


def decode_can_params(df: pd.DataFrame) -> pd.DataFrame:
    records = {}

    for _, row in df.iterrows():
        timestamp = row["timestamp"]
        can_id = str(row["can_id"])
        data = str(row["data"])

        if timestamp not in records:
            records[timestamp] = {
                "timestamp": timestamp,
                "rpm": None,
                "speed_kmh": None,
                "coolant_temp": None,
                "throttle_percent": None,
                "steering_angle": None,
            }

        if can_id == "0C0":
            records[timestamp]["rpm"] = decode_u16(data)

        elif can_id == "0D0":
            records[timestamp]["speed_kmh"] = decode_u16(data) / 10

        elif can_id == "130":
            records[timestamp]["coolant_temp"] = int(data[0:2], 16)
            records[timestamp]["throttle_percent"] = int(data[2:4], 16)

        elif can_id == "1A0":
            records[timestamp]["steering_angle"] = decode_i16(data)

    result = pd.DataFrame(records.values())
    result = result.sort_values("timestamp")

    return result


def calculate_summary(decoded_df: pd.DataFrame) -> dict:
    return {
        "max_speed": decoded_df["speed_kmh"].max(),
        "avg_speed": decoded_df["speed_kmh"].mean(),
        "max_rpm": decoded_df["rpm"].max(),
        "avg_rpm": decoded_df["rpm"].mean(),
        "max_coolant_temp": decoded_df["coolant_temp"].max(),
        "max_abs_steering_angle": decoded_df["steering_angle"].abs().max(),
    }
