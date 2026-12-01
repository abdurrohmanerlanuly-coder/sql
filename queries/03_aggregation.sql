-- =====================================================
-- 03. GROUP BY (6 запросов) и HAVING (6 запросов, все вместе с WHERE)
-- Разница: WHERE фильтрует СТРОКИ до группировки, HAVING - ГРУППЫ после агрегирования.
-- =====================================================

-- Q3.1: Количество и средняя себестоимость товаров по категориям (GROUP BY)
SELECT c.category_name, COUNT(*) AS products_cnt, ROUND(AVG(p.unit_cost), 2) AS avg_cost
FROM products p
JOIN categories c ON c.category_id = p.category_id
GROUP BY c.category_name
ORDER BY avg_cost DESC;

-- Q3.2: Остаток единиц и позиций по складам (GROUP BY)
SELECT w.name AS warehouse, SUM(ws.quantity) AS units, COUNT(*) AS stock_rows
FROM warehouse_stock ws
JOIN warehouses w ON w.warehouse_id = ws.warehouse_id
GROUP BY w.name
ORDER BY units DESC;

-- Q3.3: Движения по типам: количество операций и сумма единиц (GROUP BY)
SELECT movement_type, COUNT(*) AS operations, SUM(quantity) AS units
FROM stock_movements
GROUP BY movement_type
ORDER BY units DESC;

-- Q3.4: Заказы поставщикам по статусам: количество и сумма (GROUP BY)
SELECT status, COUNT(*) AS orders_cnt, SUM(total_amount) AS total_kzt
FROM purchase_orders
GROUP BY status
ORDER BY total_kzt DESC;

-- Q3.5: Сумма закупок по месяцам (GROUP BY по выражению)
SELECT SUBSTR(CAST(order_date AS VARCHAR(10)), 1, 7) AS order_month,
       COUNT(*) AS orders_cnt,
       SUM(total_amount) AS total_kzt
FROM purchase_orders
WHERE status <> 'cancelled'
GROUP BY SUBSTR(CAST(order_date AS VARCHAR(10)), 1, 7)
ORDER BY order_month;

-- Q3.6: Результаты инвентаризации по складам (GROUP BY)
SELECT w.name AS warehouse, COUNT(*) AS checks_cnt,
       SUM(CASE WHEN ic.difference <> 0 THEN 1 ELSE 0 END) AS with_discrepancy,
       SUM(ic.difference) AS net_difference_units
FROM inventory_checks ic
JOIN warehouses w ON w.warehouse_id = ic.warehouse_id
GROUP BY w.name
ORDER BY checks_cnt DESC;

-- Q3.7: HAVING - дорогие категории: средняя себестоимость активных товаров выше 100 000
SELECT category_id, COUNT(*) AS products_cnt, ROUND(AVG(unit_cost), 2) AS avg_cost
FROM products
WHERE is_active = TRUE
GROUP BY category_id
HAVING AVG(unit_cost) > 100000
ORDER BY avg_cost DESC;

-- Q3.8: HAVING - склады с остатком более 5000 единиц (WHERE отсекает пустые ячейки)
SELECT warehouse_id, SUM(quantity) AS units
FROM warehouse_stock
WHERE quantity > 0
GROUP BY warehouse_id
HAVING SUM(quantity) > 5000
ORDER BY units DESC;

-- Q3.9: HAVING - поставщики с суммой неотменённых заказов более 300 млн KZT
SELECT supplier_id, COUNT(*) AS orders_cnt, SUM(total_amount) AS total_kzt
FROM purchase_orders
WHERE status <> 'cancelled'
GROUP BY supplier_id
HAVING SUM(total_amount) > 300000000
ORDER BY total_kzt DESC;

-- Q3.10: HAVING - товары, отгруженные в сумме не менее 200 единиц
SELECT product_id, COUNT(*) AS dispatches, SUM(quantity) AS units_issued
FROM stock_movements
WHERE movement_type = 'issue'
GROUP BY product_id
HAVING SUM(quantity) >= 200
ORDER BY units_issued DESC;

-- Q3.11: HAVING - кладовщики с 20+ приёмками за период (WHERE по статусу приёмки)
SELECT received_by, COUNT(*) AS receipts_cnt
FROM goods_receipts
WHERE status IN ('completed', 'partial')
GROUP BY received_by
HAVING COUNT(*) >= 20
ORDER BY receipts_cnt DESC;

-- Q3.12: HAVING - товары, лежащие минимум на 7 складах одновременно
SELECT product_id, COUNT(DISTINCT warehouse_id) AS warehouses_cnt, SUM(quantity) AS units
FROM warehouse_stock
WHERE quantity > 0
GROUP BY product_id
HAVING COUNT(DISTINCT warehouse_id) >= 7
ORDER BY warehouses_cnt DESC, units DESC;
