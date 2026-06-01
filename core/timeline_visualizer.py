import matplotlib.pyplot as plt


def add_timeline_page(pdf, timeline_df):

    fig = plt.figure(figsize=(12, 10))

    plt.axis("off")

    text = ""

    for _, row in timeline_df.iterrows():

        ts = row["timestamp"].strftime("%H:%M:%S")

        text += f"{ts}  {row['event']}\n"

    plt.text(
        0.01,
        0.99,
        text,
        fontsize=10,
        va="top",
        family="monospace"
    )

    plt.title("Хронология поездки")

    pdf.savefig()
    plt.close()
