import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

CLASSIFIER_MODEL = "claude-haiku-4-5-20251001"
INSIGHTS_MODEL = "claude-sonnet-4-6"
QUOTE_MODEL = "claude-haiku-4-5-20251001"

MAX_CONCURRENT_LLM = 15
MAX_CONCURRENT_PARSE = 5

DB_PATH = "cache.db"

WB_REVIEWS_PER_PAGE = 30
WB_MAX_REVIEWS = 1000
