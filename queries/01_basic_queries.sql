-- =====================================================
-- 01. Базовые SELECT-запросы и агрегатные функции
-- Модули: SELECT, DISTINCT, ORDER BY, LIMIT, COUNT/SUM/AVG/MIN/MAX
-- =====================================================

-- Q1.1: Все склады, отсортированные по вместимости (ORDER BY)
SELECT warehouse_id, code, name, city, capacity_m3
FROM warehouses
ORDER BY capacity_m3 DESC;

-- Q1.2: Страны поставщиков без повторов (DISTINCT)
SELECT DISTINCT country
FROM suppliers
ORDER BY country;

-- Q1.3: 10 самых дорогих товаров по себестоимости (ORDER BY + LIMIT)
SELECT sku, product_name, unit_cost, sale_price
FROM products
ORDER BY unit_cost DESC
LIMIT 10;

-- Q1.4: Количество записей в ключевых справочниках (COUNT)
SELECT COUNT(*) AS total_products,
       COUNT(DISTINCT category_id) AS categories_used,
       COUNT(DISTINCT supplier_id) AS suppliers_used
FROM products;

-- Q1.5: Общее количество единиц товара на всех складах (SUM)
SELECT SUM(quantity) AS total_units_in_stock,
       COUNT(*) AS stock_rows
FROM warehouse_stock;

-- Q1.6: Средняя себестоимость, цена и наценка в тенге (AVG)
SELECT ROUND(AVG(unit_cost), 2) AS avg_unit_cost,
       ROUND(AVG(sale_price), 2) AS avg_sale_price,
       ROUND(AVG(sale_price - unit_cost), 2) AS avg_markup
FROM products;

-- Q1.7: Минимальная и максимальная сумма заказа поставщику (MIN / MAX)
SELECT MIN(total_amount) AS min_po_amount,
       MAX(total_amount) AS max_po_amount,
       MIN(order_date) AS first_order_date,
       MAX(order_date) AS last_order_date
FROM purchase_orders;

-- Q1.8: Общая стоимость товара на складах по себестоимости (SUM + JOIN)
SELECT SUM(ws.quantity * p.unit_cost) AS total_stock_value_kzt
FROM warehouse_stock ws
JOIN products p ON p.product_id = ws.product_id;
