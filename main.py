import argparse
import asyncio
from cache import init_db
from parsers.wildberries import extract_product_id, get_all_reviews
from llm.classifier import classify_all
from analytics.aggregator import aggregate
from analytics.insights import generate_insights
from reporting.pdf_builder import build_pdf


def _progress(done: int, total: int):
    pct = done / total * 100
    bar = "█" * int(pct / 5) + "░" * (20 - int(pct / 5))
    print(f"\r  [{bar}] {done}/{total} ({pct:.0f}%)", end="", flush=True)


async def run(url: str, output: str, max_reviews: int, client_role: str):
    init_db()

    print("[1/4] Парсинг отзывов с Wildberries...")
    product_id = extract_product_id(url)
    product_info, reviews = await get_all_reviews(product_id, max_reviews)
    print(f"      {product_info.name} — получено {len(reviews)} отзывов")

    print(f"[2/4] Классификация ({len(reviews)} отзывов)...")
    classifications = await classify_all(reviews, progress_callback=_progress)
    print()

    print("[3/4] Генерация аналитики...")
    stats = aggregate(classifications)
    insights = await generate_insights(product_info, stats, classifications, client_role)

    print(f"[4/4] Сборка PDF → {output}")
    build_pdf(product_info, stats, insights, output)

    print(f"\nГотово: {output}")
    print(f"  Отзывов: {stats.total_reviews}  |  Накруток: {stats.fake_percentage}%")
    print(f"  Тональность: {stats.sentiment_distribution}")


def main():
    parser = argparse.ArgumentParser(description="Анализатор отзывов Wildberries")
    parser.add_argument("--url", required=True, help="Ссылка на товар WB")
    parser.add_argument("--output", default="report.pdf", help="Путь к итоговому PDF")
    parser.add_argument("--max-reviews", type=int, default=500)
    parser.add_argument("--client-role", default="селлер-конкурент",
                        help="селлер-конкурент | сам владелец товара")
    args = parser.parse_args()

    asyncio.run(run(args.url, args.output, args.max_reviews, args.client_role))


if __name__ == "__main__":
    main()
