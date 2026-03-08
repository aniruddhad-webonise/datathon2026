"""
LLM-based symptom extraction from patient remarks.

Uses Gemini to extract structured symptom signals; validates with Pydantic.
Model and API pattern aligned with essay_rag (gemini-2.5-pro).
"""

import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

from .schema import ExtractedSymptoms

load_dotenv()

# Lazy-init model (configured once)
_model = None

# Safety settings: medical symptom terms (lump, nipple, discharge, etc.) can trigger
# content filters; use BLOCK_NONE for prototype (aligned with essay_rag)
SAFETY_SETTINGS = {
    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
}


def _get_model():
    """Lazy-init Gemini model. Uses GOOGLE_API_KEY or GOOGLE_AI_API_KEY from .env."""
    global _model
    if _model is None:
        api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GOOGLE_AI_API_KEY")
        if not api_key or len(api_key) < 10:
            raise ValueError(
                "GOOGLE_API_KEY or GOOGLE_AI_API_KEY not set. "
                "Copy .env.example to .env and add your key."
            )
        genai.configure(api_key=api_key)
        _model = genai.GenerativeModel(
            model_name="gemini-2.5-pro",
            safety_settings=SAFETY_SETTINGS,
        )
    return _model


def _load_prompt() -> str:
    """Load extraction prompt template."""
    prompt_path = Path(__file__).resolve().parent.parent.parent / "prompts" / "patient_ingestion_extract.txt"
    return prompt_path.read_text()


def extract_symptoms(remark: str) -> ExtractedSymptoms:
    """
    Extract structured symptom signals from a patient remark.

    Args:
        remark: Free-text patient complaint

    Returns:
        Validated ExtractedSymptoms

    Raises:
        ValueError: If API key missing or extraction/validation fails
    """
    if not remark or not remark.strip():
        raise ValueError("Remark cannot be empty")

    model = _get_model()
    prompt_template = _load_prompt()
    prompt = prompt_template.replace("{remark}", remark.strip())

    response = model.generate_content(prompt)

    text = response.text
    if not text:
        raise ValueError("Empty response from model")

    # Extract JSON from response (model may wrap in markdown code block)
    json_str = _extract_json(text)
    data = json.loads(json_str)

    return ExtractedSymptoms(**data)


def _extract_json(text: str) -> str:
    """Extract JSON from model output, handling markdown code blocks."""
    text = text.strip()
    # Try to find ```json ... ``` block
    match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if match:
        return match.group(1).strip()
    # Otherwise assume whole response is JSON
    return text
