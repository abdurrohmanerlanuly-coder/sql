-- =====================================================
-- 04. JOIN: INNER, LEFT, RIGHT, FULL OUTER (через UNION), SELF
-- 11 запросов; Q4.1, Q4.2, Q4.3, Q4.8, Q4.9, Q4.10 объединяют 3+ таблиц
-- =====================================================

-- Q4.1: INNER JOIN (3 таблицы): товар - категория - поставщик
SELECT p.sku, p.product_name, c.category_name, s.supplier_name, s.country
FROM products p
INNER JOIN categories c ON c.category_id = p.category_id
INNER JOIN suppliers s ON s.supplier_id = p.supplier_id
ORDER BY c.category_name, p.product_name
LIMIT 20;

-- Q4.2: INNER JOIN (4 таблицы): где именно лежит товар (склад, ячейка, количество)
SELECT w.code AS warehouse, wl.location_code, p.sku, p.product_name, ws.quantity
FROM warehouse_stock ws
INNER JOIN warehouses w ON w.warehouse_id = ws.warehouse_id
INNER JOIN warehouse_locations wl ON wl.location_id = ws.location_id
INNER JOIN products p ON p.product_id = ws.product_id
ORDER BY ws.quantity DESC
LIMIT 20;

-- Q4.3: INNER JOIN (4 таблицы): заказы поставщикам со складом назначения и автором заказа
SELECT po.po_number, s.supplier_name, w.name AS destination, e.full_name AS created_by, po.status, po.total_amount
FROM purchase_orders po
INNER JOIN suppliers s ON s.supplier_id = po.supplier_id
INNER JOIN warehouses w ON w.warehouse_id = po.warehouse_id
INNER JOIN employees e ON e.employee_id = po.created_by
ORDER BY po.total_amount DESC
LIMIT 15;

-- Q4.4: LEFT JOIN: товары, которых нет ни на одном складе (IS NULL справа)
SELECT p.product_id, p.sku, p.product_name
FROM products p
LEFT JOIN warehouse_stock ws ON ws.product_id = p.product_id
WHERE ws.stock_id IS NULL;

-- Q4.5: LEFT JOIN + GROUP BY: все поставщики и число их неотменённых заказов
SELECT s.supplier_name, COUNT(po.po_id) AS orders_cnt, COALESCE(SUM(po.total_amount), 0) AS total_kzt
FROM suppliers s
LEFT JOIN purchase_orders po ON po.supplier_id = s.supplier_id AND po.status <> 'cancelled'
GROUP BY s.supplier_name
ORDER BY total_kzt DESC;

-- Q4.6: RIGHT JOIN: все заказы и их приёмки (заказы без приёмки видны как NULL слева)
SELECT po.po_number, po.status, gr.receipt_number, gr.receipt_date
FROM goods_receipts gr
RIGHT JOIN purchase_orders po ON po.po_id = gr.po_id
WHERE gr.receipt_id IS NULL
ORDER BY po.order_date;

-- Q4.7: FULL OUTER JOIN через UNION (LEFT + RIGHT): товары и число их перемещений
SELECT p.sku, t.transfers_cnt
FROM products p
LEFT JOIN (SELECT product_id, COUNT(*) AS transfers_cnt FROM stock_transfer_items GROUP BY product_id) t
       ON t.product_id = p.product_id
UNION
SELECT p.sku, t.transfers_cnt
FROM products p
RIGHT JOIN (SELECT product_id, COUNT(*) AS transfers_cnt FROM stock_transfer_items GROUP BY product_id) t
       ON t.product_id = p.product_id
ORDER BY transfers_cnt
LIMIT 15;

-- Q4.8: INNER JOIN (4 таблицы, склад подключён дважды): маршрут перемещения
SELECT st.transfer_number, wf.code AS from_wh, wt.code AS to_wh, e.full_name AS requested_by, st.transfer_date, st.status
FROM stock_transfers st
INNER JOIN warehouses wf ON wf.warehouse_id = st.from_warehouse_id
INNER JOIN warehouses wt ON wt.warehouse_id = st.to_warehouse_id
INNER JOIN employees e ON e.employee_id = st.requested_by
ORDER BY st.transfer_date DESC
LIMIT 15;

-- Q4.9: INNER JOIN (5 таблиц): детали приёмки - накладная, товар, поставщик, ячейка
SELECT gr.receipt_number, gr.receipt_date, p.product_name, s.supplier_name, wl.location_code,
       gri.quantity_received, gri.quantity_damaged
FROM goods_receipt_items gri
INNER JOIN goods_receipts gr ON gr.receipt_id = gri.receipt_id
INNER JOIN products p ON p.product_id = gri.product_id
INNER JOIN suppliers s ON s.supplier_id = p.supplier_id
INNER JOIN warehouse_locations wl ON wl.location_id = gri.location_id
WHERE gri.quantity_damaged > 0
ORDER BY gri.quantity_damaged DESC
LIMIT 15;

-- Q4.10: INNER JOIN (4 таблицы): инвентаризации с расхождениями - склад, товар, проверяющий
SELECT ic.check_date, w.name AS warehouse, p.product_name, e.full_name AS checked_by,
       ic.system_qty, ic.counted_qty, ic.difference
FROM inventory_checks ic
INNER JOIN warehouses w ON w.warehouse_id = ic.warehouse_id
INNER JOIN products p ON p.product_id = ic.product_id
INNER JOIN employees e ON e.employee_id = ic.checked_by
WHERE ic.difference <> 0
ORDER BY ic.check_date DESC
LIMIT 15;

-- Q4.11: SELF JOIN: категория и её родительская группа
SELECT c.category_name AS category, p.category_name AS parent_group
FROM categories c
LEFT JOIN categories p ON p.category_id = c.parent_category_id
ORDER BY parent_group, category;
