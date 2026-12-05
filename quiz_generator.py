"""
Quiz Generator Module

Handles communication with the AI model to generate quiz questions
from extracted document content. Includes prompt engineering and retry logic.
"""

import os
import json
from typing import Optional
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass
class AIConfig:
    """Configuration for AI provider."""
    provider: str
    api_key: str
    model: str
    endpoint: Optional[str] = None


class QuizGenerationError(Exception):
    """Raised when quiz generation fails."""
    pass


def load_ai_config() -> AIConfig:
    """
    Load AI configuration from environment variables.
    
    Returns:
        AIConfig with provider, API key, model, and optional endpoint.
        
    Raises:
        QuizGenerationError: If required configuration is missing.
    """
    load_dotenv()
    
    provider = os.getenv("AI_PROVIDER", "openai").lower()
    api_key = os.getenv("AI_API_KEY")
    model = os.getenv("AI_MODEL", "gpt-4o-mini")
    endpoint = os.getenv("AI_ENDPOINT")
    
    if not api_key or api_key == "your-api-key-here":
        raise QuizGenerationError(
            "AI_API_KEY not configured. Please:\n"
            "  1. Copy .env.example to .env\n"
            "  2. Add your API key to .env\n"
            "  3. Get an API key from your provider (e.g., OpenAI: https://platform.openai.com/api-keys)"
        )
    
    return AIConfig(provider=provider, api_key=api_key, model=model, endpoint=endpoint)


def build_quiz_prompt(document_text: str, source_info: str) -> str:
    """
    Build the prompt for quiz generation.
    
    This is the core of prompt engineering - carefully designed to get
    consistent, high-quality, structured output from the AI model.
    
    Args:
        document_text: The extracted text from the source document.
        source_info: Information about the source (file name, page count).
        
    Returns:
        Formatted prompt string.
    """
    return f"""You are an expert educational content creator. Generate exactly 5 multiple-choice questions based ONLY on the provided source material.

SOURCE MATERIAL:
{source_info}

{document_text}

REQUIREMENTS:
1. Use ONLY information from the source material. Do not add outside knowledge.
2. Create questions that test understanding, not just memorization.
3. Mix difficulty levels: Easy, Intermediate, Challenging.
4. Each question must have exactly 4 options (A, B, C, D).
5. Only ONE correct answer per question.
6. Make incorrect options plausible but clearly wrong.
7. Avoid grammatical clues that give away the answer.
8. Each question needs: explanation, evidence from text, source page number.

OUTPUT FORMAT - Return ONLY valid JSON matching this exact schema:

{{
  "questions": [
    {{
      "question": "Question text here?",
      "options": {{
        "A": "First option",
        "B": "Second option",
        "C": "Third option",
        "D": "Fourth option"
      }},
      "correct_answer": "B",
      "explanation": "Why B is correct and others are not.",
      "evidence": "Direct quote or paraphrase from source supporting the answer.",
      "source_page": 1,
      "difficulty": "Intermediate"
    }}
  ]
}}

VALID DIFFICULTIES: "Easy", "Intermediate", "Challenging"

Generate exactly 5 questions now:"""


def call_openai_api(config: AIConfig, prompt: str) -> str:
    """
    Call the OpenAI API to generate quiz questions.
    
    Args:
        config: AI configuration.
        prompt: The prompt to send to the model.
        
    Returns:
        Raw response text from the model.
        
    Raises:
        QuizGenerationError: If API call fails.
    """
    try:
        from openai import OpenAI
    except ImportError:
        raise QuizGenerationError("openai library not installed. Run: pip install openai")
    
    client = OpenAI(
        api_key=config.api_key,
        base_url=config.endpoint if config.endpoint else None
    )
    
    try:
        response = client.chat.completions.create(
            model=config.model,
            messages=[
                {"role": "system", "content": "You are an expert educational quiz generator. Output only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,  # Low temperature for consistent, factual output
            max_tokens=4000,
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content
        if not content:
            raise QuizGenerationError("AI returned empty response")
        
        return content
        
    except Exception as e:
        raise QuizGenerationError(f"API call failed: {e}")


def generate_quiz(document_text: str, source_path: str, page_count: int, max_retries: int = 1) -> list[dict]:
    """
    Generate a quiz from document text using AI.
    
    Args:
        document_text: Extracted text from the document.
        source_path: Path to source file (for reference).
        page_count: Number of pages in source.
        max_retries: Number of retry attempts for invalid responses.
        
    Returns:
        List of 5 validated question dictionaries.
        
    Raises:
        QuizGenerationError: If generation fails after retries.
    """
    # Load and validate config
    config = load_ai_config()
    
    if config.provider != "openai":
        raise QuizGenerationError(f"Provider '{config.provider}' not yet supported. Only 'openai' is available.")
    
    # Build prompt
    source_info = f"Source: {source_path} ({page_count} page{'s' if page_count != 1 else ''})"
    prompt = build_quiz_prompt(document_text, source_info)
    
    # Attempt generation with retries
    last_error = None
    
    for attempt in range(max_retries + 1):
        try:
            raw_response = call_openai_api(config, prompt)
            
            # Validate response structure
            from quiz_validator import validate_quiz_or_raise
            questions = validate_quiz_or_raise(raw_response)
            
            return questions
            
        except Exception as e:
            last_error = e
            if attempt < max_retries:
                # Retry with a more explicit prompt
                prompt += "\n\nPREVIOUS RESPONSE WAS INVALID. Please output ONLY valid JSON matching the exact schema."
                continue
    
    # All retries exhausted
    raise QuizGenerationError(
        f"Failed to generate valid quiz after {max_retries + 1} attempt(s). "
        f"Last error: {last_error}"
    )