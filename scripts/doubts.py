from __future__ import annotations

from dataclasses import dataclass

from utils import PROMPTS_DIR, load_markdown


@dataclass(slots=True)
class DoubtsResult:
    content: str
    raw_response: str


def detect_doubts(client, system_prompt: str, original_text: str, corrected_text: str) -> DoubtsResult:
    doubts_prompt = load_markdown(PROMPTS_DIR / "detector_dudas.md")
    user_prompt = (
        f"{doubts_prompt}\n\n"
        "Analiza el texto y detecta solo dudas reales o problemas que requieran supervisión humana.\n\n"
        "TEXTO ORIGINAL:\n"
        f"{original_text}\n\n"
        "TEXTO CORREGIDO:\n"
        f"{corrected_text}"
    )
    raw = client.generate(system_prompt=system_prompt, user_prompt=user_prompt)
    return DoubtsResult(content=raw.strip(), raw_response=raw.strip())
