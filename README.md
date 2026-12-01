# TechMarket Warehouse Management System (Case 11)

Итоговый проект по дисциплине «SQL и управление базами данных». Кейс 11: **WAREHOUSE MANAGEMENT SYSTEM** (центральный склад дистрибьютора).
СУБД: **PostgreSQL 13+**. Структура папок - как в задании; добавлены только `tools/` и `HANDOFF.md`.

## Как запустить (pgAdmin -> Query Tool, пустая БД)
1. `database/01_create_tables.sql` - 15 таблиц (можно запускать повторно, сначала делает DROP)
2. `database/02_insert_data.sql` - ~5 000 строк тестовых данных
3. `database/03_constraints.sql` - индексы, представления, таблица `stock_alerts`, триггер автоконтроля минимума
4. `queries/01_...` -> `06_...` строго по порядку (05 меняет данные: ALTER/UPDATE/DELETE/DROP)

## Что внутри
| Папка | Содержимое |
|---|---|
| `docs/` | `project_brief.md` (ТЗ и чек-лист), `database_documentation.md` (сценарий, 3NF, связи, словарь), `erd.png`, `final_report.pdf` |
| `database/` | DDL, INSERT, индексы/views/триггер |
| `queries/` | 01 базовые + агрегаты, 02 фильтрация (10), 03 GROUP BY/HAVING (12), 04 JOIN (11), 05 CASE/UPDATE/DELETE/ALTER/DROP, 06 бизнес-аналитика (16) |
| `results/` | `query_results/*.md` - код и результаты каждого запроса; `analysis_summary.md` - 10 выводов |
| `presentation/` | `final_presentation.pdf` (10 слайдов + титул) |
| `tools/` | `generate_data.py`, `run_tests.py`, `build_docs.py` (воспроизведение всего проекта) |

## Объём данных
warehouses 10 | warehouse_locations 120 | categories 20 | suppliers 20 | products 150 | employees 60 | purchase_orders 400 | purchase_order_items 977 |
goods_receipts 348 | goods_receipt_items 817 | stock_transfers 100 | stock_transfer_items 246 | warehouse_stock ~970 | stock_movements ~2 280 | inventory_checks ~220

## Бизнес-функции и отчёты кейса
- Приёмка: `purchase_orders` -> `goods_receipts` -> `goods_receipt_items` (+ журнал `stock_movements`)
- Перемещения между складами: `stock_transfers`/`stock_transfer_items` (статусы in_transit / completed / cancelled)
- Инвентаризация: `inventory_checks` (система vs факт, автокорректировка)
- Авто-контроль минимального остатка: `products.min_stock_level` + view `v_low_stock` + триггер `trg_min_stock_alert`
- Отчёты: капитализация (Q6.1-Q6.3), deadstock (Q6.4-Q6.5), рейтинг поставщиков (Q6.6)



"# sql" 
