"""OpenRouter API client for calling multiple LLMs."""

import asyncio
import os
import re
import time
from typing import List

import httpx
from dotenv import load_dotenv

from config import ModelConfig, QuestionConfig

load_dotenv()

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")


class ModelResult:
    """Result from a model call."""
    
    def __init__(
        self,
        model_id: str,
        model_name: str,
        success: bool,
        content: str = "",
        code: str = "",
        error: str = "",
        duration_ms: int = 0,
        tokens_used: int = 0
    ):
        self.model_id = model_id
        self.model_name = model_name
        self.success = success
        self.content = content
        self.code = code
        self.error = error
        self.duration_ms = duration_ms
        self.tokens_used = tokens_used
    
    def to_dict(self) -> dict:
        return {
            "model_id": self.model_id,
            "model_name": self.model_name,
            "success": self.success,
            "content": self.content,
            "code": self.code,
            "error": self.error,
            "duration_ms": self.duration_ms,
            "tokens_used": self.tokens_used
        }


def extract_code_from_response(content: str) -> str:
    """Extract HTML/code block from model response."""
    # Try to find ```html ... ``` block first
    html_match = re.search(r'```html\s*([\s\S]*?)```', content, re.IGNORECASE)
    if html_match:
        return html_match.group(1).strip()
    
    # Try to find any code block
    code_match = re.search(r'```\w*\s*([\s\S]*?)```', content)
    if code_match:
        return code_match.group(1).strip()
    
    # If content starts with <!DOCTYPE or <html, return as is
    if content.strip().lower().startswith(('<!doctype', '<html')):
        return content.strip()
    
    # Return original content if no code block found
    return content


async def call_single_model(
    client: httpx.AsyncClient,
    model: ModelConfig,
    question: QuestionConfig
) -> ModelResult:
    """Call a single model via OpenRouter API."""
    start_time = time.time()
    
    try:
        response = await client.post(
            OPENROUTER_API_URL,
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "HTTP-Referer": "http://localhost:5173",
                "X-Title": "LLM Battlefield",
                "Content-Type": "application/json"
            },
            json={
                "model": model.openrouter_id,
                "messages": [
                    {
                        "role": "user",
                        "content": question.prompt
                    }
                ],
                "max_tokens": 4096
            },
            timeout=180.0  # Increased timeout for slower models
        )
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        if response.status_code != 200:
            error_text = response.text[:200]  # Limit error text length
            return ModelResult(
                model_id=model.id,
                model_name=model.name,
                success=False,
                error=f"API error {response.status_code}: {error_text}",
                duration_ms=duration_ms
            )
        
        data = response.json()
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        tokens_used = data.get("usage", {}).get("total_tokens", 0)
        
        # Extract code if this is a code question
        code = ""
        if question.type == "code":
            code = extract_code_from_response(content)
        
        return ModelResult(
            model_id=model.id,
            model_name=model.name,
            success=True,
            content=content,
            code=code,
            duration_ms=duration_ms,
            tokens_used=tokens_used
        )
        
    except asyncio.TimeoutError:
        duration_ms = int((time.time() - start_time) * 1000)
        return ModelResult(
            model_id=model.id,
            model_name=model.name,
            success=False,
            error="Request timed out (180s)",
            duration_ms=duration_ms
        )
    except httpx.ReadError as e:
        duration_ms = int((time.time() - start_time) * 1000)
        return ModelResult(
            model_id=model.id,
            model_name=model.name,
            success=False,
            error=f"Connection error: {str(e)[:100]}",
            duration_ms=duration_ms
        )
    except Exception as e:
        duration_ms = int((time.time() - start_time) * 1000)
        return ModelResult(
            model_id=model.id,
            model_name=model.name,
            success=False,
            error=str(e)[:100],
            duration_ms=duration_ms
        )


async def call_all_models(
    models: List[ModelConfig],
    question: QuestionConfig
) -> List[ModelResult]:
    """Call all models concurrently for a given question."""
    async with httpx.AsyncClient() as client:
        tasks = [
            call_single_model(client, model, question)
            for model in models
        ]
        results = await asyncio.gather(*tasks)
    
    return list(results)
