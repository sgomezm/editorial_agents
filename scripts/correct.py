from __future__ import annotations

from dataclasses import dataclass

from utils import GUIDES_DIR, PROMPTS_DIR, load_markdown, parse_sections


PROMPT_BY_LEVEL = {
    "suave": "corrector_suave.md",
    "medio": "corrector_medio.md",
    "intenso": "corrector_intenso.md",
}


@dataclass(slots=True)
class CorrectionResult:
    corrected_text: str
    correction_report: str
    doubts_inline: str
    raw_response: str


def correct_text(client, system_prompt: str, text: str, level: str = "medio") -> CorrectionResult:
    prompt_name = PROMPT_BY_LEVEL.get(level, PROMPT_BY_LEVEL["medio"])
    correction_prompt = load_markdown(PROMPTS_DIR / prompt_name)
    style_guide = load_markdown(GUIDES_DIR / "general.md")
    collection_guide = load_markdown(GUIDES_DIR / "coleccion-default.md")

    user_prompt = (
        f"{correction_prompt}\n\n"
        "GUÍA GENERAL:\n"
        f"{style_guide}\n\n"
        "GUÍA DE COLECCIÓN:\n"
        f"{collection_guide}\n\n"
        "Aplica la corrección con el nivel indicado y responde con las secciones exactas del prompt.\n\n"
        f"NIVEL DE INTERVENCIÓN: {level}\n\n"
        "TEXTO A CORREGIR:\n"
        f"{text}"
    )
    raw = client.generate(system_prompt=system_prompt, user_prompt=user_prompt)
    sections = parse_sections(raw, ["TEXTO_CORREGIDO", "INFORME", "DUDAS"])

    corrected = sections.get("TEXTO_CORREGIDO", text).strip()
    report = sections.get("INFORME", "").strip()
    doubts = sections.get("DUDAS", "").strip()

    return CorrectionResult(
        corrected_text=corrected,
        correction_report=report,
        doubts_inline=doubts,
        raw_response=raw.strip(),
    )
