import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from analytics.aggregator import AggregatedStats

_COLORS = {
    "positive": "#4CAF50",
    "negative": "#F44336",
    "mixed": "#FF9800",
    "neutral": "#9E9E9E",
}


def _png(fig) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return buf.getvalue()


def sentiment_pie(stats: AggregatedStats) -> bytes:
    dist = {k: v for k, v in stats.sentiment_distribution.items() if v > 0}
    colors = [_COLORS.get(k, "#607D8B") for k in dist]

    fig, ax = plt.subplots(figsize=(5, 4))
    ax.pie(list(dist.values()), labels=[f"{k}\n{v}%" for k, v in dist.items()],
           colors=colors, startangle=90)
    ax.set_title("Тональность отзывов")
    return _png(fig)


def problems_bar(stats: AggregatedStats, n: int = 8) -> bytes:
    items = stats.top_problems[:n]
    if not items:
        return b""

    labels = [p[:35] for p, _ in reversed(items)]
    values = [c for _, c in reversed(items)]

    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.barh(labels, values, color="#F44336", alpha=0.8)
    ax.set_title("Топ проблем")
    ax.bar_label(bars, padding=3)
    return _png(fig)


def praises_bar(stats: AggregatedStats, n: int = 8) -> bytes:
    items = stats.top_praises[:n]
    if not items:
        return b""

    labels = [p[:35] for p, _ in reversed(items)]
    values = [c for _, c in reversed(items)]

    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.barh(labels, values, color="#4CAF50", alpha=0.8)
    ax.set_title("Топ преимуществ")
    ax.bar_label(bars, padding=3)
    return _png(fig)


def sentiment_trend(stats: AggregatedStats) -> bytes:
    if not stats.sentiment_by_month:
        return b""

    months = sorted(stats.sentiment_by_month.keys())
    fig, ax = plt.subplots(figsize=(8, 3))
    for sentiment, color in _COLORS.items():
        values = [stats.sentiment_by_month[m].get(sentiment, 0) for m in months]
        ax.plot(months, values, marker="o", label=sentiment, color=color, linewidth=2)

    ax.set_title("Динамика тональности по месяцам")
    ax.legend(loc="upper left")
    plt.xticks(rotation=45)
    return _png(fig)
