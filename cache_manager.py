import json
import uuid
import redis
import numpy as np
from typing import Optional
from google import genai

class SemanticCacheManager:
    def __init__(
        self,
        redis_url: str,
        genai_client: genai.Client,
        embedding_model: str = "text-embedding-004",
        threshold: float = 0.90,
        ttl_seconds: int = 3600
    ):
        self.redis = redis.from_url(redis_url, decode_responses=True)
        self.client = genai_client
        self.embedding_model = embedding_model
        self.threshold = threshold
        self.ttl_seconds = ttl_seconds
        self.prefix = "sem_cache:"

    def _get_embedding(self, text: str) -> list[float]:
        """Generates a vector embedding for the given text."""
        result = self.client.models.embed_content(
            model=self.embedding_model,
            contents=text
        )
        return result.embeddings[0].values

    @staticmethod
    def _cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
        """Computes cosine similarity between two vectors."""
        a = np.array(vec_a)
        b = np.array(vec_b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(np.dot(a, b) / (norm_a * norm_b))

    def get(self, prompt: str, system_instruction: str = "") -> Optional[tuple[str, float]]:
        """
        Searches Redis for a semantically similar prompt.
        Returns (cached_response, similarity_score) if found above threshold, else None.
        """
        combined_query = f"{system_instruction}::{prompt.strip()}"
        query_embedding = self._get_embedding(combined_query)

        best_score = -1.0
        best_response = None

        # Scan all semantic cache keys in Redis
        for key in self.redis.scan_iter(f"{self.prefix}*"):
            raw_data = self.redis.get(key)
            if not raw_data:
                continue

            entry = json.loads(raw_data)
            score = self._cosine_similarity(query_embedding, entry["embedding"])

            if score > best_score:
                best_score = score
                best_response = entry["response"]

        if best_score >= self.threshold and best_response is not None:
            return best_response, best_score

        return None

    def set(self, prompt: str, response: str, system_instruction: str = ""):
        """Stores the prompt, its embedding, and the response in Redis with a TTL."""
        combined_query = f"{system_instruction}::{prompt.strip()}"
        embedding = self._get_embedding(combined_query)

        cache_data = {
            "prompt": prompt,
            "embedding": embedding,
            "response": response
        }

        key = f"{self.prefix}{uuid.uuid4().hex}"
        self.redis.setex(key, self.ttl_seconds, json.dumps(cache_data))
