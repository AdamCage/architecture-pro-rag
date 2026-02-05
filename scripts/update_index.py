"""
Автоматическое обновление индекса базы знаний (Задание 6).

Скрипт:
1. Сканирует knowledge_base/ на наличие новых или изменённых файлов
2. Сравнивает с предыдущим состоянием (файл .index_state.json)
3. Если есть изменения — пересоздаёт чанки, эмбеддинги и FAISS-индекс
4. Логирует процесс в logs/update.log

Источник данных: локальная папка knowledge_base/
Периодический запуск: cron (Linux) или Task Scheduler (Windows)

Использование:
    uv run scripts/update_index.py

Cron-пример (каждый день в 06:00):
    0 6 * * * cd /path/to/project && uv run scripts/update_index.py
"""

from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS

ROOT = Path(__file__).resolve().parents[1]
KB_DIR = ROOT / "knowledge_base"
INDEX_DIR = ROOT / "faiss_index"
LOGS_DIR = ROOT / "logs"
STATE_FILE = ROOT / ".index_state.json"

EMBED_MODEL = "embeddinggemma"


def log(msg: str, log_lines: list[str]) -> None:
    """Печатает и сохраняет сообщение лога."""
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    line = f"[{ts}] {msg}"
    print(line)
    log_lines.append(line)


def file_hash(path: Path) -> str:
    """Вычисляет SHA256-хеш файла."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def scan_files(directory: Path) -> dict[str, str]:
    """Возвращает {относительный_путь: hash} для всех .md файлов."""
    state: dict[str, str] = {}
    for f in sorted(directory.glob("*.md")):
        rel = f.name
        state[rel] = file_hash(f)
    return state


def load_state() -> dict[str, str]:
    """Загружает предыдущее состояние индекса."""
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {}


def save_state(state: dict[str, str]) -> None:
    """Сохраняет текущее состояние."""
    STATE_FILE.write_text(
        json.dumps(state, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def detect_changes(old: dict, new: dict) -> tuple[list[str], list[str], list[str]]:
    """Определяет добавленные, изменённые и удалённые файлы."""
    added = [f for f in new if f not in old]
    removed = [f for f in old if f not in new]
    modified = [f for f in new if f in old and new[f] != old[f]]
    return added, modified, removed


def rebuild_index(log_lines: list[str]) -> int:
    """Полная пересборка индекса. Возвращает количество чанков."""
    log("Loading documents...", log_lines)
    loader = DirectoryLoader(
        str(KB_DIR), glob="*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
    )
    docs = loader.load()
    log(f"  Documents loaded: {len(docs)}", log_lines)

    log("Splitting into chunks...", log_lines)
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, chunk_overlap=200,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(docs)
    log(f"  Chunks created: {len(chunks)}", log_lines)

    log("Generating embeddings and building FAISS index...", log_lines)
    embeddings = OllamaEmbeddings(model=EMBED_MODEL)
    vectorstore = FAISS.from_documents(chunks, embeddings)
    vectorstore.save_local(str(INDEX_DIR))
    log(f"  Index saved to: {INDEX_DIR}", log_lines)

    return len(chunks)


def main() -> None:
    start = time.time()
    log_lines: list[str] = []

    log("=" * 50, log_lines)
    log("START index update", log_lines)

    # 1. Сканируем файлы
    old_state = load_state()
    new_state = scan_files(KB_DIR)
    added, modified, removed = detect_changes(old_state, new_state)

    log(f"Files in knowledge_base: {len(new_state)}", log_lines)
    log(f"  Added: {len(added)} {added if added else ''}", log_lines)
    log(f"  Modified: {len(modified)} {modified if modified else ''}", log_lines)
    log(f"  Removed: {len(removed)} {removed if removed else ''}", log_lines)

    # 2. Если есть изменения — пересобираем индекс
    if added or modified or removed:
        log("Changes detected, rebuilding index...", log_lines)
        try:
            num_chunks = rebuild_index(log_lines)
            save_state(new_state)
            elapsed = time.time() - start
            log(f"DONE. Chunks: {num_chunks}, Time: {elapsed:.1f}s, Errors: 0", log_lines)
        except Exception as e:
            log(f"ERROR: {type(e).__name__}: {e}", log_lines)
    else:
        log("No changes detected, index is up to date.", log_lines)

    log("END index update", log_lines)
    log("=" * 50, log_lines)

    # 3. Сохраняем лог
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOGS_DIR / "update.log"
    with log_file.open("a", encoding="utf-8") as f:
        f.write("\n".join(log_lines) + "\n")

    print(f"\nLog saved to: {log_file}")


if __name__ == "__main__":
    main()
