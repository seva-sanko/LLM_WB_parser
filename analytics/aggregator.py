from collections import Counter, defaultdict
from dataclasses import dataclass, field


@dataclass
class AggregatedStats:
    total_reviews: int
    sentiment_distribution: dict[str, float]
    top_problems: list[tuple[str, int]]
    top_praises: list[tuple[str, int]]
    fake_percentage: float
    sentiment_by_month: dict[str, dict[str, int]]
    topic_distribution: dict[str, int]
    avg_sentiment_score: float


def aggregate(classifications: list[dict]) -> AggregatedStats:
    total = len(classifications)

    sentiments = Counter(c.get("sentiment", "neutral") for c in classifications)
    sentiment_dist = {k: round(v / total * 100, 1) for k, v in sentiments.items()}

    all_problems: list[str] = []
    all_praises: list[str] = []
    for c in classifications:
        all_problems.extend(c.get("problems") or [])
        all_praises.extend(c.get("praises") or [])

    top_problems = Counter(all_problems).most_common(10)
    top_praises = Counter(all_praises).most_common(10)

    fake_count = sum(1 for c in classifications if c.get("is_fake_likely"))
    fake_pct = round(fake_count / total * 100, 1)

    by_month: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for c in classifications:
        month = (c.get("date") or "")[:7]
        if month:
            by_month[month][c.get("sentiment", "neutral")] += 1

    topic_counts: Counter = Counter()
    for c in classifications:
        topic_counts.update(c.get("main_topics") or [])

    scores = [c["sentiment_score"] for c in classifications if c.get("sentiment_score") is not None]
    avg_score = round(sum(scores) / len(scores), 3) if scores else 0.0

    return AggregatedStats(
        total_reviews=total,
        sentiment_distribution=sentiment_dist,
        top_problems=top_problems,
        top_praises=top_praises,
        fake_percentage=fake_pct,
        sentiment_by_month={k: dict(v) for k, v in sorted(by_month.items())},
        topic_distribution=dict(topic_counts),
        avg_sentiment_score=avg_score,
    )


def filter_by_problem(classifications: list[dict], problem: str) -> list[dict]:
    return [c for c in classifications if problem in (c.get("problems") or [])]


def filter_by_praise(classifications: list[dict], praise: str) -> list[dict]:
    return [c for c in classifications if praise in (c.get("praises") or [])]
