import asyncio
import json
import anthropic
from config import ANTHROPIC_API_KEY, MAX_CONCURRENT_LLM

_semaphore: asyncio.Semaphore | None = None


def _get_semaphore() -> asyncio.Semaphore:
    global _semaphore
    if _semaphore is None:
        _semaphore = asyncio.Semaphore(MAX_CONCURRENT_LLM)
    return _semaphore


async def complete(prompt: str, model: str, max_tokens: int = 1024) -> str:
    client = anthropic.AsyncAnthropic(api_key=ANTHROPIC_API_KEY)
    semaphore = _get_semaphore()

    async with semaphore:
        for attempt in range(3):
            try:
                msg = await client.messages.create(
                    model=model,
                    max_tokens=max_tokens,
                    messages=[{"role": "user", "content": prompt}],
                )
                return msg.content[0].text
            except anthropic.RateLimitError:
                await asyncio.sleep(2 ** attempt)

    raise RuntimeError("Превышено число попыток запроса к LLM")


async def complete_json(prompt: str, model: str, max_tokens: int = 1024) -> dict:
    text = await complete(prompt, model, max_tokens)
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(text)
