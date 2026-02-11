"""Ollama provider implementation."""

import httpx
from typing import Dict, Any
from .base import BaseProvider


class OllamaProvider(BaseProvider):
    """Ollama local LLM provider."""

    def __init__(self, config: Dict[str, str]):
        super().__init__(config)
        self.base_url = config.get("base_url", "http://localhost:11434")
        self.model_name = config.get("model", "llama3")

    async def analyze_pr(
        self, diff: str, pr_info: Any, custom_instructions: str = None
    ) -> Dict[str, Any]:
        """Analyze PR using Ollama."""
        prompt = self.build_prompt(diff, pr_info, custom_instructions)

        try:
            async with httpx.AsyncClient(timeout=None) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model_name,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": 0.2,
                            "num_predict": 4096,
                        },
                    },
                )

                if response.status_code != 200:
                    raise Exception(
                        f"Ollama API returned status {response.status_code}: {response.text}"
                    )

                result = response.json()
                response_text = result.get("response", "")

                # Parse the response
                review_data = self.parse_response(response_text)

                return {
                    "summary": review_data.get("summary", ""),
                    "key_changes": review_data.get("key_changes", []),
                    "quality_issues": review_data.get("quality_issues", []),
                    "suggestions": review_data.get("suggestions", []),
                    "overall_rating": review_data.get("overall_rating", "NEEDS_REVIEW"),
                }

        except httpx.ConnectError:
            raise Exception(
                f"Could not connect to Ollama at {self.base_url}. "
                "Please ensure Ollama is running (ollama serve)"
            )
        except Exception as e:
            raise Exception(f"Ollama error: {str(e)}")
