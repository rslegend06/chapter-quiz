#!/usr/bin/env python3
"""
ChapterQuiz — AI-Powered PDF-to-Quiz Generator

Main entry point for the application.
Orchestrates document processing, AI quiz generation, validation, and export.
"""

import sys
from pathlib import Path

# Add the current directory to Python path for imports
sys.path.insert(0, str(Path(__file__).parent))

from document_processor import extract_document, DocumentProcessorError
from quiz_generator import generate_quiz, QuizGenerationError
from quiz_exporter import display_quiz_terminal, export_quiz
from quiz_validator import QuizValidationError


def print_banner():
    """Print application banner."""
    print("\n" + "=" * 60)
    print("  ChapterQuiz - AI-Powered PDF-to-Quiz Generator")
    print("=" * 60)


def print_usage():
    """Print usage instructions."""
    print("\nUsage: python main.py <document_path>")
    print("\nSupported formats: .txt, .pdf")
    print("\nExample: python main.py sample_documents/sample_notes.txt")
    print("\nConfiguration:")
    print("  1. Copy .env.example to .env")
    print("  2. Add your OpenAI API key to .env")
    print("  3. Get an API key at: https://platform.openai.com/api-keys")


def main():
    """Main application entry point."""
    print_banner()
    
    # Check command line arguments
    if len(sys.argv) != 2:
        print_usage()
        sys.exit(1)
    
    document_path = sys.argv[1]
    
    try:
        # Step 1: Extract document text
        print(f"\n[1/4] Processing document: {document_path}")
        doc_content = extract_document(document_path)
        print(f"      [OK] Extracted {doc_content.char_count:,} characters from {doc_content.page_count} page(s)")
        print(f"      [OK] Method: {doc_content.extraction_method}")
        
        # Step 2: Generate quiz with AI
        print(f"\n[2/4] Generating quiz with AI...")
        print(f"      -> Sending document content to AI model...")
        print(f"      -> This will use your OpenAI API credits (approx. $0.01-0.05 per quiz)")
        
        # Confirm before sending to AI
        confirm = input("      Continue? (y/N): ").strip().lower()
        if confirm != 'y':
            print("      Cancelled by user.")
            sys.exit(0)
        
        questions = generate_quiz(
            document_text=doc_content.text,
            source_path=document_path,
            page_count=doc_content.page_count
        )
        print(f"      [OK] Generated {len(questions)} questions")
        
        # Step 3: Display quiz
        print(f"\n[3/4] Displaying quiz...")
        display_quiz_terminal(questions, document_path)
        
        # Step 4: Export files
        print(f"\n[4/4] Exporting quiz files...")
        output_dir = Path(__file__).parent / "output"
        md_path, json_path = export_quiz(questions, document_path, output_dir)
        print(f"      [OK] Markdown: {md_path}")
        print(f"      [OK] JSON: {json_path}")
        
        print("\n" + "=" * 60)
        print("  Quiz generation complete!")
        print("=" * 60)
        
    except DocumentProcessorError as e:
        print(f"\n[ERROR] Document Error: {e}")
        sys.exit(1)
        
    except QuizGenerationError as e:
        print(f"\n[ERROR] Generation Error: {e}")
        sys.exit(1)
        
    except QuizValidationError as e:
        print(f"\n[ERROR] Validation Error: {e}")
        sys.exit(1)
        
    except KeyboardInterrupt:
        print("\n\nCancelled by user.")
        sys.exit(1)
        
    except Exception as e:
        print(f"\n[ERROR] Unexpected Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()