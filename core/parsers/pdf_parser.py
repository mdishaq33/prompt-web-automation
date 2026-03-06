"""PDF resume parser: pymupdf4llm + Claude for structured extraction."""

import pymupdf4llm
from core.llm.claude_client import ClaudeClient
from core.llm.tools import RESUME_PARSE_TOOL
from core.llm.prompts import RESUME_PARSE_PROMPT


def parse_resume(filepath):
    """Parse a PDF resume into structured data.

    Two-stage process:
    1. Convert PDF to markdown using pymupdf4llm
    2. Send to Claude with forced tool_choice to extract structured fields

    Args:
        filepath: Path to the PDF file

    Returns:
        dict with structured resume data
    """
    # Stage 1: PDF -> markdown
    md_text = pymupdf4llm.to_markdown(filepath)

    if not md_text or len(md_text.strip()) < 20:
        raise ValueError("Could not extract text from PDF. The file may be image-only or corrupted.")

    # Stage 2: Claude extracts structured data
    client = ClaudeClient()
    prompt = RESUME_PARSE_PROMPT.format(resume_text=md_text)

    resume_data = client.parse_resume(
        system_prompt="You are a resume parser. Extract all structured data from the resume.",
        resume_text=prompt,
        tool=RESUME_PARSE_TOOL,
    )

    if not resume_data:
        raise ValueError("Failed to extract structured data from resume.")

    return resume_data
