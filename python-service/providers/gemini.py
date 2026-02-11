"""Google Gemini provider implementation."""

import os
import time
import asyncio
import google.generativeai as genai
from typing import Dict, Any
from .base import BaseProvider


class GeminiProvider(BaseProvider):
    """Google Gemini LLM provider."""

    def __init__(self, config: Dict[str, str]):
        super().__init__(config)
        self.api_key = config.get("api_key") or os.getenv("GOOGLE_API_KEY")
        self.model_name = config.get("model", "gemini-1.5-pro")

        if not self.api_key:
            raise ValueError("Google API key not provided. Set via config or GOOGLE_API_KEY env var")

        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(self.model_name)
        self.max_retries = 3
        self.retry_delay = 2  # Initial retry delay in seconds

    async def analyze_pr(
        self, diff: str, pr_info: Any, custom_instructions: str = None
    ) -> Dict[str, Any]:
        """Analyze PR using Google Gemini with retry logic."""
        prompt = self.build_prompt(diff, pr_info, custom_instructions)

        last_error = None
        for attempt in range(self.max_retries):
            try:
                # Generate response
                response = self.model.generate_content(
                    prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.2,  # Lower temperature for more focused responses
                        max_output_tokens=4096,
                    ),
                )

                # Parse the response
                review_data = self.parse_response(response.text)

                # Ensure all required fields are present
                return {
                    "summary": review_data.get("summary", ""),
                    "key_changes": review_data.get("key_changes", []),
                    "quality_issues": review_data.get("quality_issues", []),
                    "suggestions": review_data.get("suggestions", []),
                    "overall_rating": review_data.get("overall_rating", "NEEDS_REVIEW"),
                }

            except Exception as e:
                last_error = e
                error_str = str(e)

                # Check if it's a rate limit error
                if "429" in error_str or "quota" in error_str.lower() or "rate limit" in error_str.lower():
                    # Extract retry delay from error if available
                    retry_delay = self._extract_retry_delay(error_str)

                    if attempt < self.max_retries - 1:
                        print(f"Rate limit hit. Retrying in {retry_delay} seconds... (attempt {attempt + 1}/{self.max_retries})")
                        await asyncio.sleep(retry_delay)
                        continue
                    else:
                        raise Exception(
                            f"Rate limit exceeded after {self.max_retries} attempts. "
                            f"Please wait a few minutes and try again. "
                            f"Original error: {error_str}"
                        )

                # Check if it's a retryable error
                if attempt < self.max_retries - 1 and self._is_retryable(error_str):
                    backoff = self.retry_delay * (2 ** attempt)  # Exponential backoff
                    print(f"Retrying in {backoff} seconds... (attempt {attempt + 1}/{self.max_retries})")
                    await asyncio.sleep(backoff)
                    continue

                # Non-retryable error or last attempt
                raise Exception(f"Gemini API error: {error_str}")

        # Should not reach here, but just in case
        raise Exception(f"Gemini API error after {self.max_retries} attempts: {str(last_error)}")

    def _extract_retry_delay(self, error_str: str) -> int:
        """Extract retry delay from error message."""
        import re
        # Look for patterns like "retry in 39.119126819s" or "retry_delay { seconds: 39 }"
        match = re.search(r'retry in (\d+)\.?\d*s', error_str)
        if match:
            return int(float(match.group(1))) + 1  # Add 1 second buffer

        match = re.search(r'seconds: (\d+)', error_str)
        if match:
            return int(match.group(1)) + 1  # Add 1 second buffer

        # Default to exponential backoff if no delay specified
        return 60  # Wait 1 minute for rate limits

    def _is_retryable(self, error_str: str) -> bool:
        """Check if error is retryable."""
        retryable_errors = [
            "timeout",
            "connection",
            "network",
            "503",
            "502",
            "500"
        ]
        return any(err in error_str.lower() for err in retryable_errors)
