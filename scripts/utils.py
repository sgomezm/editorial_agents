from __future__ import annotations

import json
import os
import re
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable

from docx import Document
from dotenv import load_dotenv

try:
    from openai import OpenAI
except Exception:  # pragma: no cover
    OpenAI = None  # type: ignore

try:
    from anthropic import Anthropic
except Exception:  # pragma: no cover
    Anthropic = None  # type: ignore


load_dotenv()


ROOT_DIR = Path(__file__).resolve().parents[1]
PROMPTS_DIR = ROOT_DIR / "prompts"
GUIDES_DIR = ROOT_DIR / "guiadeestilo"
DATA_DIR = ROOT_DIR / "data"
LOGS_DIR = ROOT_DIR / "logs"
INPUT_DIR = ROOT_DIR / "entrada"
PROCESS_DIR = ROOT_DIR / "proceso"
OUTPUT_DIR = ROOT_DIR / "salida"
REVIEW_DIR = ROOT_DIR / "revisar"
ARCHIVE_DIR = ROOT_DIR / "archivados"


@dataclass(slots=True)
class ModelConfig:
    provider: str
    model: str
    api_key: str | None = None
    base_url: str | None = None
    temperature: float = 0.2
    max_tokens: int = 4000
    dry_run: bool = False


class LLMClient:
    def __init__(self, config: ModelConfig):
        self.config = config
        self.provider = config.provider.lower()

        if config.dry_run:
            self.client = None
            return

        if self.provider == "openai":
            if OpenAI is None:
                raise RuntimeError("La librería openai no está disponible.")
            api_key = config.api_key or ("ollama" if config.base_url else None)
            if not api_key:
                raise RuntimeError(
                    "Falta OPENAI_API_KEY. Si usas Ollama, define OPENAI_BASE_URL y se usará api_key='ollama'."
                )
            self.client = OpenAI(api_key=api_key, base_url=config.base_url)
            return

        if self.provider == "anthropic":
            if Anthropic is None:
                raise RuntimeError("La librería anthropic no está disponible.")
            if not config.api_key:
                raise RuntimeError("Falta ANTHROPIC_API_KEY.")
            self.client = Anthropic(api_key=config.api_key)
            return

        raise RuntimeError(f"Proveedor no soportado: {config.provider}")

    def generate(self, *, system_prompt: str, user_prompt: str) -> str:
        if self.config.dry_run:
            return self._fake_response(user_prompt)

        if self.provider == "openai":
            response = self.client.chat.completions.create(
                model=self.config.model,
                temperature=self.config.temperature,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            return (response.choices[0].message.content or "").strip()

        if self.provider == "anthropic":
            response = self.client.messages.create(
                model=self.config.model,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
            parts: list[str] = []
            for block in response.content:
                text = getattr(block, "text", None)
                if text:
                    parts.append(text)
            return "\n".join(parts).strip()

        raise RuntimeError(f"Proveedor no soportado: {self.provider}")

    def _fake_response(self, user_prompt: str) -> str:
        lowered = user_prompt.lower()
        if "clasifica" in lowered or "clasificación" in lowered:
            return (
                "CLASIFICACIÓN: Artículo\n"
                "CONFIANZA: Media\n\n"
                "JUSTIFICACIÓN:\n"
                "- Texto argumentativo autónomo.\n"
                "- Presenta desarrollo expositivo.\n"
                "- No depende de una obra mayor.\n\n"
                "INDICIOS PRINCIPALES:\n"
                "Párrafos desarrollados y propósito analítico.\n\n"
                "ALTERNATIVAS CONSIDERADAS:\n"
                "Capítulo, con baja probabilidad."
            )
        if "texto_corregido" in lowered or "corrector" in lowered:
            return (
                "TEXTO_CORREGIDO:\n"
                "[MODO PRUEBA] Texto corregido de ejemplo.\n\n"
                "INFORME:\n"
                "- Corregida puntuación básica.\n"
                "- Ajustada una repetición evidente.\n\n"
                "DUDAS:\n"
                "- Revisar una afirmación factual si procede."
            )
        if "dudas" in lowered or "problemas potenciales" in lowered:
            return (
                "[CATEGORÍA 1: FRASES AMBIGUAS]\n\n"
                "Problema #1\n"
                "-----------\n"
                "UBICACIÓN: Párrafo 2\n"
                "TEXTO PROBLEMÁTICO: \"Esto podría leerse de dos formas.\"\n"
                "PROBLEMA: Referencia ambigua.\n"
                "NIVEL DE GRAVEDAD: Media\n"
                "RECOMENDACIÓN EDITORIAL:\n"
                "- Aclarar el referente exacto."
            )
        return (
            "INFORME EDITORIAL\n"
            "================\n"
            "Documento: prueba\n"
            "Estado: completado\n\n"
            "RESUMEN EJECUTIVO:\n"
            "Intervención de prueba generada en modo sin API."
        )


def load_model_config(*, dry_run: bool = False) -> ModelConfig:
    provider = os.getenv("LLM_PROVIDER", "openai")
    base_url = os.getenv("OPENAI_BASE_URL") or None
    api_key = os.getenv("OPENAI_API_KEY") or None
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    if provider.lower() == "anthropic":
        api_key = os.getenv("ANTHROPIC_API_KEY") or None
        model = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-latest")
        base_url = None

    temperature = float(os.getenv("LLM_TEMPERATURE", "0.2"))
    max_tokens = int(os.getenv("LLM_MAX_TOKENS", "4000"))
    env_dry_run = os.getenv("DRY_RUN", "false").lower() in {"1", "true", "yes", "on"}

    return ModelConfig(
        provider=provider,
        model=model,
        api_key=api_key,
        base_url=base_url,
        temperature=temperature,
        max_tokens=max_tokens,
        dry_run=dry_run or env_dry_run,
    )


def ensure_project_dirs() -> None:
    for path in [DATA_DIR, LOGS_DIR, INPUT_DIR, PROCESS_DIR, OUTPUT_DIR, REVIEW_DIR, ARCHIVE_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def read_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8")
    if suffix == ".docx":
        document = Document(str(path))
        return "\n".join(paragraph.text for paragraph in document.paragraphs).strip()
    raise ValueError(f"Formato no soportado: {suffix}")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def write_docx(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    document = Document()
    for block in content.split("\n"):
        document.add_paragraph(block)
    document.save(str(path))


def load_markdown(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def make_job_id(prefix: str = "job") -> str:
    return f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"


def slugify(filename: str) -> str:
    name = Path(filename).stem
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", name).strip("-").lower()
    return slug or "documento"


def count_words(text: str) -> int:
    return len(re.findall(r"\S+", text))


def strip_code_fences(text: str) -> str:
    cleaned = text.strip()
    if cleaned.startswith("```") and cleaned.endswith("```"):
        lines = cleaned.splitlines()
        if len(lines) >= 3:
            return "\n".join(lines[1:-1]).strip()
    return cleaned


def parse_sections(text: str, section_names: Iterable[str]) -> dict[str, str]:
    cleaned = strip_code_fences(text)
    names = list(section_names)
    pattern = re.compile(
        r"^(%s)\s*:\s*$" % "|".join(re.escape(name) for name in names),
        flags=re.MULTILINE,
    )
    matches = list(pattern.finditer(cleaned))
    sections: dict[str, str] = {}
    if not matches:
        return {names[0]: cleaned} if names else {}

    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(cleaned)
        sections[match.group(1)] = cleaned[start:end].strip()
    return sections


def copy_to_archive(source: Path, destination_dir: Path) -> Path:
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / source.name
    shutil.copy2(source, destination)
    return destination


def dump_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
