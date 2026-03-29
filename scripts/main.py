from __future__ import annotations

import traceback
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from classify import classify_text
from correct import correct_text
from doubts import detect_doubts
from report import generate_editorial_report
from storage import create_task, init_db, update_task
from utils import (
    ARCHIVE_DIR,
    INPUT_DIR,
    OUTPUT_DIR,
    PROCESS_DIR,
    PROMPTS_DIR,
    REVIEW_DIR,
    LLMClient,
    copy_to_archive,
    dump_json,
    ensure_project_dirs,
    load_markdown,
    load_model_config,
    make_job_id,
    read_text,
    slugify,
    write_docx,
    write_text,
)


app = typer.Typer(help="Agente editorial semi-autónomo")
console = Console()


@app.command()
def init_project() -> None:
    """Crea carpetas mínimas del proyecto."""
    ensure_project_dirs()
    console.print("[green]Proyecto inicializado.[/green]")


@app.command()
def process(
    input_path: Path = typer.Argument(..., exists=True, readable=True, help="Ruta del archivo .txt, .md o .docx"),
    level: str = typer.Option("medio", "--level", "-l", help="suave, medio o intenso"),
    dry_run: bool = typer.Option(False, help="Ejecuta el flujo sin llamar a ninguna API"),
) -> None:
    """Procesa un documento completo: clasifica, corrige, detecta dudas y genera informe."""
    ensure_project_dirs()
    session_factory = init_db()
    system_prompt = load_markdown(PROMPTS_DIR / "system_prompt.md")
    client = LLMClient(load_model_config(dry_run=dry_run))

    job_id = make_job_id("editorial")
    doc_slug = slugify(input_path.name)
    working_dir = PROCESS_DIR / f"{job_id}_{doc_slug}"
    working_dir.mkdir(parents=True, exist_ok=True)

    with session_factory() as session:
        task = create_task(
            session,
            job_id=job_id,
            original_name=input_path.name,
            input_path=str(input_path),
            level=level,
        )

        try:
            original_text = read_text(input_path)
            update_task(session, task, status="processing")

            classification = classify_text(client, system_prompt, original_text)
            update_task(
                session,
                task,
                classification=classification.category,
                confidence=classification.confidence,
                status="classified",
            )

            correction = correct_text(client, system_prompt, original_text, level=level)
            update_task(session, task, status="corrected")

            doubts = detect_doubts(client, system_prompt, original_text, correction.corrected_text)
            report = generate_editorial_report(
                client,
                system_prompt,
                document_name=input_path.name,
                classification=classification.category,
                confidence=classification.confidence,
                level=level,
                original_text=original_text,
                corrected_text=correction.corrected_text,
                correction_report=correction.correction_report,
                doubts_report=doubts.content,
            )

            needs_review = bool(doubts.content.strip())
            final_root = REVIEW_DIR if needs_review else OUTPUT_DIR
            final_dir = final_root / f"{job_id}_{doc_slug}"
            final_dir.mkdir(parents=True, exist_ok=True)

            corrected_md = final_dir / f"{doc_slug}_corregido.md"
            corrected_docx = final_dir / f"{doc_slug}_corregido.docx"
            report_md = final_dir / f"{doc_slug}_informe.md"
            doubts_md = final_dir / f"{doc_slug}_dudas.md"
            meta_json = final_dir / f"{doc_slug}_metadata.json"

            write_text(corrected_md, correction.corrected_text)
            write_docx(corrected_docx, correction.corrected_text)
            write_text(report_md, report.content)
            write_text(doubts_md, doubts.content)
            dump_json(
                meta_json,
                {
                    "job_id": job_id,
                    "document": input_path.name,
                    "classification": classification.category,
                    "confidence": classification.confidence,
                    "level": level,
                    "review_required": needs_review,
                },
            )
            archived = copy_to_archive(input_path, ARCHIVE_DIR / f"{job_id}_{doc_slug}")

            update_task(
                session,
                task,
                status="completed_review" if needs_review else "completed",
                review_required=needs_review,
                output_dir=str(final_dir),
            )

            table = Table(title="Resultado del procesamiento")
            table.add_column("Campo")
            table.add_column("Valor", overflow="fold")
            table.add_row("Job ID", job_id)
            table.add_row("Documento", input_path.name)
            table.add_row("Clasificación", f"{classification.category} ({classification.confidence})")
            table.add_row("Nivel", level)
            table.add_row("Salida", str(final_dir))
            table.add_row("Archivado original", str(archived))
            table.add_row("Revisión humana", "Sí" if needs_review else "No")
            console.print(table)

        except Exception as exc:  # pragma: no cover
            update_task(session, task, status="failed", error_message=str(exc))
            error_log = working_dir / "error_traceback.txt"
            write_text(error_log, traceback.format_exc())
            console.print(f"[red]Error:[/red] {exc}")
            raise typer.Exit(code=1)


@app.command()
def process_inbox(
    level: str = typer.Option("medio", "--level", "-l"),
    dry_run: bool = typer.Option(False),
) -> None:
    """Procesa todos los archivos soportados de la carpeta entrada/."""
    ensure_project_dirs()
    files = [p for p in INPUT_DIR.iterdir() if p.is_file() and p.suffix.lower() in {".txt", ".md", ".docx"}]
    if not files:
        console.print("[yellow]No hay archivos en entrada/.[/yellow]")
        return

    for path in files:
        console.print(f"[cyan]Procesando[/cyan] {path.name}")
        process(path, level=level, dry_run=dry_run)


if __name__ == "__main__":
    app()
