"""
Quiz Exporter Module

Handles formatting and exporting quizzes to different formats:
- Terminal display (interactive)
- Markdown file (readable)
- JSON file (structured data)
"""

from pathlib import Path
from typing import List
from datetime import datetime
import json


def format_question_terminal(question: dict, index: int) -> str:
    """Format a single question for terminal display."""
    lines = []
    lines.append(f"\nQuestion {index}:")
    lines.append(f"  {question['question']}")
    lines.append("")
    
    for opt_key in ['A', 'B', 'C', 'D']:
        lines.append(f"  {opt_key}. {question['options'][opt_key]}")
    
    return "\n".join(lines)


def format_answer_key_terminal(questions: List[dict]) -> str:
    """Format the answer key for terminal display."""
    lines = []
    lines.append("\n" + "=" * 60)
    lines.append("ANSWER KEY")
    lines.append("=" * 60)
    
    for i, q in enumerate(questions, 1):
        correct = q['correct_answer']
        lines.append(f"\nQuestion {i}: {correct}")
        lines.append(f"  Explanation: {q['explanation']}")
        lines.append(f"  Evidence: {q['evidence']}")
        lines.append(f"  Source Page: {q['source_page']}")
        lines.append(f"  Difficulty: {q['difficulty']}")
    
    return "\n".join(lines)


def display_quiz_terminal(questions: List[dict], source_path: str) -> None:
    """Display the complete quiz in the terminal."""
    print("\n" + "=" * 60)
    print("CHAPTERQUIZ - PRACTICE QUIZ")
    print("=" * 60)
    print(f"Source: {source_path}")
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Questions: {len(questions)}")
    
    for i, q in enumerate(questions, 1):
        print(format_question_terminal(q, i))
    
    print(format_answer_key_terminal(questions))
    print("\n" + "=" * 60)


def export_to_markdown(questions: List[dict], source_path: str, output_path: Path) -> None:
    """
    Export quiz to a readable Markdown file.
    
    Args:
        questions: List of validated question dictionaries.
        source_path: Source document path.
        output_path: Path to write the Markdown file.
    """
    lines = []
    lines.append("# ChapterQuiz — Practice Quiz\n")
    lines.append(f"**Source:** {source_path}  ")
    lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ")
    lines.append(f"**Questions:** {len(questions)}\n")
    lines.append("---\n")
    
    # Questions section
    lines.append("## Questions\n")
    
    for i, q in enumerate(questions, 1):
        lines.append(f"### Question {i}\n")
        lines.append(f"{q['question']}\n")
        lines.append("")
        
        for opt_key in ['A', 'B', 'C', 'D']:
            lines.append(f"- **{opt_key}.** {q['options'][opt_key]}")
        
        lines.append("\n")
    
    lines.append("---\n")
    
    # Answer key section
    lines.append("## Answer Key\n")
    
    for i, q in enumerate(questions, 1):
        correct = q['correct_answer']
        lines.append(f"### Question {i}: **{correct}**\n")
        lines.append(f"**Explanation:** {q['explanation']}\n")
        lines.append(f"**Evidence:** {q['evidence']}\n")
        lines.append(f"**Source Page:** {q['source_page']}  ")
        lines.append(f"**Difficulty:** {q['difficulty']}\n")
    
    output_path.write_text("\n".join(lines), encoding="utf-8")


def export_to_json(questions: List[dict], source_path: str, output_path: Path) -> None:
    """
    Export quiz to structured JSON file.
    
    Args:
        questions: List of validated question dictionaries.
        source_path: Source document path.
        output_path: Path to write the JSON file.
    """
    data = {
        "metadata": {
            "source": source_path,
            "generated_at": datetime.now().isoformat(),
            "question_count": len(questions),
            "generator": "ChapterQuiz"
        },
        "questions": questions
    }
    
    output_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def export_quiz(questions: List[dict], source_path: str, output_dir: Path) -> tuple[Path, Path]:
    """
    Export quiz to both Markdown and JSON formats.
    
    Args:
        questions: List of validated question dictionaries.
        source_path: Source document path.
        output_dir: Directory to write output files.
        
    Returns:
        Tuple of (markdown_path, json_path).
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    source_name = Path(source_path).stem
    
    md_path = output_dir / f"{source_name}_quiz_{timestamp}.md"
    json_path = output_dir / f"{source_name}_quiz_{timestamp}.json"
    
    export_to_markdown(questions, source_path, md_path)
    export_to_json(questions, source_path, json_path)
    
    return md_path, json_path