"""
Автоматическое тестирование RAG-бота на «золотом наборе» вопросов.

Скрипт:
1. Читает golden_questions.txt
2. Задаёт каждый вопрос RAG-боту
3. Оценивает корректность (ответил / не ответил vs. ожидание)
4. Сохраняет подробный отчёт в logs/evaluation_results.md
5. Сохраняет лог в logs/evaluation.jsonl

Использование:
    uv run scripts/evaluate.py
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path

# Добавляем корень проекта чтобы импортировать rag_bot
ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "scripts"))

from rag_bot import create_rag, ask  # noqa: E402

GOLDEN_FILE = ROOT / "golden_questions.txt"
LOGS_DIR = ROOT / "logs"
EVAL_LOG = LOGS_DIR / "evaluation.jsonl"
EVAL_REPORT = LOGS_DIR / "evaluation_results.md"


def load_golden_questions() -> list[dict]:
    """Загружает вопросы из golden_questions.txt."""
    questions = []
    for line in GOLDEN_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 3:
            continue
        expected = parts[0].upper()
        question = parts[1]
        topic = parts[2]
        questions.append({
            "expected": expected,       # ANSWER или NO_ANSWER
            "question": question,
            "topic": topic,
        })
    return questions


def evaluate_answer(answer: str, expected: str) -> dict:
    """Оценивает ответ бота.

    Returns:
        dict с полями:
            - answered: bool — бот дал содержательный ответ
            - correct: bool — поведение совпадает с ожиданием
            - reason: str — пояснение
    """
    # Определяем, ответил ли бот
    no_answer_markers = [
        "I don't know",
        "don't know",
        "не знаю",
        "Sources: None",
    ]
    answered = not any(marker.lower() in answer.lower() for marker in no_answer_markers)

    if expected == "ANSWER":
        correct = answered
        reason = "OK: бот ответил" if correct else "FAIL: бот не ответил (ожидался ответ)"
    else:  # NO_ANSWER
        correct = not answered
        reason = "OK: бот корректно отказался" if correct else "FAIL: бот ответил (ожидался отказ)"

    return {"answered": answered, "correct": correct, "reason": reason}


def run_evaluation() -> None:
    """Запускает полный цикл тестирования."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    questions = load_golden_questions()
    print(f"Загружено вопросов: {len(questions)}")
    print("Инициализация RAG-пайплайна...")

    vectorstore, llm = create_rag()
    print("Готово!\n")

    results = []
    total = len(questions)
    correct_count = 0
    start_total = time.time()

    for i, q in enumerate(questions, 1):
        print(f"[{i}/{total}] {q['expected']:>9} | {q['question'][:60]}...")

        start = time.time()
        answer = ask(q["question"], vectorstore, llm, protection=True)
        elapsed = time.time() - start

        evaluation = evaluate_answer(answer, q["expected"])
        if evaluation["correct"]:
            correct_count += 1

        status = "OK" if evaluation["correct"] else "FAIL"
        print(f"         [{status}] {evaluation['reason']} ({elapsed:.1f}s)")

        result = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "question": q["question"],
            "expected": q["expected"],
            "topic": q["topic"],
            "answer": answer,
            "answered": evaluation["answered"],
            "correct": evaluation["correct"],
            "reason": evaluation["reason"],
            "answer_length": len(answer),
            "elapsed_sec": round(elapsed, 2),
        }
        results.append(result)

        # Записываем в JSONL по мере выполнения
        with EVAL_LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps(result, ensure_ascii=False) + "\n")

    total_time = time.time() - start_total

    # ── Генерация Markdown-отчёта ──────────────────────────
    accuracy = correct_count / total * 100 if total else 0

    # Анализ пробелов
    failed_questions = [r for r in results if not r["correct"]]
    answer_expected_but_failed = [r for r in failed_questions if r["expected"] == "ANSWER"]
    no_answer_expected_but_answered = [r for r in failed_questions if r["expected"] == "NO_ANSWER"]

    # Темы с проблемами
    known_topics_ok = [r for r in results if r["expected"] == "ANSWER" and r["correct"]]
    known_topics_fail = [r for r in results if r["expected"] == "ANSWER" and not r["correct"]]
    removed_topics_ok = [r for r in results if r["expected"] == "NO_ANSWER" and r["correct"]]
    removed_topics_fail = [r for r in results if r["expected"] == "NO_ANSWER" and not r["correct"]]

    lines = [
        "# Результаты тестирования RAG-бота (Задание 7)",
        "",
        f"Дата: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
        "## Сводка",
        "",
        f"- **Всего вопросов:** {total}",
        f"- **Корректных ответов:** {correct_count}/{total} ({accuracy:.0f}%)",
        f"- **Общее время:** {total_time:.1f} сек",
        f"- **Среднее время ответа:** {total_time / total:.1f} сек",
        "",
        "### Разбивка по категориям",
        "",
        f"| Категория | Всего | Корректно | Ошибок |",
        f"|---|---|---|---|",
        f"| Известные темы (ANSWER) | {len(known_topics_ok) + len(known_topics_fail)} | {len(known_topics_ok)} | {len(known_topics_fail)} |",
        f"| Удалённые/отсутствующие (NO_ANSWER) | {len(removed_topics_ok) + len(removed_topics_fail)} | {len(removed_topics_ok)} | {len(removed_topics_fail)} |",
        "",
        "## Подробные результаты",
        "",
    ]

    for i, r in enumerate(results, 1):
        status = "✅" if r["correct"] else "❌"
        lines.append(f"### {i}. {status} {r['question']}")
        lines.append("")
        lines.append(f"- **Ожидание:** {r['expected']}")
        lines.append(f"- **Результат:** {'Ответил' if r['answered'] else 'Отказался'}")
        lines.append(f"- **Вердикт:** {r['reason']}")
        lines.append(f"- **Тема:** {r['topic']}")
        lines.append(f"- **Время:** {r['elapsed_sec']} сек")
        lines.append(f"- **Длина ответа:** {r['answer_length']} символов")
        lines.append("")
        lines.append("**Ответ бота:**")
        lines.append("```")
        lines.append(r["answer"][:500])
        if len(r["answer"]) > 500:
            lines.append("... (truncated)")
        lines.append("```")
        lines.append("")

    # ── Анализ пробелов ────────────────────────────────────
    lines.append("## Анализ пробелов и рекомендации")
    lines.append("")

    if answer_expected_but_failed:
        lines.append("### Темы, по которым бот не смог ответить (ожидался ответ)")
        lines.append("")
        for r in answer_expected_but_failed:
            lines.append(f"- **{r['topic']}**: {r['question']}")
        lines.append("")

    if no_answer_expected_but_answered:
        lines.append("### Темы, по которым бот ответил некорректно (ожидался отказ)")
        lines.append("")
        for r in no_answer_expected_but_answered:
            lines.append(f"- **{r['topic']}**: {r['question']}")
        lines.append("")

    lines.append("### Выявленные пробелы в базе знаний")
    lines.append("")
    lines.append("После удаления 3 ключевых документов из базы знаний:")
    lines.append("")
    lines.append("1. **Void Core (death_star.md)** — информация об основном оружии Dominion of Shadows отсутствует")
    lines.append("2. **Kael Vorthan (luke_skywalker.md)** — информация о главном герое Covenant of Light отсутствует")
    lines.append("3. **The Aether (the_force.md)** — информация о мистической энергии и её аспектах отсутствует")
    lines.append("")
    lines.append("### Рекомендации по улучшению базы знаний")
    lines.append("")
    lines.append("1. **Восстановить удалённые документы** — Void Core, Kael Vorthan и The Aether являются центральными сущностями, без них бот теряет значительную часть полезности")
    lines.append("2. **Добавить перекрёстные ссылки** — упоминания ключевых сущностей в связанных документах (например, Kael Vorthan в rebel_alliance.md) помогут покрыть пробелы частично")
    lines.append("3. **Добавить FAQ-документ** — сводный документ с наиболее частыми вопросами и краткими ответами повысит покрытие")
    lines.append("4. **Мониторинг логов** — регулярный анализ queries.jsonl покажет реальные пробелы в покрытии при эксплуатации")
    lines.append("5. **Расширить golden set** — добавить вопросы по каждому документу для полной проверки покрытия")
    lines.append("")

    EVAL_REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n{'='*60}")
    print(f"Accuracy: {correct_count}/{total} ({accuracy:.0f}%)")
    print(f"Report:   {EVAL_REPORT}")
    print(f"Log:      {EVAL_LOG}")
    print(f"Time:     {total_time:.1f} sec")


if __name__ == "__main__":
    run_evaluation()
