from llm.client import complete_json
from llm.prompts import SELECT_QUOTES
from config import QUOTE_MODEL


async def select_quotes(topic: str, reviews: list[dict]) -> list[dict]:
    reviews_text = "\n\n".join(
        f"[{r['rating']}/5] {r['review_text']}"
        for r in reviews[:20]
    )
    prompt = SELECT_QUOTES.format(topic=topic, reviews=reviews_text)
    result = await complete_json(prompt, QUOTE_MODEL, max_tokens=1024)

    quotes = result.get("selected_quotes", [])
    for q in quotes:
        q["verified"] = any(q.get("text", "") in r["review_text"] for r in reviews)

    return quotes
