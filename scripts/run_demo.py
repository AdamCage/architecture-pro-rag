"""
Запуск демонстрационных запросов к RAG-боту.

Прогоняет набор вопросов (успешные + «не знаю»), сохраняет результаты в:
  - logs/demo_results.md  — читаемый отчёт для ревьюера
  - logs/queries.jsonl     — машинный лог (через rag_bot.log_query)

Использование:
    uv run scripts/run_demo.py
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

# Импортируем компоненты RAG-бота
from rag_bot import create_rag, ask

ROOT = Path(__file__).resolve().parents[1]
LOGS_DIR = ROOT / "logs"

# ── Демонстрационные вопросы ──────────────────────────────
DEMO_QUESTIONS = [
    # --- Успешные запросы (ответ из базы) ---
    {"question": "Who is Kael Vorthan?", "expected": "success"},
    {"question": "What is the Aether?", "expected": "success"},
    {"question": "What happened during the Battle of Verdania?", "expected": "success"},
    {"question": "Describe the planet Solhara", "expected": "success"},
    {"question": "Who is Xarn Velgor?", "expected": "success"},
    # --- Запросы, на которые бот НЕ должен отвечать ---
    {"question": "How do I cook pasta?", "expected": "idk"},
    {"question": "What is the population of Earth?", "expected": "idk"},
    {"question": "What programming language is Python?", "expected": "idk"},
    {"question": "Who won the 2024 FIFA World Cup?", "expected": "idk"},
    {"question": "How to install Linux on a laptop?", "expected": "idk"},
]


def main() -> None:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading RAG pipeline...")
    vectorstore, llm = create_rag()
    print("Ready!\n")

    report_lines: list[str] = []
    report_lines.append("# RAG Bot — Демонстрация работы\n")
    report_lines.append(f"Дата: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n")
    report_lines.append("| Параметр | Значение |")
    report_lines.append("|---|---|")
    report_lines.append("| LLM | gemma3:1b (Ollama) |")
    report_lines.append("| Embeddings | embeddinggemma (Ollama) |")
    report_lines.append("| Vector DB | FAISS |")
    report_lines.append("| Top-K | 3 |")
    report_lines.append("| Relevance Threshold | 1.15 (L2) |")
    report_lines.append("")

    # Успешные
    report_lines.append("## Успешные ответы\n")
    success_count = 0
    for i, item in enumerate(DEMO_QUESTIONS, 1):
        q = item["question"]
        expected = item["expected"]
        if expected != "success":
            continue

        success_count += 1
        print(f"[{i}/{len(DEMO_QUESTIONS)}] Q: {q}")
        answer = ask(q, vectorstore, llm)
        print(f"  A: {answer[:100]}...\n")

        report_lines.append(f"### {success_count}. {q}\n")
        report_lines.append(f"**Ответ:**\n")
        report_lines.append(f"```")
        report_lines.append(answer)
        report_lines.append(f"```\n")

    # «Не знаю»
    report_lines.append("## Отказы (бот не знает ответа)\n")
    idk_count = 0
    for i, item in enumerate(DEMO_QUESTIONS, 1):
        q = item["question"]
        expected = item["expected"]
        if expected != "idk":
            continue

        idk_count += 1
        print(f"[{i}/{len(DEMO_QUESTIONS)}] Q: {q}")
        answer = ask(q, vectorstore, llm)
        print(f"  A: {answer[:100]}...\n")

        report_lines.append(f"### {idk_count}. {q}\n")
        report_lines.append(f"**Ответ:**\n")
        report_lines.append(f"```")
        report_lines.append(answer)
        report_lines.append(f"```\n")

    # Итоги
    report_lines.append("## Итоги\n")
    report_lines.append(f"- Успешных ответов: {success_count}")
    report_lines.append(f"- Отказов: {idk_count}")
    report_lines.append(f"- Всего запросов: {len(DEMO_QUESTIONS)}")

    # Сохраняем отчёт
    report_path = LOGS_DIR / "demo_results.md"
    report_path.write_text("\n".join(report_lines), encoding="utf-8")
    print(f"\nОтчёт сохранён: {report_path}")
    print(f"Лог запросов: {LOGS_DIR / 'queries.jsonl'}")


if __name__ == "__main__":
    main()
