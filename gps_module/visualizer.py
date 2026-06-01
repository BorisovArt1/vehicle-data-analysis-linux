import matplotlib.pyplot as plt


def add_gps_report_pages(pdf, gps_df):
    plt.figure(figsize=(12, 5))
    plt.plot(gps_df["timestamp"], gps_df["gps_speed_kmh"])
    plt.xlabel("Время")
    plt.ylabel("Скорость GPS, км/ч")
    plt.title("GPS: скорость автомобиля")
    plt.xticks(rotation=45)
    plt.tight_layout()
    pdf.savefig()
    plt.close()

    plt.figure(figsize=(8, 8))
    plt.plot(gps_df["longitude"], gps_df["latitude"])
    plt.xlabel("Долгота")
    plt.ylabel("Широта")
    plt.title("GPS: маршрут движения")
    plt.tight_layout()
    pdf.savefig()
    plt.close()

    plt.figure(figsize=(12, 5))
    plt.plot(gps_df["timestamp"], gps_df["distance_total_m"] / 1000)
    plt.xlabel("Время")
    plt.ylabel("Пройденное расстояние, км")
    plt.title("GPS: накопленная дистанция")
    plt.xticks(rotation=45)
    plt.tight_layout()
    pdf.savefig()
    plt.close()
