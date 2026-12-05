"""
Quiz Validator Module

Validates AI-generated quiz responses to ensure they meet all structural
and content requirements before being presented to the user.
"""

from typing import Any
from dataclasses import dataclass
import json


@dataclass
class ValidationResult:
    """Result of quiz validation."""
    is_valid: bool
    errors: list[str]
    questions: list[dict]  # Validated questions (empty if invalid)


class QuizValidationError(Exception):
    """Raised when quiz validation fails."""
    pass


REQUIRED_QUESTION_KEYS = {
    "question", "options", "correct_answer", "explanation", "evidence", "source_page", "difficulty"
}

VALID_DIFFICULTIES = {"Easy", "Intermediate", "Challenging"}
VALID_OPTIONS = {"A", "B", "C", "D"}


def validate_quiz_structure(raw_response: str) -> ValidationResult:
    """
    Validate the complete AI response structure.
    
    Args:
        raw_response: Raw string response from the AI model.
        
    Returns:
        ValidationResult with validation status and any errors.
    """
    errors = []
    
    # Parse JSON
    try:
        data = json.loads(raw_response)
    except json.JSONDecodeError as e:
        return ValidationResult(
            is_valid=False,
            errors=[f"Invalid JSON: {e}"],
            questions=[]
        )
    
    # Check top-level structure
    if not isinstance(data, dict):
        return ValidationResult(
            is_valid=False,
            errors=["Response must be a JSON object"],
            questions=[]
        )
    
    if "questions" not in data:
        return ValidationResult(
            is_valid=False,
            errors=["Missing 'questions' key in response"],
            questions=[]
        )
    
    questions = data["questions"]
    
    if not isinstance(questions, list):
        return ValidationResult(
            is_valid=False,
            errors=["'questions' must be a list"],
            questions=[]
        )
    
    # Validate question count
    if len(questions) != 5:
        errors.append(f"Expected exactly 5 questions, got {len(questions)}")
    
    # Validate each question
    validated_questions = []
    seen_questions = set()
    
    for i, q in enumerate(questions):
        q_errors = validate_single_question(q, i + 1)
        errors.extend(q_errors)
        
        if not q_errors:
            # Check for duplicates (based on question text)
            q_text = q.get("question", "").strip().lower()
            if q_text in seen_questions:
                errors.append(f"Question {i + 1}: Duplicate question detected")
            else:
                seen_questions.add(q_text)
                validated_questions.append(q)
    
    is_valid = len(errors) == 0
    
    return ValidationResult(
        is_valid=is_valid,
        errors=errors,
        questions=validated_questions if is_valid else []
    )


def validate_single_question(question: dict, index: int) -> list[str]:
    """
    Validate a single question object.
    
    Args:
        question: Question dictionary from AI response.
        index: Question number (1-based) for error messages.
        
    Returns:
        List of error messages (empty if valid).
    """
    errors = []
    prefix = f"Question {index}"
    
    if not isinstance(question, dict):
        return [f"{prefix}: Must be a JSON object"]
    
    # Check all required keys present
    missing_keys = REQUIRED_QUESTION_KEYS - set(question.keys())
    if missing_keys:
        errors.append(f"{prefix}: Missing required keys: {', '.join(sorted(missing_keys))}")
    
    # If missing keys, can't validate further
    if missing_keys:
        return errors
    
    # Validate question text
    q_text = question.get("question", "")
    if not isinstance(q_text, str) or not q_text.strip():
        errors.append(f"{prefix}: 'question' must be a non-empty string")
    
    # Validate options
    options = question.get("options", {})
    if not isinstance(options, dict):
        errors.append(f"{prefix}: 'options' must be a dictionary")
    else:
        option_keys = set(options.keys())
        if option_keys != VALID_OPTIONS:
            errors.append(f"{prefix}: Options must have exactly keys A, B, C, D. Got: {sorted(option_keys)}")
        else:
            for key in VALID_OPTIONS:
                val = options.get(key, "")
                if not isinstance(val, str) or not val.strip():
                    errors.append(f"{prefix}: Option {key} must be a non-empty string")
    
    # Validate correct_answer
    correct = question.get("correct_answer", "")
    if not isinstance(correct, str) or correct not in VALID_OPTIONS:
        errors.append(f"{prefix}: 'correct_answer' must be one of A, B, C, D")
    elif correct not in options:
        errors.append(f"{prefix}: 'correct_answer' '{correct}' not found in options")
    
    # Validate explanation
    explanation = question.get("explanation", "")
    if not isinstance(explanation, str) or not explanation.strip():
        errors.append(f"{prefix}: 'explanation' must be a non-empty string")
    
    # Validate evidence
    evidence = question.get("evidence", "")
    if not isinstance(evidence, str) or not evidence.strip():
        errors.append(f"{prefix}: 'evidence' must be a non-empty string")
    
    # Validate source_page
    source_page = question.get("source_page")
    if not isinstance(source_page, int) or source_page < 1:
        errors.append(f"{prefix}: 'source_page' must be a positive integer")
    
    # Validate difficulty
    difficulty = question.get("difficulty", "")
    if difficulty not in VALID_DIFFICULTIES:
        errors.append(
            f"{prefix}: 'difficulty' must be one of {', '.join(VALID_DIFFICULTIES)}. Got: '{difficulty}'"
        )
    
    return errors


def validate_quiz_or_raise(raw_response: str) -> list[dict]:
    """
    Validate quiz response and raise exception if invalid.
    
    Args:
        raw_response: Raw string response from the AI model.
        
    Returns:
        List of validated question dictionaries.
        
    Raises:
        QuizValidationError: If validation fails, with all errors.
    """
    result = validate_quiz_structure(raw_response)
    
    if not result.is_valid:
        error_msg = "Quiz validation failed:\n" + "\n".join(f"  - {e}" for e in result.errors)
        raise QuizValidationError(error_msg)
    
    return result.questions