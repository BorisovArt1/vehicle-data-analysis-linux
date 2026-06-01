import os
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

from can_module.reader import read_can_csv
from can_module.analyer import decode_can_params, calculate_summary
from can_module.visualizer import add_can_report_pages

from gps_module.reader import read_gps_csv
from gps_module.analyzer import analyze_gps, calculate_gps_summary
from gps_module.visualizer import add_gps_report_pages

from call_module.reader import read_calls_csv
from call_module.analyzer import analyze_calls, calculate_calls_summary
from call_module.visualizer import add_calls_report_pages

from core.timeline import build_timeline
from core.timeline_visualizer import add_timeline_page

def add_can_gps_comparison_page(pdf, can_df, gps_df):
    merged_df = can_df.merge(
        gps_df[["timestamp", "gps_speed_kmh"]],
        on="timestamp",
        how="inner"
    )

    plt.figure(figsize=(12, 5))
    plt.plot(merged_df["timestamp"], merged_df["speed_kmh"], label="Скорость по CAN")
    plt.plot(merged_df["timestamp"], merged_df["gps_speed_kmh"], label="Скорость по GPS")
    plt.xlabel("Время")
    plt.ylabel("Скорость, км/ч")
    plt.title("Сравнение скорости по CAN и GPS")
    plt.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    pdf.savefig()
    plt.close()


def main():
    shared_folder = "/mnt/hgfs/Ubuntu-folder"

    can_file = os.path.join(shared_folder, "can_log.csv")
    gps_file = os.path.join(shared_folder, "gps_track.csv")
    calls_file = os.path.join(shared_folder, "call_events.csv")

    output_dir = os.path.join(shared_folder, "results")
    output_pdf = os.path.join(output_dir, "vehicle_analysis_report.pdf")

    os.makedirs(output_dir, exist_ok=True)

    print("Чтение CAN-лога...")
    raw_can_df = read_can_csv(can_file)

    print("Расшифровка CAN-параметров...")
    can_df = decode_can_params(raw_can_df)

    print("Чтение GPS-лога...")
    raw_gps_df = read_gps_csv(gps_file)

    print("Чтение логов звонков...")
    raw_calls_df = read_calls_csv(calls_file)

    print("Анализ GPS-данных...")
    gps_df = analyze_gps(raw_gps_df)

    print("Анализ звонков...")
    calls_df = analyze_calls(raw_calls_df)

    print("\nСводка CAN:")
    can_summary = calculate_summary(can_df)
    for key, value in can_summary.items():
        print(f"{key}: {round(value, 2)}")

    print("\nСводка GPS:")
    gps_summary = calculate_gps_summary(gps_df)
    for key, value in gps_summary.items():
        print(f"{key}: {round(value, 2)}")

    print("\nСводка звонков:")
    calls_summary = calculate_calls_summary(calls_df)
    for key, value in calls_summary.items():
        print(f"{key}: {round(value, 2)}")

    decoded_can_output = os.path.join(output_dir, "decoded_can_params.csv")
    analyzed_gps_output = os.path.join(output_dir, "analyzed_gps_track.csv")
    analyzed_calls_output = os.path.join(output_dir, "analyzed_call_events.csv")

    can_df.to_csv(decoded_can_output, index=False)
    gps_df.to_csv(analyzed_gps_output, index=False)
    calls_df.to_csv(analyzed_calls_output, index=False)

    timeline_df = build_timeline(can_df, gps_df, calls_df)
    timeline_csv = os.path.join(output_dir, "trip_timeline.csv")
    timeline_df.to_csv(timeline_csv, index=False)

    print("\nФормирование общего PDF-отчёта...")

    with PdfPages(output_pdf) as pdf:
        add_timeline_page(pdf, timeline_df)
        add_can_report_pages(pdf, can_df)
        add_gps_report_pages(pdf, gps_df)
        add_can_gps_comparison_page(pdf, can_df, gps_df)
        add_calls_report_pages(pdf, calls_df)

    print("\nГотово.")
    print(f"CAN CSV: {decoded_can_output}")
    print(f"GPS CSV: {analyzed_gps_output}")
    print(f"Calls CSV: {analyzed_calls_output}")
    print(f"PDF-отчёт: {output_pdf}")

if __name__ == "__main__":
    main()
