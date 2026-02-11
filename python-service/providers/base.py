"""Base provider interface for LLM providers."""

from abc import ABC, abstractmethod
from typing import Dict, List, Any


class BaseProvider(ABC):
    """Abstract base class for LLM providers."""

    def __init__(self, config: Dict[str, str]):
        """Initialize provider with configuration."""
        self.config = config

    @abstractmethod
    async def analyze_pr(
        self, diff: str, pr_info: Any, custom_instructions: str = None
    ) -> Dict[str, Any]:
        """
        Analyze a PR diff and return structured review data.

        Args:
            diff: The git diff string
            pr_info: PR metadata (owner, repo, number, title)
            custom_instructions: Optional user-provided review instructions

        Returns:
            Dictionary with review data including summary, key_changes,
            quality_issues, suggestions, and overall_rating
        """
        pass

    def build_prompt(self, diff: str, pr_info: Any, custom_instructions: str = None) -> str:
        """Build the prompt for the LLM."""
        base_prompt = f"""You are an expert code reviewer. Analyze the following GitHub pull request and provide a comprehensive review.

**PR Information:**
- Repository: {pr_info.owner}/{pr_info.repo}
- PR Number: #{pr_info.number}
- Title: {pr_info.title}

**Git Diff:**
```diff
{diff}
```

"""

        if custom_instructions:
            base_prompt += f"\n**Additional Instructions:**\n{custom_instructions}\n\n"

        base_prompt += """**Please provide your review in the following JSON format:**

```json
{
  "summary": "A brief 2-3 sentence overview of what this PR does and its main purpose",
  "key_changes": [
    "List of 3-5 key changes made in this PR",
    "Each item should be a concise bullet point"
  ],
  "quality_issues": [
    {
      "category": "bug|security|performance|style",
      "severity": "high|medium|low",
      "description": "Detailed description of the issue",
      "file": "path/to/file.ext (if applicable)",
      "line": "line_number or range (if applicable)"
    }
  ],
  "suggestions": [
    {
      "title": "Short title for the suggestion",
      "description": "Detailed explanation of the improvement",
      "file": "path/to/file.ext (if applicable)"
    }
  ],
  "overall_rating": "APPROVED|APPROVED_WITH_COMMENTS|NEEDS_CHANGES"
}
```

Focus on:
1. Code quality and best practices
2. Potential bugs or security vulnerabilities
3. Performance implications
4. Maintainability and readability
5. Testing considerations

Provide constructive, actionable feedback. Be thorough but concise.
"""

        return base_prompt

    def parse_response(self, response_text: str) -> Dict[str, Any]:
        """Parse LLM response and extract JSON."""
        import json
        import re

        # Try to extract JSON from code blocks
        json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response_text, re.DOTALL)
        if json_match:
            json_text = json_match.group(1)
        else:
            # Try to find JSON without code blocks
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                json_text = json_match.group(0)
            else:
                raise ValueError("No JSON found in response")

        try:
            data = json.loads(json_text)
            return data
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse JSON: {e}")
