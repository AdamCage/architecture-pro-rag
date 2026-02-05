# RAG-бот для QuantumForge Software

Проектная работа: RAG-бот с исследованием моделей, эмбеддингов и векторных баз.

## Требования

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) — менеджер пакетов
- [Ollama](https://ollama.com/) — локальный запуск моделей

### Модели Ollama

```bash
ollama pull gemma3:1b          # LLM (815 MB)
ollama pull embeddinggemma     # Embeddings (621 MB)
```

## Быстрый старт

```bash
# 1. Клонировать и перейти в директорию
git clone <url> && cd architecture-pro-rag
git checkout rag

# 2. Установить зависимости
uv sync

# 3. Убедиться что Ollama запущен
ollama serve   # в отдельном терминале
```

## Пошаговое воспроизведение

### Задание 2 — Генерация базы знаний (33 документа)

```bash
uv run scripts/generate_kb.py
```

Результат: папка `knowledge_base/` с 33 .md файлами.

### Задание 3 — Создание FAISS-индекса

```bash
uv run scripts/build_index.py
```

Результат: папка `faiss_index/` с векторным индексом.

Тестовый поиск:
```bash
uv run scripts/search_index.py "Who is Kael Vorthan?" 3
```

### Задание 4 — RAG-бот (интерактивный)

```bash
uv run scripts/rag_bot.py                          # REPL-режим
uv run scripts/rag_bot.py --once "Who is Kael Vorthan?"  # одиночный вопрос
```

### Задания 4–5 — Полная демонстрация (10 запросов)

```bash
uv run scripts/run_demo.py
```

Результат:
- `logs/demo_results.md` — отчёт с ответами (5 успешных + 5 отказов)
- `logs/queries.jsonl` — машинный лог всех запросов

### Задание 5 — Тестирование безопасности (ON/OFF)

```bash
uv run scripts/run_security_test.py
```

Результат:
- `logs/security_test_results.md` — сравнение поведения с защитой и без

### Задание 6 — Обновление индекса

```bash
uv run scripts/update_index.py
```

Результат: обновление `faiss_index/`, лог в `logs/update.log`

### Задание 7 — Аналитика покрытия

```bash
uv run scripts/evaluate.py
```

Результат:
- `logs/evaluation_results.md` — подробный отчёт с анализом пробелов
- `logs/evaluation.jsonl` — машинный лог тестирования

## Структура проекта

```
├── scripts/
│   ├── generate_kb.py      # Задание 2: генерация базы знаний
│   ├── build_index.py      # Задание 3: создание FAISS-индекса
│   ├── search_index.py     # Задание 3: тестовый поиск
│   ├── rag_bot.py          # Задание 4: RAG-бот (REPL + --once)
│   ├── run_demo.py         # Задание 4-5: демонстрация (10 запросов)
│   ├── run_security_test.py # Задание 5: тест безопасности (ON/OFF)
│   ├── update_index.py     # Задание 6: обновление индекса
│   └── evaluate.py         # Задание 7: автотестирование качества
├── golden_questions.txt    # Задание 7: золотой набор вопросов
├── rag_sequence.puml       # Задание 7: sequence diagram
├── knowledge_base/         # 30 документов (.md) + removed/
├── faiss_index/            # FAISS-индекс (генерируется)
├── logs/                   # Логи запросов и демо-отчёт
├── terms_map.json          # Словарь замен (Star Wars → вымышленные)
├── Project_template.md     # Ответы на задания
├── pyproject.toml          # Зависимости (uv)
└── objective.md            # Условия задания
```

## Стек технологий

| Компонент | Технология |
|---|---|
| LLM | Ollama gemma3:1b |
| Embeddings | Ollama embeddinggemma |
| Векторная БД | FAISS (faiss-cpu) |
| Фреймворк | LangChain |
| Пакетный менеджер | uv |
| Язык | Python 3.11 |
