# Документы по модулям

## Что подготовлено

- SQL-скрипт структуры и начальных данных: `docs/sql/init_schema_and_seed.sql`
- ER-диаграмма Mermaid: `docs/diagrams/er_mermaid.md`
- ER-диаграмма PlantUML: `docs/diagrams/er_plantuml.puml`
- Блок-схема алгоритма (Mermaid, ГОСТ-совместимая структура): `docs/diagrams/algorithm_flowchart_gost.md`

## Готовые PDF

- `docs/pdf/er_diagram.pdf`
- `docs/pdf/er_plantuml.pdf`
- `docs/pdf/algorithm_flowchart.pdf`

Пересобрать PDF:

```bash
make pdfs
```

## Как загрузить SQL в PostgreSQL (через docker compose)

1. Поднять сервисы:
   - `make up`
2. Выполнить скрипт в контейнере БД:
   - `docker exec -i sport_store_db psql -U postgres -d sport_store < docs/sql/init_schema_and_seed.sql`

## Экспорт в PDF

- Mermaid: открыть `.md` в редакторе с поддержкой Mermaid и экспортировать в PDF.
- PlantUML: сгенерировать диаграмму из `er_plantuml.puml`, затем сохранить как PDF.
