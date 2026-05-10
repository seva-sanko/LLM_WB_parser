import asyncio
import json
from llm.client import complete
from llm.prompts import GENERATE_INSIGHTS
from llm.quote_selector import select_quotes
from analytics.aggregator import AggregatedStats, filter_by_problem, filter_by_praise
from config import INSIGHTS_MODEL
from parsers.wildberries import ProductInfo


async def generate_insights(
    product_info: ProductInfo,
    stats: AggregatedStats,
    classifications: list[dict],
    client_role: str = "селлер-конкурент",
) -> str:
    top5_problems = [p for p, _ in stats.top_problems[:5]]
    top5_praises = [p for p, _ in stats.top_praises[:5]]

    problem_buckets = {p: filter_by_problem(classifications, p) for p in top5_problems}
    praise_buckets = {p: filter_by_praise(classifications, p) for p in top5_praises}

    quote_tasks = (
        [select_quotes(p, problem_buckets[p]) for p in top5_problems] +
        [select_quotes(p, praise_buckets[p]) for p in top5_praises]
    )
    all_quotes = await asyncio.gather(*quote_tasks)

    quotes_per_problem = {p: all_quotes[i] for i, p in enumerate(top5_problems)}
    quotes_per_praise = {p: all_quotes[len(top5_problems) + i] for i, p in enumerate(top5_praises)}

    prompt = GENERATE_INSIGHTS.format(
        n_reviews=stats.total_reviews,
        product_name=product_info.name,
        category=product_info.category,
        avg_rating=product_info.avg_rating,
        client_role=client_role,
        sentiment_distribution=json.dumps(stats.sentiment_distribution, ensure_ascii=False),
        top_problems=json.dumps(stats.top_problems, ensure_ascii=False),
        top_praises=json.dumps(stats.top_praises, ensure_ascii=False),
        fake_percentage=stats.fake_percentage,
        sentiment_by_month=json.dumps(stats.sentiment_by_month, ensure_ascii=False),
        quotes_per_problem=json.dumps(quotes_per_problem, ensure_ascii=False),
        quotes_per_praise=json.dumps(quotes_per_praise, ensure_ascii=False),
    )

    return await complete(prompt, INSIGHTS_MODEL, max_tokens=4096)
