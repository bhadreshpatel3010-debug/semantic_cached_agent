import time
from google import genai
import config
from tools import AVAILABLE_TOOLS
from cache_manager import SemanticCacheManager
from agent import SementicCachedAgent

def main():
    if not config.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is not set in the environment variables.")

    # Initialize the GenAI client
    client = genai.Client(api_key=config.GEMINI_API_KEY)

    # Initialize Redis Semantic Cache

    cache = SemanticCacheManager(
        redis_url=config.REDIS_URL,
        genai_client=client,
        embedding_model=config.EMBEDDING_MODEL,
        threshold=config.SIMILARITY_THRESHOLD,
        ttl_seconds=config.CACHE_TTL_SECONDS
    )


    # Initialize Agent with Tools

    agent = SementicCachedAgent(
        client=client,
        model_name=config.CHAT_MODEL,
        cache=cache,
        tools=AVAILABLE_TOOLS,
        system_instruction="You are a helpful assistant that can also execute Python tools when requested."
    )

    test_queries = [

        # 1. Initial query -> API Call (Cache Miss)

        "What is the difference between a list and a tuple in Python?",

        # 2. Rephrased query -> Semantic Cache Hit (Different words, same meaning!)
        "How do Python lists differ from tuples?",
        
        # 3. Tool-calling query -> Calls `calculate_compound_interest` & caches result
        "If I invest $5,000 at 7% annual interest for 10 years, how much will I have?",
        
        # 4. Rephrased tool query -> Semantic Cache Hit (Skips LLM & Tool execution!)
        "Calculate the final amount for a $5000 investment at 7 percent interest over 10 years."

    ]

    for i, query in enumerate(test_queries, start=1):
        print(f"\n--- Query {i} ---")
        start = time.time()

        response, metadata = agent.ask(query)
        elapsed = time.time() - start

        if metadata["cached"]:
            print(f"[Cache Hit] Similarity: {metadata['similarity']}")

        else:
             status = "API / TOOL EXECUTION"

        print(f"[{status} | {elapsed:.4f}s]")
        print(f"Response: {response}")

if __name__ == "__main__":
    main()