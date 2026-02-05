"""
Тестовый поиск по FAISS-индексу.

Использование:
    uv run scripts/search_index.py "your query" [k]

Пример:
    uv run scripts/search_index.py "Who is Kael Vorthan?" 3
"""

from __future__ import annotations

import sys
from pathlib import Path

from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS

ROOT = Path(__file__).resolve().parents[1]
INDEX_DIR = ROOT / "faiss_index"


def main() -> None:
    if len(sys.argv) < 2:
        print('Использование: uv run scripts/search_index.py "запрос" [k]')
        sys.exit(1)

    query = sys.argv[1]
    k = int(sys.argv[2]) if len(sys.argv) >= 3 else 3

    if not INDEX_DIR.exists():
        raise SystemExit(f"Индекс не найден: {INDEX_DIR}")

    embeddings = OllamaEmbeddings(model="embeddinggemma")
    vectorstore = FAISS.load_local(
        str(INDEX_DIR), embeddings, allow_dangerous_deserialization=True
    )

    results = vectorstore.similarity_search_with_score(query, k=k)

    print(f"Запрос: {query}")
    print(f"Top-{k} результатов:\n")
    for rank, (doc, score) in enumerate(results, 1):
        source = doc.metadata.get("source", "unknown")
        preview = doc.page_content[:300].replace("\n", " ")
        print(f"{rank}. score={score:.4f}  source={Path(source).name}")
        print(f"   {preview}...")
        print()


if __name__ == "__main__":
    main()
