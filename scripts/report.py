from __future__ import annotations

from dataclasses import dataclass

from utils import PROMPTS_DIR, count_words, load_markdown


@dataclass(slots=True)
class EditorialReportResult:
    content: str
    raw_response: str


def generate_editorial_report(
    client,
    system_prompt: str,
    *,
    document_name: str,
    classification: str,
    confidence: str,
    level: str,
    original_text: str,
    corrected_text: str,
    correction_report: str,
    doubts_report: str,
) -> EditorialReportResult:
    report_prompt = load_markdown(PROMPTS_DIR / "generador_informe.md")
    original_words = count_words(original_text)
    corrected_words = count_words(corrected_text)

    user_prompt = (
        f"{report_prompt}\n\n"
        "Genera un informe editorial útil, claro y profesional, sin inventar datos.\n\n"
        f"Documento: {document_name}\n"
        f"Clasificación: {classification}\n"
        f"Confianza de clasificación: {confidence}\n"
        f"Nivel de intervención: {level}\n"
        f"Palabras originales: {original_words}\n"
        f"Palabras finales: {corrected_words}\n\n"
        "RESUMEN DEL CORRECTOR:\n"
        f"{correction_report}\n\n"
        "DUDAS DETECTADAS:\n"
        f"{doubts_report}\n\n"
        "TEXTO ORIGINAL:\n"
        f"{original_text}\n\n"
        "TEXTO CORREGIDO:\n"
        f"{corrected_text}"
    )
    raw = client.generate(system_prompt=system_prompt, user_prompt=user_prompt)
    return EditorialReportResult(content=raw.strip(), raw_response=raw.strip())
