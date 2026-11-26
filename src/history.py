import json
import os
from datetime import datetime
from pathlib import Path

APP_NAME = "WindowsAutoCleaner"

LOG_DIR = Path(
    os.environ.get("ProgramData", r"C:\ProgramData")
) / APP_NAME / "Logs"

HISTORY_FILE = LOG_DIR / "history.jsonl"


def record_execution(
    operation: str,
    files_found: int = 0,
    files_deleted: int = 0,
    bytes_freed: int = 0,
    files_in_use: int = 0,
    access_denied: int = 0,
    errors: int = 0,
    days: int = 0,
    profiles: int = 1,
) -> None:
    """Adiciona uma execução ao histórico persistente compartilhado."""

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    entry = {
        "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
        "operation": operation,
        "files_found": int(files_found),
        "files_deleted": int(files_deleted),
        "bytes_freed": int(bytes_freed),
        "files_in_use": int(files_in_use),
        "access_denied": int(access_denied),
        "errors": int(errors),
        "days": int(days),
        "profiles": int(profiles),
    }

    with HISTORY_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(entry, ensure_ascii=False) + "\n")


def load_history(limit: int = 300) -> list[dict]:
    """Carrega as execuções mais recentes do histórico."""

    if not HISTORY_FILE.exists():
        return []

    try:
        content = HISTORY_FILE.read_text(encoding="utf-8")

        # Recupera registros gravados com \n literal nas versões anteriores.
        content = content.replace("\\n", "\n")

        entries = []

        for line in content.splitlines():
            if not line.strip():
                continue

            try:
                item = json.loads(line)

                if isinstance(item, dict):
                    entries.append(item)

            except json.JSONDecodeError:
                continue

        return list(reversed(entries[-limit:]))

    except OSError:
        return []


def format_history_entry(entry: dict) -> str:
    timestamp = entry.get("timestamp", "")

    try:
        date = datetime.fromisoformat(timestamp).astimezone().strftime(
            "%d/%m/%Y %H:%M:%S"
        )
    except (ValueError, TypeError):
        date = timestamp or "Data desconhecida"

    operation = entry.get("operation", "Execução")
    deleted = entry.get("files_deleted", 0)
    mb = entry.get("bytes_freed", 0) / (1024 ** 2)
    in_use = entry.get("files_in_use", 0)
    denied = entry.get("access_denied", 0)
    errors = entry.get("errors", 0)

    return (
        f"{date} — {operation} | "
        f"{deleted} arquivos excluídos | {mb:.2f} MB liberados | "
        f"Em uso: {in_use} | Acesso negado: {denied} | Erros: {errors}"
    )