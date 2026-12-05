"""
Tests for Quiz Validator Module

Tests cover validation of AI-generated quiz responses including
structure validation, question validation, and error reporting.
"""

import pytest
import json

from quiz_validator import (
    validate_quiz_structure,
    validate_single_question,
    validate_quiz_or_raise,
    ValidationResult,
    QuizValidationError
)


class TestValidateQuizStructure:
    """Tests for main quiz structure validation."""
    
    def test_valid_quiz(self):
        """Test validation passes for correct quiz structure."""
        valid_quiz = {
            "questions": [
                {
                    "question": f"Question {i}: What is {i}+{i}?",
                    "options": {"A": str(i*2-1), "B": str(i*2), "C": str(i*2+1), "D": str(i*2+2)},
                    "correct_answer": "B",
                    "explanation": f"{i}+{i} equals {i*2}",
                    "evidence": "Basic arithmetic",
                    "source_page": 1,
                    "difficulty": "Easy"
                }
                for i in range(1, 6)
            ]
        }
        
        result = validate_quiz_structure(json.dumps(valid_quiz))
        
        assert result.is_valid is True
        assert len(result.errors) == 0
        assert len(result.questions) == 5
    
    def test_invalid_json(self):
        """Test validation fails for malformed JSON."""
        result = validate_quiz_structure("not valid json {")
        
        assert result.is_valid is False
        assert any("Invalid JSON" in e for e in result.errors)
        assert len(result.questions) == 0
    
    def test_not_an_object(self):
        """Test validation fails for non-object JSON."""
        result = validate_quiz_structure('["array", "not", "object"]')
        
        assert result.is_valid is False
        assert any("JSON object" in e for e in result.errors)
    
    def test_missing_questions_key(self):
        """Test validation fails when questions key missing."""
        result = validate_quiz_structure('{"other_key": []}')
        
        assert result.is_valid is False
        assert any("questions" in e for e in result.errors)
    
    def test_questions_not_a_list(self):
        """Test validation fails when questions is not a list."""
        result = validate_quiz_structure('{"questions": "not a list"}')
        
        assert result.is_valid is False
        assert any("list" in e for e in result.errors)
    
    def test_wrong_question_count(self):
        """Test validation fails for wrong number of questions."""
        quiz = {"questions": [{}] * 3}  # Only 3 questions
        
        result = validate_quiz_structure(json.dumps(quiz))
        
        assert result.is_valid is False
        assert any("5 questions" in e for e in result.errors)
    
    def test_duplicate_questions(self):
        """Test validation detects duplicate questions."""
        quiz = {
            "questions": [
                {
                    "question": "Same question?",
                    "options": {"A": "1", "B": "2", "C": "3", "D": "4"},
                    "correct_answer": "A",
                    "explanation": "Expl",
                    "evidence": "Evi",
                    "source_page": 1,
                    "difficulty": "Easy"
                }
                for _ in range(5)
            ]
        }
        
        result = validate_quiz_structure(json.dumps(quiz))
        
        assert result.is_valid is False
        assert any("Duplicate" in e for e in result.errors)
    
    def test_case_insensitive_duplicate_detection(self):
        """Test duplicate detection is case-insensitive."""
        quiz = {
            "questions": [
                {
                    "question": "What is X?",
                    "options": {"A": "1", "B": "2", "C": "3", "D": "4"},
                    "correct_answer": "A",
                    "explanation": "Expl",
                    "evidence": "Evi",
                    "source_page": 1,
                    "difficulty": "Easy"
                },
                {
                    "question": "WHAT IS X?",  # Same question, different case
                    "options": {"A": "1", "B": "2", "C": "3", "D": "4"},
                    "correct_answer": "B",
                    "explanation": "Expl",
                    "evidence": "Evi",
                    "source_page": 1,
                    "difficulty": "Easy"
                }
            ] + [{}] * 3  # Pad to 5
        }
        
        result = validate_quiz_structure(json.dumps(quiz))
        
        assert result.is_valid is False
        assert any("Duplicate" in e for e in result.errors)


