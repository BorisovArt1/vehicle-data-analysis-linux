import matplotlib.pyplot as plt


def add_calls_report_pages(pdf, calls_df):
    if calls_df.empty:
        plt.figure(figsize=(12, 4))
        plt.text(
            0.5,
            0.5,
            "За время поездки звонки не зафиксированы",
            ha="center",
            va="center",
            fontsize=16
        )
        plt.axis("off")
        plt.title("Анализ звонков")
        pdf.savefig()
        plt.close()
        return

    plt.figure(figsize=(12, 5))
    plt.bar(calls_df["timestamp"], calls_df["duration_sec"], width=0.003)
    plt.xlabel("Время")
    plt.ylabel("Длительность, сек")
    plt.title("Звонки во время поездки")
    plt.xticks(rotation=45)
    plt.tight_layout()
    pdf.savefig()
    plt.close()

    event_counts = calls_df["event"].value_counts()

    plt.figure(figsize=(8, 5))
    plt.bar(event_counts.index, event_counts.values)
    plt.xlabel("Тип звонка")
    plt.ylabel("Количество")
    plt.title("Распределение звонков по типам")
    plt.tight_layout()
    pdf.savefig()
    plt.close()
