# Project brief: Case 11 - WAREHOUSE MANAGEMENT SYSTEM (Қойма логистикасы)

**Описание кейса:** центральный склад дистрибьюторской компании.
**Обязательные таблицы:** warehouses, warehouse_locations, products, categories, suppliers, warehouse_stock, stock_movements, purchase_orders,
purchase_order_items, goods_receipts, goods_receipt_items, stock_transfers, stock_transfer_items, inventory_checks, employees (все 15 созданы).
**Бизнес-функции:** приём товара, перемещение между складами, инвентаризация, авто-контроль минимального остатка.
**Аналитика:** капитализация склада, deadstock (медленно движущиеся), рейтинг поставщиков.

## Требования преподавателя и где они выполнены
| Требование | Минимум | Выполнено | Где |
|---|---|---|---|
| Фильтрация (≥2 многоусловных) | 8 | 10 | queries/02 |
| Агрегаты COUNT/SUM/AVG/MIN/MAX | 5 | 8+ | queries/01 |
| GROUP BY / HAVING (WHERE+HAVING) | 5 / 5 | 6 / 6 | queries/03 |
| JOIN (≥2 из 3+ таблиц; INNER/LEFT/RIGHT/FULL via UNION) | 8 | 11 | queries/04 |
| CASE | 4 | 6 | queries/05 |
| UPDATE / DELETE / ALTER / DROP | 2 / 1 / 2 / 1 | 3 / 2 / 4 / 1 | queries/05 |
| Таблицы, 5-15 столбцов, PK/FK, 1:M и M:M | 10-15 | 15 | database/01 |
| Constraints NOT NULL/UNIQUE/DEFAULT/CHECK | - | во всех таблицах | database/01 |
| Тестовые данные | доп. 30-200, операции 300-1000, детали 500-2000 | см. README | database/02 |
| 10 бизнес-выводов | 10 | 10 | results/analysis_summary.md, docs/final_report.pdf |

## Сдаваемые материалы (по заданию)
Technical Documentation (docs/database_documentation.md), ERD (docs/erd.png), DDL (database/01), INSERT (database/02), Queries (queries/*.sql),
Execution results (results/query_results/*.md - **скриншоты из pgAdmin сделать самостоятельно**), Final Business Report (docs/final_report.pdf),
Presentation (presentation/final_presentation.pdf, 11 страниц вместе с титулом).

## Защита
ERD и PK/FK; 3 сложных JOIN (Q4.2, Q4.9, Q6.6); WHERE vs HAVING (Q3.8/Q3.9); онлайн-правка SQL (пороги deadstock/избытка/веса рейтинга).
