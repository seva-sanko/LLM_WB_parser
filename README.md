# LLM WB Parser

Wildberries review analyzer powered by Claude (Anthropic). Parses reviews, classifies them with an LLM, detects fake reviews, and generates a PDF report with analytics.

## Pipeline

```
WB URL → parse reviews → LLM classification → aggregation + insights → PDF report
```

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# add your ANTHROPIC_API_KEY to .env
```

## Usage

```bash
python main.py --url "https://www.wildberries.ru/catalog/12345678/detail.aspx" --output report.pdf
```

### Options

| Flag | Default | Description |
|------|---------|-------------|
| `--url` | required | WB product URL |
| `--output` | `report.pdf` | output file path |
| `--max-reviews` | `500` | review limit |
| `--client-role` | `селлер-конкурент` | `селлер-конкурент` or `сам владелец товара` |

## Structure

```
├── parsers/        # WB scraping
├── llm/            # Claude classifier, prompts, quote selector
├── analytics/      # aggregation, clustering, insights
├── reporting/      # PDF builder, charts
├── cache.py        # SQLite request cache
└── main.py
```
