"""Static offline previews. The observation counts do not measure unique visits."""
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pathlib import Path


def save_plots(points, cells, daily):
    output = Path("demo-output")
    output.mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(7, 4.5), layout="constrained")
    cells.plot(ax=ax, color="#abdfd7", edgecolor="#075e60", linewidth=1.6)
    ax.scatter(points.Longitude, points.Latitude, color="#193953", s=7, alpha=.28)
    for i, row in cells.reset_index(drop=True).iterrows():
        center = row.geometry.centroid
        ax.annotate(f"{int(row.visits)} точек", (center.x, center.y),
                    xytext=(45, 0) if not i else (-45, 0), textcoords="offset points",
                    ha="left" if not i else "right", va="center",
                    arrowprops={"arrowstyle": "-", "color": "#007970"})
    ax.set(xlim=(-.045, .045), ylim=(-.024,.029), xlabel="Долгота, °", ylabel="Широта, °",
           title="Две наиболее частые ячейки H3 • синтетические координаты")
    ax.grid(alpha=.15)
    fig.savefig(output / "map.png", dpi=125)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(8, 3.4), layout="constrained")
    ax.plot(daily.index, daily, marker="o", color="#006e71", markersize=4, label="За день")
    ax.plot(daily.rolling(7).mean(), color="#bb5329", lw=2, label="Среднее за 7 дней")
    ax.grid(axis="y", alpha=.2)
    ax.set(ylabel="Число точек", xlabel="Февраль 2025 года",
           title="Наблюдения в двух ячейках H3 • синтетические данные")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m"))
    ax.legend(loc="lower right", ncol=2)
    ax.set_ylim(bottom=0)
    fig.savefig(output / "daily.png", dpi=125)
    plt.close(fig)