class TestValidateSingleQuestion:
    """Tests for individual question validation."""
    
    def create_base_question(self, **overrides):
        """Create a valid base question with optional overrides."""
        base = {
            "question": "Test question?",
            "options": {"A": "Opt A", "B": "Opt B", "C": "Opt C", "D": "Opt D"},
            "correct_answer": "A",
            "explanation": "Test explanation",
            "evidence": "Test evidence",
            "source_page": 1,
            "difficulty": "Easy"
        }
        base.update(overrides)
        return base
    
    def test_valid_question(self):
        """Test validation passes for correct question."""
        q = self.create_base_question()
        errors = validate_single_question(q, 1)
        assert len(errors) == 0
    
    def test_missing_question_text(self):
        """Test validation fails for missing question."""
        q = self.create_base_question(question="")
        errors = validate_single_question(q, 1)
        assert any("question" in e and "non-empty" in e for e in errors)
    
    def test_missing_options_key(self):
        """Test validation fails for missing options."""
        q = self.create_base_question()
        del q["options"]
        errors = validate_single_question(q, 1)
        assert any("options" in e for e in errors)
    
    def test_invalid_options_structure(self):
        """Test validation fails for non-dict options."""
        q = self.create_base_question(options="not a dict")
        errors = validate_single_question(q, 1)
        assert any("dictionary" in e for e in errors)
    
    def test_missing_option_keys(self):
        """Test validation fails when option keys incomplete."""
        q = self.create_base_question(options={"A": "1", "B": "2"})  # Missing C, D
        errors = validate_single_question(q, 1)
        assert any("A, B, C, D" in e for e in errors)
    
    def test_extra_option_keys(self):
        """Test validation fails when extra option keys present."""
        q = self.create_base_question(options={"A": "1", "B": "2", "C": "3", "D": "4", "E": "5"})
        errors = validate_single_question(q, 1)
        assert any("A, B, C, D" in e for e in errors)
    
    def test_empty_option_value(self):
        """Test validation fails for empty option value."""
        q = self.create_base_question(options={"A": "", "B": "2", "C": "3", "D": "4"})
        errors = validate_single_question(q, 1)
        assert any("Option A" in e and "non-empty" in e for e in errors)
    
    def test_invalid_correct_answer(self):
        """Test validation fails for invalid correct_answer."""
        q = self.create_base_question(correct_answer="E")  # Not A-D
        errors = validate_single_question(q, 1)
        assert any("correct_answer" in e and "A, B, C, D" in e for e in errors)
    
    def test_correct_answer_not_in_options(self):
        """Test validation fails when correct_answer not in options."""
        # Test with a valid letter (A-D) but not present in options dict
        q = self.create_base_question(
            options={"A": "1", "B": "2"},  # Missing C and D
            correct_answer="C"
        )
        errors = validate_single_question(q, 1)
        assert any("not found in options" in e for e in errors)
    
    def test_missing_explanation(self):
        """Test validation fails for missing explanation."""
        q = self.create_base_question(explanation="")
        errors = validate_single_question(q, 1)
        assert any("explanation" in e and "non-empty" in e for e in errors)
    
    def test_missing_evidence(self):
        """Test validation fails for missing evidence."""
        q = self.create_base_question(evidence="")
        errors = validate_single_question(q, 1)
        assert any("evidence" in e and "non-empty" in e for e in errors)
    
    def test_invalid_source_page(self):
        """Test validation fails for invalid source_page."""
        for invalid_page in [0, -1, "1", 1.5, None]:
            q = self.create_base_question(source_page=invalid_page)
            errors = validate_single_question(q, 1)
            assert any("source_page" in e and "positive integer" in e for e in errors)
    
    def test_invalid_difficulty(self):
        """Test validation fails for invalid difficulty."""
        q = self.create_base_question(difficulty="Hard")  # Not in valid set
        errors = validate_single_question(q, 1)
        assert any("difficulty" in e and "Easy" in e for e in errors)
    
    def test_all_valid_difficulties(self):
        """Test all valid difficulties pass."""
        for diff in ["Easy", "Intermediate", "Challenging"]:
            q = self.create_base_question(difficulty=diff)
            errors = validate_single_question(q, 1)
            assert len(errors) == 0, f"Difficulty {diff} failed: {errors}"
    
    def test_question_not_a_dict(self):
        """Test validation fails for non-dict question."""
        errors = validate_single_question("not a dict", 1)
        assert any("JSON object" in e for e in errors)


class TestValidateQuizOrRaise:
    """Tests for validate_quiz_or_raise function."""
    
    def test_raises_on_invalid(self):
        """Test exception raised for invalid quiz."""
        with pytest.raises(QuizValidationError) as exc_info:
            validate_quiz_or_raise('{"questions": []}')
        
        assert "Quiz validation failed" in str(exc_info.value)
        assert "5 questions" in str(exc_info.value)
    
    def test_returns_questions_on_valid(self):
        """Test returns questions for valid quiz."""
        valid_quiz = {
            "questions": [
                {
                    "question": f"Question {i}?",
                    "options": {"A": "1", "B": "2", "C": "3", "D": "4"},
                    "correct_answer": "A",
                    "explanation": "Expl",
                    "evidence": "Evi",
                    "source_page": 1,
                    "difficulty": "Easy"
                }
                for i in range(5)
            ]
        }
        
        questions = validate_quiz_or_raise(json.dumps(valid_quiz))
        
        assert len(questions) == 5
        assert all(isinstance(q, dict) for q in questions)


class TestValidationResult:
    """Tests for ValidationResult dataclass."""
    
    def test_valid_result(self):
        """Test ValidationResult for valid quiz."""
        result = ValidationResult(is_valid=True, errors=[], questions=[{"q": 1}] * 5)
        assert result.is_valid is True
        assert len(result.questions) == 5
    
    def test_invalid_result(self):
        """Test ValidationResult for invalid quiz."""
        result = ValidationResult(is_valid=False, errors=["Error 1"], questions=[])
        assert result.is_valid is False
        assert len(result.questions) == 0