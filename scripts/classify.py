from __future__ import annotations

import re
from dataclasses import dataclass

from utils import PROMPTS_DIR, load_markdown


@dataclass(slots=True)
class ClassificationResult:
    category: str
    confidence: str
    justification: str
    raw_response: str


def classify_text(client, system_prompt: str, text: str) -> ClassificationResult:
    classifier_prompt = load_markdown(PROMPTS_DIR / "clasificador.md")
    user_prompt = (
        f"{classifier_prompt}\n\n"
        "Clasifica el siguiente texto y responde exactamente con el formato indicado en el prompt.\n\n"
        "TEXTO A CLASIFICAR:\n"
        f"{text}"
    )
    raw = client.generate(system_prompt=system_prompt, user_prompt=user_prompt)

    category = _extract_line_value(raw, r"CLASIFICACIÓN\s*:\s*(.+)") or "Otro"
    confidence = _extract_line_value(raw, r"CONFIANZA\s*:\s*(.+)") or "Baja"
    justification = _extract_block(raw, "JUSTIFICACIÓN") or raw.strip()

    return ClassificationResult(
        category=category.strip(),
        confidence=confidence.strip(),
        justification=justification.strip(),
        raw_response=raw.strip(),
    )


def _extract_line_value(text: str, pattern: str) -> str | None:
    match = re.search(pattern, text, flags=re.IGNORECASE)
    return match.group(1).strip() if match else None


def _extract_block(text: str, title: str) -> str | None:
    pattern = re.compile(rf"{re.escape(title)}\s*:\s*(.+?)(?:\n[A-ZÁÉÍÓÚÑ_ ]+\s*:|$)", re.DOTALL)
    match = pattern.search(text)
    return match.group(1).strip() if match else None
