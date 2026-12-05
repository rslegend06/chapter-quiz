# ChapterQuiz — AI-Powered PDF-to-Quiz Generator

## Overview

ChapterQuiz is a Python application that converts educational documents (PDF or TXT) into structured multiple-choice quizzes using generative AI. It demonstrates practical skills in document processing, AI integration, prompt engineering, data validation, and automated testing.

## Problem Addressed

Students and educators often need practice questions from textbook chapters or lecture notes. Creating high-quality questions manually is time-consuming. ChapterQuiz automates this by extracting text from documents and using an LLM to generate pedagogically sound questions with explanations and source references.

## Features

- **Document Input**: Accepts `.pdf` and `.txt` files via command line
- **Text Extraction**: Reads TXT files directly; extracts text from PDFs using `pypdf` with page boundary preservation
- **AI Quiz Generation**: Uses OpenAI API to generate exactly 5 multiple-choice questions with varying difficulty
- **Structured Output**: Requires JSON response with question, options (A-D), correct answer, explanation, evidence, source page, and difficulty
- **Validation**: Comprehensive validation of AI responses (structure, completeness, duplicates, correctness)
- **Retry Logic**: Automatic retry on invalid AI responses
- **Multiple Export Formats**: Terminal display, Markdown file, JSON file
- **Error Handling**: Clear messages for missing files, unsupported formats, empty documents, scanned PDFs, API errors
- **Security**: API keys via environment variables (`.env`); `.env` in `.gitignore`
- **Testing**: 60+ automated tests with mocked AI responses

## Technology Stack

- **Python 3.10+**
- **pypdf** — PDF text extraction
- **openai** — OpenAI API client
- **python-dotenv** — Environment variable management
- **pytest** — Testing framework
- **pytest-mock** — Mocking for tests

## Architecture

```
ChapterQuiz/
├── main.py                 # Entry point: orchestrates the workflow
├── document_processor.py   # Text extraction from TXT/PDF
├── quiz_generator.py       # AI integration & prompt engineering
├── quiz_validator.py       # JSON validation & quality checks
├── quiz_exporter.py        # Terminal, Markdown, JSON output
├── tests/                  # Automated test suite
│   ├── test_document_processor.py
│   ├── test_quiz_generator.py
│   └── test_quiz_validator.py
├── sample_documents/       # Demo content
│   └── sample_notes.txt
├── output/                 # Generated quizzes (gitignored)
├── .env.example            # Configuration template
├── .gitignore
├── requirements.txt
└── README.md
```

### Module Responsibilities

| Module | Responsibility |
|--------|----------------|
| `main.py` | CLI entry point; coordinates all steps; user confirmation before API call |
| `document_processor.py` | File validation, TXT/PDF extraction, encoding handling, scanned PDF detection |
| `quiz_generator.py` | Environment config, prompt building, OpenAI API calls, retry logic |
| `quiz_validator.py` | JSON schema validation, question structure, duplicate detection, quality checks |
| `quiz_exporter.py` | Terminal formatting, Markdown export, JSON export |

## Installation

```bash
# Clone the repository
git clone https://github.com/rslegend06/chapterquiz.git
cd chapterquiz

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure API key
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### Getting an OpenAI API Key

1. Visit [OpenAI Platform](https://platform.openai.com/api-keys)
2. Create an account or sign in
3. Generate a new API key
4. Add it to your `.env` file: `AI_API_KEY=sk-your-key-here`

**Note**: OpenAI API usage incurs costs (~$0.01-0.05 per quiz with gpt-4o-mini). The application will ask for confirmation before sending content to the API.

## Usage

```bash
# Basic usage
python main.py sample_documents/sample_notes.txt

# With a PDF
python main.py path/to/chapter.pdf
```

### Example Terminal Output

```
============================================================
  ChapterQuiz — AI-Powered PDF-to-Quiz Generator
============================================================

[1/4] Processing document: sample_documents/sample_notes.txt
      ✓ Extracted 2,847 characters from 1 page(s)
      ✓ Method: txt_direct_read

[2/4] Generating quiz with AI...
      → Sending document content to AI model...
      → This will use your OpenAI API credits (approx. $0.01-0.05 per quiz)
      Continue? (y/N): y
      ✓ Generated 5 questions

