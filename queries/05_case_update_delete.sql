-- =====================================================
-- 05. CASE WHEN, UPDATE, DELETE, ALTER TABLE, DROP TABLE
-- Запускать после 04. Часть операций меняет данные (это зафиксировано в README).
-- =====================================================

-- ---------- CASE (6 запросов) ----------

-- Q5.1: Статус остатка по связке склад-товар (сегментация по минимальному остатку)
SELECT CASE WHEN total_qty = 0 THEN 'OUT_OF_STOCK'
            WHEN total_qty < min_stock_level THEN 'BELOW_MIN'
            WHEN total_qty > min_stock_level * 5 THEN 'OVERSTOCK'
            ELSE 'OK' END AS level_status,
       COUNT(*) AS positions,
       SUM(stock_value) AS stock_value_kzt
FROM v_stock_by_warehouse
GROUP BY CASE WHEN total_qty = 0 THEN 'OUT_OF_STOCK'
              WHEN total_qty < min_stock_level THEN 'BELOW_MIN'
              WHEN total_qty > min_stock_level * 5 THEN 'OVERSTOCK'
              ELSE 'OK' END
ORDER BY positions DESC;

-- Q5.2: Ценовой сегмент товара и средняя наценка в процентах
SELECT CASE WHEN unit_cost >= 400000 THEN 'Premium'
            WHEN unit_cost >= 100000 THEN 'Mid'
            ELSE 'Budget' END AS price_segment,
       COUNT(*) AS products_cnt,
       ROUND(AVG((sale_price - unit_cost) * 100.0 / unit_cost), 1) AS avg_markup_pct
FROM products
GROUP BY CASE WHEN unit_cost >= 400000 THEN 'Premium'
              WHEN unit_cost >= 100000 THEN 'Mid'
              ELSE 'Budget' END
ORDER BY products_cnt DESC;

-- Q5.3: Своевременность приёмки: фактическая дата против ожидаемой
SELECT CASE WHEN gr.receipt_date <= po.expected_date THEN 'On time' ELSE 'Late' END AS delivery_status,
       COUNT(*) AS receipts_cnt
FROM goods_receipts gr
JOIN purchase_orders po ON po.po_id = gr.po_id
GROUP BY CASE WHEN gr.receipt_date <= po.expected_date THEN 'On time' ELSE 'Late' END;

-- Q5.4: Точность инвентаризации: классификация расхождения
SELECT CASE WHEN difference = 0 THEN 'Exact'
            WHEN ABS(difference) <= 3 THEN 'Minor (1-3 units)'
            ELSE 'Major (4+ units)' END AS accuracy_class,
       COUNT(*) AS checks_cnt
FROM inventory_checks
GROUP BY CASE WHEN difference = 0 THEN 'Exact'
              WHEN ABS(difference) <= 3 THEN 'Minor (1-3 units)'
              ELSE 'Major (4+ units)' END
ORDER BY checks_cnt DESC;

-- Q5.5: Тип поставщика по сроку поставки
SELECT supplier_name, country, lead_time_days,
       CASE WHEN lead_time_days <= 7 THEN 'Local / fast'
            WHEN lead_time_days <= 21 THEN 'Regional'
            ELSE 'Overseas' END AS supplier_type
FROM suppliers
ORDER BY lead_time_days;

-- Q5.6: Премия сотрудникам по числу выполненных складских операций (LEFT JOIN + CASE)
SELECT e.full_name, e.position, COUNT(sm.movement_id) AS operations,
       CASE WHEN COUNT(sm.movement_id) >= 150 THEN 'Bonus 15%'
            WHEN COUNT(sm.movement_id) >= 50 THEN 'Bonus 7%'
            ELSE 'No bonus' END AS bonus
FROM employees e
LEFT JOIN stock_movements sm ON sm.employee_id = e.employee_id
GROUP BY e.employee_id, e.full_name, e.position
ORDER BY operations DESC
LIMIT 15;

-- ---------- ALTER TABLE (4 операции) ----------

-- Q5.7: ALTER 1 - штрихкод товара
ALTER TABLE products ADD COLUMN barcode VARCHAR(20);

-- Q5.8: ALTER 2 - сайт поставщика
ALTER TABLE suppliers ADD COLUMN website VARCHAR(120);

-- Q5.9: ALTER 3 - примечание к ячейке хранения
ALTER TABLE warehouse_locations ADD COLUMN notes VARCHAR(200);

-- Q5.10: ALTER 4 - переименование столбца phone -> phone_number
ALTER TABLE employees RENAME COLUMN phone TO phone_number;

-- ---------- UPDATE (3 операции) ----------

-- Q5.11: UPDATE 1 - поднять минимальный остаток смартфонов на 20% (высокий спрос)
UPDATE products
SET min_stock_level = CAST(min_stock_level * 1.2 AS INTEGER)
WHERE category_id = 6 AND is_active = TRUE;

-- Q5.12: UPDATE 2 - пометить просроченные заказы (ожидались до 24.10.2026, но не закрыты)
UPDATE purchase_orders
SET note = 'Overdue - supplier contacted'
WHERE status IN ('sent', 'partially_received') AND expected_date < '2026-10-24';

-- Q5.13: UPDATE 3 - сгенерировать внутренний штрихкод из product_id
UPDATE products
SET barcode = '4870' || CAST(product_id + 100000 AS VARCHAR(10))
WHERE barcode IS NULL;

-- ---------- DELETE (2 операции, на тестовых записях) ----------

-- Q5.14: подготовка - тестовый поставщик и тестовый товар
INSERT INTO suppliers (supplier_name, contact_person, phone, email, country, city)
VALUES ('TEST Supplier LLP', 'Test Person', '+7 700 000 00 00', 'test@test-supplier.com', 'Kazakhstan', 'Almaty');

INSERT INTO products (sku, product_name, category_id, supplier_id, unit_cost, sale_price, min_stock_level)
VALUES ('TEST-0001', 'TEST Product', 6, (SELECT supplier_id FROM suppliers WHERE supplier_name = 'TEST Supplier LLP'), 1000, 1500, 5);

-- Q5.15: DELETE 1 - удалить тестовый товар
DELETE FROM products WHERE sku = 'TEST-0001';

-- Q5.16: DELETE 2 - удалить тестового поставщика
DELETE FROM suppliers WHERE supplier_name LIKE 'TEST%';

-- ---------- DROP TABLE ----------

-- Q5.17: резервная копия справочника товаров
CREATE TABLE products_backup AS SELECT * FROM products;

-- Q5.18: DROP - удалить резервную таблицу
DROP TABLE products_backup;
