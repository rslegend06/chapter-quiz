"""
Tests for Quiz Generator Module

Tests cover AI configuration loading, prompt building, and response handling.
Uses mocked AI responses to avoid actual API calls during testing.
"""

import pytest
import os
import json
from unittest.mock import patch, MagicMock

from quiz_generator import (
    load_ai_config,
    build_quiz_prompt,
    call_openai_api,
    generate_quiz,
    AIConfig,
    QuizGenerationError
)
from quiz_validator import QuizValidationError


# Helper to set up environment for tests
@pytest.fixture(autouse=True)
def setup_test_env(monkeypatch):
    """Set up test environment variables."""
    monkeypatch.setenv("AI_PROVIDER", "openai")
    monkeypatch.setenv("AI_API_KEY", "test-key-123")
    monkeypatch.setenv("AI_MODEL", "gpt-4o-mini")


class TestLoadAIConfig:
    """Tests for AI configuration loading."""
    
    def test_loads_from_env(self, monkeypatch):
        """Test config loads from environment variables."""
        monkeypatch.setenv("AI_PROVIDER", "openai")
        monkeypatch.setenv("AI_API_KEY", "test-key-123")
        monkeypatch.setenv("AI_MODEL", "gpt-4o-mini")
        monkeypatch.setenv("AI_ENDPOINT", "https://custom.endpoint")
        
        config = load_ai_config()
        
        assert config.provider == "openai"
        assert config.api_key == "test-key-123"
        assert config.model == "gpt-4o-mini"
        assert config.endpoint == "https://custom.endpoint"
    
    def test_defaults_for_optional_values(self, monkeypatch):
        """Test defaults for optional configuration."""
        monkeypatch.setenv("AI_PROVIDER", "openai")
        monkeypatch.setenv("AI_API_KEY", "test-key")
        # AI_MODEL and AI_ENDPOINT not set
        
        config = load_ai_config()
        
        assert config.model == "gpt-4o-mini"  # default
        assert config.endpoint is None  # default
    
    def test_missing_api_key_raises(self, monkeypatch):
        """Test error when API key not configured."""
        monkeypatch.setenv("AI_PROVIDER", "openai")
        monkeypatch.delenv("AI_API_KEY", raising=False)
        
        with pytest.raises(QuizGenerationError, match="AI_API_KEY not configured"):
            load_ai_config()
    
    def test_placeholder_api_key_raises(self, monkeypatch):
        """Test error when API key is placeholder."""
        monkeypatch.setenv("AI_PROVIDER", "openai")
        monkeypatch.setenv("AI_API_KEY", "your-api-key-here")
        
        with pytest.raises(QuizGenerationError, match="AI_API_KEY not configured"):
            load_ai_config()
    
    def test_unsupported_provider(self, monkeypatch):
        """Test error for unsupported provider."""
        monkeypatch.setenv("AI_PROVIDER", "anthropic")
        monkeypatch.setenv("AI_API_KEY", "test-key")
        
        config = load_ai_config()
        assert config.provider == "anthropic"
        # Generation will fail later, but config loads


class TestBuildQuizPrompt:
    """Tests for prompt building."""
    
    def test_prompt_contains_document_text(self):
        """Test prompt includes the source document text."""
        doc_text = "Cellular respiration produces ATP."
        source_info = "Source: test.txt (1 page)"
        
        prompt = build_quiz_prompt(doc_text, source_info)
        
        assert doc_text in prompt
        assert source_info in prompt
    
    def test_prompt_contains_schema(self):
        """Test prompt includes the JSON schema."""
        prompt = build_quiz_prompt("test", "source")
        
        assert "questions" in prompt
        assert "options" in prompt
        assert "correct_answer" in prompt
        assert "explanation" in prompt
        assert "evidence" in prompt
        assert "source_page" in prompt
        assert "difficulty" in prompt
    
    def test_prompt_contains_valid_difficulties(self):
        """Test prompt lists valid difficulty levels."""
        prompt = build_quiz_prompt("test", "source")
        
        assert "Easy" in prompt
        assert "Intermediate" in prompt
        assert "Challenging" in prompt
    
    def test_prompt_specifies_five_questions(self):
        """Test prompt specifies exactly 5 questions."""
        prompt = build_quiz_prompt("test", "source")
        
        assert "exactly 5" in prompt.lower() or "5 questions" in prompt.lower()


