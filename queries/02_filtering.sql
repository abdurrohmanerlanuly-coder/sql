-- =====================================================
-- 02. Фильтрация: WHERE, AND, OR, NOT, BETWEEN, IN, LIKE, ORDER BY, LIMIT
-- (10 запросов; Q2.2, Q2.3, Q2.8, Q2.9 - с несколькими условиями)
-- =====================================================

-- Q2.1: Дорогие товары (себестоимость выше 300 000 KZT)
SELECT sku, product_name, unit_cost
FROM products
WHERE unit_cost > 300000
ORDER BY unit_cost DESC;

-- Q2.2: Активные товары среднего ценового сегмента с высоким минимальным остатком (AND + BETWEEN)
SELECT sku, product_name, sale_price, min_stock_level
FROM products
WHERE sale_price BETWEEN 100000 AND 300000
  AND is_active = TRUE
  AND min_stock_level >= 20
ORDER BY sale_price;

-- Q2.3: Поставщики из Китая или Турции, кроме тех, у кого отсрочка меньше 30 дней (OR + NOT)
SELECT supplier_name, country, lead_time_days, payment_terms_days
FROM suppliers
WHERE (country = 'China' OR country = 'Turkey')
  AND NOT payment_terms_days < 30
ORDER BY supplier_name;

-- Q2.4: Заказы поставщикам за сентябрь 2026 (BETWEEN по датам)
SELECT po_number, supplier_id, order_date, expected_date, status, total_amount
FROM purchase_orders
WHERE order_date BETWEEN '2026-09-01' AND '2026-09-30'
ORDER BY order_date;

-- Q2.5: Заказы, которые ещё не дошли до склада (IN)
SELECT po_number, order_date, expected_date, status
FROM purchase_orders
WHERE status IN ('draft', 'sent')
ORDER BY expected_date;

-- Q2.6: Товары бренда Samsung (LIKE 'prefix%')
SELECT sku, product_name, unit_cost
FROM products
WHERE product_name LIKE 'Samsung%'
ORDER BY product_name;

-- Q2.7: Товары, в названии которых есть Pro или Air (LIKE '%...%' + OR)
SELECT sku, product_name
FROM products
WHERE product_name LIKE '%Pro%' OR product_name LIKE '%Air%'
ORDER BY product_name;

-- Q2.8: Крупные перемещения между складами в октябре 2026 (IN + BETWEEN + AND + LIMIT)
SELECT movement_id, product_id, warehouse_id, movement_type, quantity, movement_date
FROM stock_movements
WHERE movement_type IN ('transfer_in', 'transfer_out')
  AND movement_date BETWEEN '2026-10-01 00:00:00' AND '2026-10-31 23:59:59'
  AND quantity >= 30
ORDER BY quantity DESC
LIMIT 20;

-- Q2.9: Сотрудники, которые не работают сейчас ИЛИ приняты на работу в 2024+ (OR + NOT + >=)
SELECT full_name, position, status, hire_date
FROM employees
WHERE status <> 'active' OR hire_date >= '2024-01-01'
ORDER BY hire_date DESC;

-- Q2.10: Существенные расхождения при инвентаризации (не менее 5 шт.)
SELECT check_id, warehouse_id, product_id, check_date, system_qty, counted_qty, difference
FROM inventory_checks
WHERE difference <> 0 AND ABS(difference) >= 5
ORDER BY ABS(difference) DESC;