[3/4] Displaying quiz...

============================================================
CHAPTERQUIZ — PRACTICE QUIZ
============================================================
Source: sample_documents/sample_notes.txt
Generated: 2026-12-05 14:32:10
Questions: 5

Question 1:
Where does glycolysis take place in the cell?

  A. Mitochondrial matrix
  B. Cytoplasm
  C. Inner mitochondrial membrane
  D. Nucleus

Question 2:
What is the net ATP yield from glycolysis per glucose molecule?

  A. 0 ATP
  B. 2 ATP
  C. 4 ATP
  D. 6 ATP

... (Questions 3-5)

============================================================
ANSWER KEY
============================================================

Question 1: B
  Explanation: Glycolysis occurs in the cytoplasm, not in mitochondria.
  Evidence: "Glycolysis takes place in the cytoplasm and does not require oxygen."
  Source Page: 1
  Difficulty: Easy

... (Answers 2-5)

============================================================

[4/4] Exporting quiz files...
      ✓ Markdown: output/sample_notes_quiz_20261205_143210.md
      ✓ JSON: output/sample_notes_quiz_20261205_143210.json

============================================================
  Quiz generation complete!
============================================================
```

### Example Generated Quiz (Markdown)

```markdown
# ChapterQuiz — Practice Quiz

**Source:** sample_documents/sample_notes.txt  
**Generated:** 2026-12-05 14:32:10  
**Questions:** 5

---

## Questions

### Question 1
Where does glycolysis take place in the cell?

- **A.** Mitochondrial matrix
- **B.** Cytoplasm
- **C.** Inner mitochondrial membrane
- **D.** Nucleus

...

---

## Answer Key

### Question 1: **B**
**Explanation:** Glycolysis occurs in the cytoplasm, not in mitochondria.  
**Evidence:** "Glycolysis takes place in the cytoplasm and does not require oxygen."  
**Source Page:** 1  
**Difficulty:** Easy

...
```

## Testing

```bash
# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=. --cov-report=term-missing
```

### Test Coverage

- **Document Processor**: File validation, TXT extraction (encodings, empty files), PDF routing, error cases
- **Quiz Generator**: Config loading, prompt building, API call mocking, retry logic, provider validation
- **Quiz Validator**: JSON parsing, structure validation, question validation (all fields), duplicate detection, difficulty validation

Tests use mocked AI responses — **no API calls or costs during testing**.

## Privacy Considerations

- **Document content is sent to OpenAI API** for quiz generation
- The application **prompts for confirmation** before each API call
- Original documents remain **local only**
- API keys stored in `.env` (never committed)
- No telemetry, analytics, or data collection

## Limitations

1. **Scanned/image PDFs**: Cannot extract text from scanned documents (OCR not implemented)
2. **Single document**: Processes one chapter/notes file at a time
3. **Fixed 5 questions**: Cannot adjust question count in current version
4. **English only**: Prompt and output optimized for English content
5. **Requires OpenAI API**: No local/offline model support
6. **No interactive quiz mode**: Output is for independent study
7. **Human review needed**: AI-generated questions should be verified for accuracy

## Future Improvements

- Adjustable question count and difficulty distribution
- Additional formats (DOCX, EPUB, images with OCR)
- Multi-chapter processing with combined quizzes
- Interactive terminal quiz mode with scoring
- Flashcard (Anki) export format
- Support for other LLM providers (Anthropic, local models)
- Question quality rating and feedback loop
- Web interface (Streamlit/FastAPI)

## Development Process

This project was built incrementally following a structured 6-step process:

1. **Project Setup** — Directory structure, config files, dependencies
2. **Document Extraction** — TXT/PDF processing with error handling
3. **AI Integration** — Prompt engineering, API communication, JSON responses
4. **Validation** — Comprehensive response validation with retries
5. **Output** — Terminal display, Markdown, JSON export
6. **Review** — Testing, documentation, limitations

## Attribution

- **Built by**: [Your Name] with AI assistance (Claude/Nemotron)
- **AI Assistance**: Code generation, prompt engineering, test design, documentation
- **External Services**: OpenAI API for quiz generation
- **Original Implementation**: All Python code, architecture, validation logic, test cases

## License

MIT License — See LICENSE file for details.