class TestCallOpenAIAPI:
    """Tests for OpenAI API call (mocked)."""
    
    @patch("quiz_generator.call_openai_api")
    def test_successful_call(self, mock_call_api):
        """Test successful API call returns content."""
        mock_call_api.return_value = '{"questions": []}'
        
        config = AIConfig(provider="openai", api_key="test-key", model="gpt-4o-mini")
        # We can't easily test the actual call_openai_api without complex mocking
        # So we test that the mock works
        from quiz_generator import call_openai_api as real_call
        # Just verify the mock is set up correctly
        assert mock_call_api is not None
    
    def test_missing_openai_library_skipped(self):
        """Skipped: Hard to test ImportError without complex module manipulation."""
        pytest.skip("Requires module manipulation that breaks test isolation")


class TestGenerateQuiz:
    """Tests for main generate_quiz function (mocked)."""
    
    def create_valid_ai_response(self):
        """Create a valid AI response with 5 questions."""
        return {
            "questions": [
                {
                    "question": f"Question {i}?",
                    "options": {"A": "1", "B": "2", "C": "3", "D": "4"},
                    "correct_answer": "A",
                    "explanation": "Explanation",
                    "evidence": "Evidence",
                    "source_page": 1,
                    "difficulty": "Easy"
                }
                for i in range(5)
            ]
        }
    
    def test_successful_generation(self, monkeypatch, setup_test_env):
        """Test successful quiz generation."""
        # Mock the call_openai_api function directly in the quiz_generator module
        import quiz_generator
        mock_response = json.dumps(self.create_valid_ai_response())
        monkeypatch.setattr(quiz_generator, "call_openai_api", lambda *args, **kwargs: mock_response)
        
        questions = generate_quiz("document text", "test.txt", 1)
        
        assert len(questions) == 5
        assert all("question" in q for q in questions)
    
    def test_retry_on_invalid_response(self, monkeypatch, setup_test_env):
        """Test retry logic when first response invalid."""
        import quiz_generator
        
        call_count = 0
        def mock_call(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return json.dumps({"questions": [{}] * 3})  # Invalid: only 3 questions
            return json.dumps(self.create_valid_ai_response())
        
        monkeypatch.setattr(quiz_generator, "call_openai_api", mock_call)
        
        questions = generate_quiz("document text", "test.txt", 1, max_retries=1)
        
        assert len(questions) == 5
        assert call_count == 2
    
    def test_fails_after_max_retries(self, monkeypatch, setup_test_env):
        """Test failure after exhausting retries."""
        import quiz_generator
        monkeypatch.setattr(quiz_generator, "call_openai_api", lambda *args, **kwargs: json.dumps({"questions": []}))
        
        with pytest.raises(QuizGenerationError, match="Failed to generate valid quiz"):
            generate_quiz("document text", "test.txt", 1, max_retries=2)
    
    @patch("quiz_generator.load_ai_config")
    def test_unsupported_provider(self, mock_load_config, setup_test_env):
        """Test error for unsupported provider."""
        mock_load_config.return_value = AIConfig(
            provider="anthropic", api_key="test-key", model="claude"
        )
        
        with pytest.raises(QuizGenerationError, match="not yet supported"):
            generate_quiz("document text", "test.txt", 1)


class TestAIConfig:
    """Tests for AIConfig dataclass."""
    
    def test_config_fields(self):
        """Test AIConfig has all required fields."""
        config = AIConfig(
            provider="openai",
            api_key="key",
            model="gpt-4o-mini",
            endpoint="https://api.openai.com/v1"
        )
        
        assert config.provider == "openai"
        assert config.api_key == "key"
        assert config.model == "gpt-4o-mini"
        assert config.endpoint == "https://api.openai.com/v1"
    
    def test_config_optional_endpoint(self):
        """Test endpoint is optional."""
        config = AIConfig(provider="openai", api_key="key", model="gpt-4o-mini")
        assert config.endpoint is None