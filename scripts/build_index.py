"""
Создание векторного индекса FAISS из базы знаний.

Скрипт:
1. Загружает .md документы из knowledge_base/
2. Разбивает на чанки с помощью RecursiveCharacterTextSplitter
3. Генерирует эмбеддинги через Ollama embeddinggemma
4. Сохраняет FAISS-индекс в faiss_index/

Использование:
    uv run scripts/build_index.py

Требуется запущенный Ollama: ollama serve
"""

from __future__ import annotations

import json
import time
from pathlib import Path

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS

ROOT = Path(__file__).resolve().parents[1]
KB_DIR = ROOT / "knowledge_base"
INDEX_DIR = ROOT / "faiss_index"
CHUNKS_FILE = ROOT / "knowledge_base" / "chunks.json"


def main() -> None:
    start = time.time()

    # 1. Загрузка документов
    print("Загрузка документов...")
    loader = DirectoryLoader(
        str(KB_DIR),
        glob="*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
    )
    docs = loader.load()
    print(f"  Загружено документов: {len(docs)}")

    # 2. Разбивка на чанки
    print("Разбивка на чанки...")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,       # ~150-200 слов
        chunk_overlap=200,     # перекрытие для сохранения контекста
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(docs)
    print(f"  Создано чанков: {len(chunks)}")

    # Сохраняем чанки в JSON для отладки и повторного использования
    chunks_data = []
    for i, chunk in enumerate(chunks):
        chunks_data.append({
            "id": i,
            "source": chunk.metadata.get("source", ""),
            "text": chunk.page_content,
            "word_count": len(chunk.page_content.split()),
        })
    CHUNKS_FILE.write_text(
        "\n".join(json.dumps(c, ensure_ascii=False) for c in chunks_data),
        encoding="utf-8",
    )
    print(f"  Чанки сохранены в: {CHUNKS_FILE}")

    # Статистика по чанкам
    word_counts = [c["word_count"] for c in chunks_data]
    print(f"  Слов в чанках: мин={min(word_counts)}, макс={max(word_counts)}, "
          f"среднее={sum(word_counts)/len(word_counts):.0f}")

    # 3. Создание эмбеддингов и FAISS-индекса
    print("Генерация эмбеддингов через Ollama embeddinggemma...")
    embeddings = OllamaEmbeddings(model="embeddinggemma")

    vectorstore = FAISS.from_documents(chunks, embeddings)

    # 4. Сохранение индекса
    vectorstore.save_local(str(INDEX_DIR))
    elapsed = time.time() - start
    print(f"\nГотово!")
    print(f"  Индекс сохранён в: {INDEX_DIR}")
    print(f"  Всего чанков в индексе: {len(chunks)}")
    print(f"  Время генерации: {elapsed:.1f} сек")


if __name__ == "__main__":
    main()
