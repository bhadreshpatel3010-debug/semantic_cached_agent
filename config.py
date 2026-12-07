import os
from dotenv import load_dotenv  

load_dotenv()  # Load environment variables from .env file

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

CHAT_MODEL = "gemini-2.5-flash"
EMBEDDING_MODEL = "text-embedding-004"

# Cosine similarity threshold (0.0 to 1.0). 
# 0.90+ means prompts must be very close in meaning to trigger a cache hit.

SIMILARITY_THRESHOLD = 0.90
CACHE_TTL_SECONDS = 3600 # 1 hour
