from __future__ import annotations

import time
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from main import process
from utils import INPUT_DIR, ensure_project_dirs


class InboxHandler(FileSystemEventHandler):
    def __init__(self, *, level: str = "medio", dry_run: bool = False):
        super().__init__()
        self.level = level
        self.dry_run = dry_run

    def on_created(self, event):
        if event.is_directory:
            return
        path = Path(event.src_path)
        if path.suffix.lower() not in {".txt", ".md", ".docx"}:
            return
        time.sleep(1)
        process(path, level=self.level, dry_run=self.dry_run)


def watch(level: str = "medio", dry_run: bool = False) -> None:
    ensure_project_dirs()
    observer = Observer()
    observer.schedule(InboxHandler(level=level, dry_run=dry_run), str(INPUT_DIR), recursive=False)
    observer.start()
    print(f"Vigilando carpeta: {INPUT_DIR}")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()


if __name__ == "__main__":
    watch()
