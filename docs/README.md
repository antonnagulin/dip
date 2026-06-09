# Документы по модулям ДЭ (ВелоМаркет)

## Модуль 1

- SQL-скрипт: `docs/sql/init_schema_and_seed.sql`
- Импорт из CSV: `app/resources/import/`
- ER-диаграмма: `docs/diagrams/er_mermaid.md`, `docs/pdf/er_diagram.pdf`

## Модуль 2

- Блок-схема: `docs/diagrams/algorithm_flowchart_gost.md`, `docs/pdf/algorithm_flowchart.pdf`
- Отчёт со скриншотами: `docs/module2_testing_report.docx`

## Команды

```bash
poetry install
poetry run python scripts/generate_assets.py
make pdfs
poetry run python scripts/generate_docx.py
make up
```

## Учётные записи

| Логин | Пароль | Роль |
|-------|--------|------|
| client | client123 | Клиент |
| manager | manager123 | Менеджер |
| admin | admin123 | Администратор |
