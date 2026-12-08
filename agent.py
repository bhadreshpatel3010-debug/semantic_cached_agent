from typing import Callable
from google import genai
from google.genai import types
from cache_manager import SemanticCacheManager

class SementicCachedAgent:
    def __init__(
        self,
        client: genai.Client,
        model_name: str,
        cache: SemanticCacheManager,
        tools: list[Callable] = None,
        system_instruction: str = "You are a helpful assistant.",
    ):
        self.client = client
        self.model_name = model_name
        self.cache = cache
        self.tools = tools or []
        self.system_instruction = system_instruction

    def ask(self, prompt: str, bypass_cache: bool = False) -> tuple[str, dict]:
        """
        Processes a prompt using semantic cache and tool calling.
        Returns: (response_text, metadata_dict)
        """

         # 1. Check Semantic Cache (unless bypassed for real-time queries)
         
        if not bypass_cache:
            cached_result = self.cache.get(prompt, self.system_instruction)
            if cached_result:
                cached_response, similarity_score = cached_result
                return cached_response, {"cached": True, "similarity": round(similarity_score, 4)}

        # 2. Configure model with system instructions and Python tools

        config = types.GenerateContentConfig(
            system_instruction=self.system_instruction or None,
            tools=self.tools if self.tools else None,
            temperature=0.2
        )

        # 3. Call Gemini (automatically executes Python tools if the model requests them)

        response = self.client.generate_content(
            model=self.model_name,
            contents=prompt,
            config=config
        )

        answer = response.text

        # 4. Store the final result in Redis semantic cache

        if not bypass_cache and answer:

            self.cache.set(prompt, answer, self.system_instruction)

        return answer, {"cached": False, "similarity": None}