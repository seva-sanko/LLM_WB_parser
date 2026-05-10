import asyncio
from llm.client import complete_json
from llm.prompts import CLASSIFY_REVIEW
from cache import get_cached, save_cached
from config import CLASSIFIER_MODEL
from parsers.wildberries import Review


async def _classify_one(review: Review) -> dict:
    cached = get_cached(review.id)
    if cached:
        return cached

    prompt = CLASSIFY_REVIEW.format(
        review_text=review.text,
        rating=review.rating,
        date=review.date,
    )
    result = await complete_json(prompt, CLASSIFIER_MODEL, max_tokens=512)
    result["review_id"] = review.id
    result["review_text"] = review.text
    result["rating"] = review.rating
    result["date"] = review.date

    save_cached(review.id, review.product_id, result)
    return result


async def classify_all(
    reviews: list[Review],
    progress_callback=None,
) -> list[dict]:
    tasks = [_classify_one(r) for r in reviews]
    results = []

    for i, coro in enumerate(asyncio.as_completed(tasks)):
        result = await coro
        results.append(result)
        if progress_callback:
            progress_callback(i + 1, len(tasks))

    return results
