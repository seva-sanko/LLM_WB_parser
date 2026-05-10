import re
import asyncio
import aiohttp
from dataclasses import dataclass
from config import MAX_CONCURRENT_PARSE, WB_REVIEWS_PER_PAGE, WB_MAX_REVIEWS


@dataclass
class Review:
    id: str
    text: str
    rating: int
    date: str
    product_id: str


@dataclass
class ProductInfo:
    id: str
    name: str
    category: str
    avg_rating: float
    review_count: int


def extract_product_id(url: str) -> str:
    match = re.search(r'/catalog/(\d+)/', url)
    if not match:
        raise ValueError(f"Не удалось извлечь ID товара из URL: {url}")
    return match.group(1)


async def _fetch_product_info(session: aiohttp.ClientSession, product_id: str) -> ProductInfo:
    url = (
        f"https://card.wb.ru/cards/v1/detail"
        f"?appType=1&curr=rub&dest=-1257786&nm={product_id}"
    )
    async with session.get(url) as resp:
        data = await resp.json(content_type=None)

    product = data["data"]["products"][0]
    return ProductInfo(
        id=product_id,
        name=product.get("name", ""),
        category=product.get("subjectName", ""),
        avg_rating=product.get("reviewRating", 0.0),
        review_count=product.get("feedbackCount", 0),
    )


async def _fetch_page(
    session: aiohttp.ClientSession,
    product_id: str,
    skip: int,
    semaphore: asyncio.Semaphore,
) -> list[dict]:
    url = (
        f"https://feedbacks2.wb.ru/feedbacks/v1/productFeedbacks"
        f"?productId={product_id}&take={WB_REVIEWS_PER_PAGE}&skip={skip}&order=dateDesc"
    )
    async with semaphore:
        async with session.get(url, headers={"Accept": "application/json"}) as resp:
            if resp.status != 200:
                return []
            data = await resp.json(content_type=None)

    return data.get("data", {}).get("feedbacks", [])


async def get_all_reviews(
    product_id: str,
    max_reviews: int = WB_MAX_REVIEWS,
) -> tuple[ProductInfo, list[Review]]:
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_PARSE)
    headers = {"User-Agent": "Mozilla/5.0 (compatible; WBAnalyzer/1.0)"}

    async with aiohttp.ClientSession(headers=headers) as session:
        product_info = await _fetch_product_info(session, product_id)

        total = min(product_info.review_count, max_reviews)
        skips = list(range(0, total, WB_REVIEWS_PER_PAGE))

        pages = await asyncio.gather(
            *[_fetch_page(session, product_id, s, semaphore) for s in skips]
        )

    reviews: list[Review] = []
    for page in pages:
        for fb in page:
            text = fb.get("text", "").strip()
            if not text:
                continue
            reviews.append(Review(
                id=str(fb.get("id", "")),
                text=text,
                rating=int(fb.get("productValuation", 3)),
                date=(fb.get("createdDate") or "")[:10],
                product_id=product_id,
            ))

    return product_info, reviews
