"""Grok (xAI) provider implementation."""

import os
import httpx
from typing import Dict, Any
from .base import BaseProvider


class GrokProvider(BaseProvider):
    """Grok (xAI) LLM provider."""

    def __init__(self, config: Dict[str, str]):
        super().__init__(config)
        self.api_key = config.get("api_key") or os.getenv("XAI_API_KEY")
        self.model_name = config.get("model", "grok-beta")
        self.base_url = "https://api.x.ai/v1"

        if not self.api_key:
            raise ValueError("Grok API key not provided. Set via config or XAI_API_KEY env var")

    async def analyze_pr(
        self, diff: str, pr_info: Any, custom_instructions: str = None
    ) -> Dict[str, Any]:
        """Analyze PR using Grok."""
        prompt = self.build_prompt(diff, pr_info, custom_instructions)

        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self.model_name,
                        "messages": [
                            {
                                "role": "system",
                                "content": "You are an expert code reviewer. Provide thorough, constructive feedback in the requested JSON format.",
                            },
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.2,
                        "max_tokens": 4096,
                    },
                )

                if response.status_code != 200:
                    raise Exception(
                        f"Grok API returned status {response.status_code}: {response.text}"
                    )

                result = response.json()
                response_text = result["choices"][0]["message"]["content"]

                # Parse the response
                review_data = self.parse_response(response_text)

                return {
                    "summary": review_data.get("summary", ""),
                    "key_changes": review_data.get("key_changes", []),
                    "quality_issues": review_data.get("quality_issues", []),
                    "suggestions": review_data.get("suggestions", []),
                    "overall_rating": review_data.get("overall_rating", "NEEDS_REVIEW"),
                }

        except httpx.HTTPStatusError as e:
            raise Exception(f"Grok API HTTP error: {str(e)}")
        except Exception as e:
            raise Exception(f"Grok error: {str(e)}")
