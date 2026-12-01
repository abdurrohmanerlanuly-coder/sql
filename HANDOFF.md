# HANDOFF: контекст для переноса проекта в другой ИИ

## Задача
Студент сдаёт итоговый проект «SQL и управление БД», **Case 11 - Warehouse Management System** (PDF с 25 кейсами: sql_project_assignment). Структура репозитория задана
(techmarket-ecommerce-analytics/: README, docs/, database/, queries/, results/, presentation/) - сохранена, корень назван иначе под кейс 11.
Язык документов: русский (преподаватель, возможно, ждёт казахский - тексты в docs/ и tools/build_docs.py легко перевести). `avtosalon-site.zip` - прошлый проект студента, использован только как образец стиля SQL (PostgreSQL, именованные constraints, ON UPDATE CASCADE / ON DELETE RESTRICT).

## Состояние: ВСЁ СДЕЛАНО, остаётся проверка на PostgreSQL
- 15 таблиц, 3NF, составные FK (location_id, warehouse_id); данные детерминированно генерируются `tools/generate_data.py` (seed 2611)
- Запросы 01-06 проходят на SQLite (диалектная трансляция в `tools/run_tests.py`), результаты в `results/query_results/`
- `tools/build_docs.py` пересобирает ERD, документацию, PDF-отчёт, презентацию и analysis_summary из БД `/tmp/wms_test.db` (после run_tests)

## Ключевые решения
- Опорная дата анализа 2026-11-24; deadstock = нет движения > 90 дней (last_movement_date < '2026-08-26'); избыток = остаток > 5 x min_stock_level
- min_stock_level - порог на КАЖДОМ складе; знак движения определяется movement_type (receipt/transfer_in/adjustment_in = +)
- Рейтинг поставщиков: 0.7 x доля в срок + 0.3 x (100 - 20 x % брака); даты сравниваются без арифметики для переносимости SQL
- В данные намеренно заложены: 22 «мёртвых» SKU, поставщики с разной долей опозданий, расхождения инвентаризации, перемещения in_transit

## Что осталось
1. Прогнать SQL в реальном pgAdmin/psql; исправить блок `-- [PG-ONLY]` в 03 и `setval` в конце 02, если будут ошибки
2. Сделать скриншоты выполнения запросов (PDF) - по заданию, мы дали только md с результатами
3. По желанию перевести тексты на казахский; проверить, что преподавателю подходит `phone` -> `phone_number` rename (Q5.10)
4. Запросы 05 меняют данные (UPDATE/ALTER/DROP): для чистого прогона пересоздавать БД скриптами 01-03

## Команды
`python3 tools/generate_data.py && python3 tools/run_tests.py && python3 tools/build_docs.py`
