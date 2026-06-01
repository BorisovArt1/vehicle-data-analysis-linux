import csv
import math
import random
from datetime import datetime, timedelta
from pathlib import Path


OUTPUT_DIR = Path("/Users/artemborisov/Documents/Ubuntu-folder")


def encode_u16(value: int) -> str:
    value = max(0, min(65535, int(value)))
    return value.to_bytes(2, byteorder="big").hex().upper() + "000000000000"


def encode_i16(value: int) -> str:
    value = max(-32768, min(32767, int(value)))
    return value.to_bytes(2, byteorder="big", signed=True).hex().upper() + "000000000000"


def move_point(lat, lon, distance_m, bearing_deg):
    earth_radius = 6371000

    bearing = math.radians(bearing_deg)
    lat1 = math.radians(lat)
    lon1 = math.radians(lon)

    lat2 = math.asin(
        math.sin(lat1) * math.cos(distance_m / earth_radius)
        + math.cos(lat1) * math.sin(distance_m / earth_radius) * math.cos(bearing)
    )

    lon2 = lon1 + math.atan2(
        math.sin(bearing) * math.sin(distance_m / earth_radius) * math.cos(lat1),
        math.cos(distance_m / earth_radius) - math.sin(lat1) * math.sin(lat2)
    )

    return math.degrees(lat2), math.degrees(lon2)


def build_speed_profile(duration_sec):
    target_cruise_speed = random.uniform(85, 125)
    speed_profile = []

    accel_time = random.randint(90, 240)
    decel_time = random.randint(90, 240)

    for i in range(duration_sec):
        if i < accel_time:
            speed = target_cruise_speed * (i / accel_time)
        elif i > duration_sec - decel_time:
            remaining = duration_sec - i
            speed = target_cruise_speed * (remaining / decel_time)
        else:
            speed = target_cruise_speed + 8 * math.sin(i / random.uniform(80, 160))

            if random.random() < 0.01:
                speed -= random.uniform(10, 25)

        speed += random.uniform(-2.5, 2.5)
        speed = max(0, min(140, speed))
        speed_profile.append(round(speed, 1))

    return speed_profile


def generate_can_log(start_time, speed_profile):
    rows = []

    for i, speed in enumerate(speed_profile):
        timestamp = start_time + timedelta(seconds=i)

        if speed < 1:
            rpm = random.randint(750, 900)
            throttle = random.randint(0, 3)
        else:
            rpm = int(900 + speed * random.uniform(22, 34) + random.randint(-150, 150))
            throttle = int(min(85, max(8, 18 + speed * 0.35 + random.uniform(-6, 6))))

        coolant_temp = int(min(96, 60 + i * 0.01 + random.uniform(-1, 1)))

        steering_angle = int(3 * math.sin(i / 45) + random.randint(-2, 2))
        if random.random() < 0.003:
            steering_angle += random.randint(-25, 25)

        rows.append([timestamp, "0C0", encode_u16(rpm), 8])
        rows.append([timestamp, "0D0", encode_u16(int(speed * 10)), 8])
        rows.append([timestamp, "130", f"{coolant_temp:02X}{throttle:02X}000000000000", 8])
        rows.append([timestamp, "1A0", encode_i16(steering_angle), 8])

    with open(OUTPUT_DIR / "can_log.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["timestamp", "can_id", "data", "dlc"])
        writer.writerows(rows)


def generate_gps_log(start_time, speed_profile):
    rows = []

    lat = 55.751244 + random.uniform(-0.02, 0.02)
    lon = 37.618423 + random.uniform(-0.02, 0.02)
    course = random.uniform(20, 120)

    for i, can_speed in enumerate(speed_profile):
        timestamp = start_time + timedelta(seconds=i)

        gps_speed = max(0, can_speed + random.uniform(-1.8, 1.8))
        distance_m = gps_speed / 3.6

        course += random.uniform(-0.12, 0.12)

        if random.random() < 0.002:
            course += random.uniform(-8, 8)

        if gps_speed > 0:
            lat, lon = move_point(lat, lon, distance_m, course)

        rows.append([
            timestamp,
            round(lat, 7),
            round(lon, 7),
            round(gps_speed, 1),
            round(course, 2)
        ])

    with open(OUTPUT_DIR / "gps_track.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["timestamp", "latitude", "longitude", "gps_speed_kmh", "course_deg"])
        writer.writerows(rows)


def generate_call_log(start_time, duration_sec):
    rows = []

    has_calls = random.choice([True, True, True, False])

    if has_calls:
        calls_count = random.randint(1, max(1, duration_sec // 1200 + 1))

        for _ in range(calls_count):
            call_start_offset = random.randint(120, max(121, duration_sec - 120))
            timestamp = start_time + timedelta(seconds=call_start_offset)

            event = random.choices(
                ["incoming_call", "outgoing_call", "missed_call"],
                weights=[45, 35, 20],
                k=1
            )[0]

            if event == "missed_call":
                duration = 0
            else:
                duration = random.randint(20, min(900, max(60, duration_sec // 4)))

            contact = random.choice([
                "Unknown",
                "Work",
                "Family",
                "Service Center",
                "Friend"
            ])

            rows.append([timestamp, event, contact, duration])

    rows.sort(key=lambda x: x[0])

    with open(OUTPUT_DIR / "call_events.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["timestamp", "event", "contact", "duration_sec"])
        writer.writerows(rows)


def generate_trip():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    duration_min = random.randint(10, 180)
    duration_sec = duration_min * 60

    start_time = datetime.now().replace(microsecond=0)

    speed_profile = build_speed_profile(duration_sec)

    generate_can_log(start_time, speed_profile)
    generate_gps_log(start_time, speed_profile)
    generate_call_log(start_time, duration_sec)

    print("Логи поездки созданы.")
    print(f"Папка: {OUTPUT_DIR}")
    print(f"Длительность поездки: {duration_min} мин.")
    print(f"Средняя скорость: {round(sum(speed_profile) / len(speed_profile), 1)} км/ч")
    print("Файлы:")
    print("- can_log.csv")
    print("- gps_track.csv")
    print("- call_events.csv")


if __name__ == "__main__":
    generate_trip()