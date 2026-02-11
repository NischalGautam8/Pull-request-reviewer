from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Optional
import time
import logging

from providers.gemini import GeminiProvider
from providers.ollama import OllamaProvider
from providers.grok import GrokProvider

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="PR Bot LLM Service", version="1.0.0")

# Request/Response Models
class PRInfo(BaseModel):
    owner: str
    repo: str
    number: int
    title: str

class ReviewRequest(BaseModel):
    diff: str
    provider: str
    custom_instructions: Optional[str] = None
    pr_info: PRInfo
    llm_config: Optional[Dict[str, str]] = None

class QualityIssue(BaseModel):
    category: str  # bug, security, performance, style
    severity: str  # high, medium, low
    description: str
    file: Optional[str] = None
    line: Optional[str] = None

class Suggestion(BaseModel):
    title: str
    description: str
    file: Optional[str] = None

class ReviewResponse(BaseModel):
    summary: str
    key_changes: List[str]
    quality_issues: List[QualityIssue]
    suggestions: List[Suggestion]
    overall_rating: str
    processing_time: float
    error: Optional[str] = None

# Provider registry
PROVIDERS = {
    "gemini": GeminiProvider,
    "ollama": OllamaProvider,
    "grok": GrokProvider,
}

@app.get("/")
async def root():
    return {"message": "PR Bot LLM Service", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": time.time()}

@app.post("/review", response_model=ReviewResponse)
async def review_pr(request: ReviewRequest):
    """
    Analyze a PR diff and generate a comprehensive review using the specified LLM provider.
    """
    start_time = time.time()

    try:
        # Validate provider
        if request.provider not in PROVIDERS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported provider: {request.provider}. Supported: {', '.join(PROVIDERS.keys())}"
            )

        # Initialize provider
        provider_class = PROVIDERS[request.provider]
        provider = provider_class(request.llm_config or {})

        logger.info(f"Processing review for PR #{request.pr_info.number} using {request.provider}")

        # Generate review
        review = await provider.analyze_pr(
            diff=request.diff,
            pr_info=request.pr_info,
            custom_instructions=request.custom_instructions
        )

        processing_time = time.time() - start_time
        review["processing_time"] = processing_time

        logger.info(f"Review completed in {processing_time:.2f}s")

        return ReviewResponse(**review)

    except Exception as e:
        logger.error(f"Error processing review: {str(e)}", exc_info=True)
        processing_time = time.time() - start_time

        return JSONResponse(
            status_code=500,
            content={
                "summary": "",
                "key_changes": [],
                "quality_issues": [],
                "suggestions": [],
                "overall_rating": "",
                "processing_time": processing_time,
                "error": str(e)
            }
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
