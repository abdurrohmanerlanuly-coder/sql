-- =====================================================
-- 06. Бизнес-аналитика для руководства (Case 11)
-- Обязательные отчёты кейса: капитализация, deadstock, рейтинг поставщиков.
-- Опорная дата анализа: 2026-11-24 (deadstock = нет движения более 90 дней, т.е. до 2026-08-26).
-- =====================================================

-- Q6.1: Капитализация склада по себестоимости - по складам
SELECT w.name AS warehouse, SUM(v.total_qty) AS units, SUM(v.stock_value) AS capital_kzt,
       ROUND(100.0 * SUM(v.stock_value) / (SELECT SUM(stock_value) FROM v_stock_by_warehouse), 1) AS share_pct
FROM v_stock_by_warehouse v
JOIN warehouses w ON w.warehouse_id = v.warehouse_id
GROUP BY w.name
ORDER BY capital_kzt DESC;

-- Q6.2: Капитализация по категориям товаров
SELECT c.category_name, SUM(v.total_qty) AS units, SUM(v.stock_value) AS capital_kzt
FROM v_stock_by_warehouse v
JOIN products p ON p.product_id = v.product_id
JOIN categories c ON c.category_id = p.category_id
GROUP BY c.category_name
ORDER BY capital_kzt DESC;

-- Q6.3: Топ-10 товаров по доле в капитализации (Парето / ABC)
SELECT p.sku, p.product_name, SUM(v.stock_value) AS capital_kzt,
       ROUND(100.0 * SUM(v.stock_value) / (SELECT SUM(stock_value) FROM v_stock_by_warehouse), 2) AS share_pct
FROM v_stock_by_warehouse v
JOIN products p ON p.product_id = v.product_id
GROUP BY p.sku, p.product_name
ORDER BY capital_kzt DESC
LIMIT 10;

-- Q6.4: Deadstock - товары с остатком, по которым не было движения более 90 дней
SELECT p.sku, p.product_name, c.category_name, SUM(ws.quantity) AS units,
       MAX(ws.last_movement_date) AS last_movement, SUM(ws.quantity * p.unit_cost) AS frozen_capital_kzt
FROM warehouse_stock ws
JOIN products p ON p.product_id = ws.product_id
JOIN categories c ON c.category_id = p.category_id
GROUP BY p.sku, p.product_name, c.category_name
HAVING MAX(ws.last_movement_date) < '2026-08-26' AND SUM(ws.quantity) > 0
ORDER BY frozen_capital_kzt DESC;

-- Q6.5: Deadstock - итог: сколько товаров и какая доля капитала заморожена
SELECT COUNT(*) AS deadstock_products,
       SUM(d.capital) AS frozen_capital_kzt,
       ROUND(100.0 * SUM(d.capital) / (SELECT SUM(stock_value) FROM v_stock_by_warehouse), 1) AS pct_of_total_capital
FROM (SELECT ws.product_id, SUM(ws.quantity * p.unit_cost) AS capital
      FROM warehouse_stock ws
      JOIN products p ON p.product_id = ws.product_id
      GROUP BY ws.product_id
      HAVING MAX(ws.last_movement_date) < '2026-08-26' AND SUM(ws.quantity) > 0) d;

-- Q6.6: Рейтинг поставщиков: своевременность (70%) и доля брака (30%) -> итоговый балл и место
WITH delivery AS (
    SELECT po.supplier_id,
           COUNT(*) AS receipts_cnt,
           SUM(CASE WHEN gr.receipt_date <= po.expected_date THEN 1 ELSE 0 END) AS on_time_cnt
    FROM goods_receipts gr
    JOIN purchase_orders po ON po.po_id = gr.po_id
    GROUP BY po.supplier_id
), quality AS (
    SELECT po.supplier_id,
           SUM(gri.quantity_received) AS units_received,
           SUM(gri.quantity_damaged) AS units_damaged,
           SUM(gri.quantity_received * gri.unit_cost) AS purchased_kzt
    FROM goods_receipt_items gri
    JOIN goods_receipts gr ON gr.receipt_id = gri.receipt_id
    JOIN purchase_orders po ON po.po_id = gr.po_id
    GROUP BY po.supplier_id
), scored AS (
    SELECT s.supplier_id, s.supplier_name, s.country, d.receipts_cnt,
           ROUND(100.0 * d.on_time_cnt / d.receipts_cnt, 1) AS on_time_pct,
           ROUND(100.0 * q.units_damaged / q.units_received, 2) AS damage_pct,
           q.purchased_kzt,
           ROUND(0.7 * (100.0 * d.on_time_cnt / d.receipts_cnt)
               + 0.3 * (100 - 20 * (100.0 * q.units_damaged / q.units_received)), 1) AS score
    FROM suppliers s
    JOIN delivery d ON d.supplier_id = s.supplier_id
    JOIN quality q ON q.supplier_id = s.supplier_id
)
SELECT RANK() OVER (ORDER BY score DESC) AS place, supplier_name, country, receipts_cnt,
       on_time_pct, damage_pct, purchased_kzt, score
FROM scored
ORDER BY place;

-- Q6.7: Авто-контроль минимального остатка: число позиций ниже порога по складам
SELECT warehouse_name, COUNT(*) AS positions_below_min, SUM(shortage) AS total_shortage_units
FROM v_low_stock
GROUP BY warehouse_name
ORDER BY positions_below_min DESC;

-- Q6.8: Топ-15 критичных дефицитов и рекомендуемый объём дозаказа
SELECT warehouse_name, sku, product_name, total_qty, min_stock_level, shortage, suggested_reorder_qty
FROM v_low_stock
ORDER BY shortage DESC
LIMIT 15;

-- Q6.9: Контрольная сверка: журнал движений vs остатки (ожидаем 0 расхождений)
SELECT COUNT(*) AS mismatched_positions
FROM (SELECT ws.stock_id, ws.quantity AS stock_qty,
             COALESCE((SELECT SUM(m.signed_qty) FROM v_movements_signed m
                       WHERE m.location_id = ws.location_id AND m.product_id = ws.product_id), 0) AS journal_qty
      FROM warehouse_stock ws) x
WHERE x.stock_qty <> x.journal_qty;

-- Q6.10: Топ-10 самых отгружаемых товаров (быстрооборачиваемые)
SELECT p.sku, p.product_name, SUM(sm.quantity) AS units_issued, COUNT(*) AS dispatches
FROM stock_movements sm
JOIN products p ON p.product_id = sm.product_id
WHERE sm.movement_type = 'issue'
GROUP BY p.sku, p.product_name
ORDER BY units_issued DESC
LIMIT 10;

-- Q6.11: Потоки перемещений между складами (откуда - куда, единиц)
SELECT wf.code AS from_wh, wt.code AS to_wh, COUNT(DISTINCT st.transfer_id) AS transfers, SUM(sti.quantity) AS units
FROM stock_transfers st
JOIN stock_transfer_items sti ON sti.transfer_id = st.transfer_id
JOIN warehouses wf ON wf.warehouse_id = st.from_warehouse_id
JOIN warehouses wt ON wt.warehouse_id = st.to_warehouse_id
WHERE st.status <> 'cancelled'
GROUP BY wf.code, wt.code
ORDER BY units DESC
LIMIT 12;

-- Q6.12: Точность инвентаризации по складам (% совпадений)
SELECT w.name AS warehouse, COUNT(*) AS checks_cnt,
       ROUND(100.0 * SUM(CASE WHEN ic.difference = 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS accuracy_pct,
       SUM(ic.difference) AS net_units
FROM inventory_checks ic
JOIN warehouses w ON w.warehouse_id = ic.warehouse_id
GROUP BY w.name
ORDER BY accuracy_pct;

-- Q6.13: Потери от брака при приёмке по поставщикам (штуки и стоимость)
SELECT s.supplier_name, SUM(gri.quantity_damaged) AS damaged_units,
       SUM(gri.quantity_damaged * gri.unit_cost) AS damage_cost_kzt
FROM goods_receipt_items gri
JOIN goods_receipts gr ON gr.receipt_id = gri.receipt_id
JOIN purchase_orders po ON po.po_id = gr.po_id
JOIN suppliers s ON s.supplier_id = po.supplier_id
GROUP BY s.supplier_name
HAVING SUM(gri.quantity_damaged) > 0
ORDER BY damage_cost_kzt DESC
LIMIT 10;

-- Q6.14: Просроченные заказы поставщикам (ожидались до 24.11.2026, не закрыты)
SELECT po.po_number, s.supplier_name, po.expected_date, po.status, po.total_amount
FROM purchase_orders po
JOIN suppliers s ON s.supplier_id = po.supplier_id
WHERE po.status IN ('sent', 'partially_received') AND po.expected_date < '2026-11-24'
ORDER BY po.expected_date
LIMIT 15;

-- Q6.15: Принятый товар по месяцам (поступления: штуки и стоимость)
SELECT SUBSTR(CAST(gr.receipt_date AS VARCHAR(10)), 1, 7) AS receipt_month,
       COUNT(DISTINCT gr.receipt_id) AS receipts_cnt,
       SUM(gri.quantity_received - gri.quantity_damaged) AS units_accepted,
       SUM((gri.quantity_received - gri.quantity_damaged) * gri.unit_cost) AS value_accepted_kzt
FROM goods_receipts gr
JOIN goods_receipt_items gri ON gri.receipt_id = gr.receipt_id
GROUP BY SUBSTR(CAST(gr.receipt_date AS VARCHAR(10)), 1, 7)
ORDER BY receipt_month;

-- Q6.16: Товары в пути (перемещения в статусе in_transit) - капитал вне складов
SELECT st.transfer_number, wf.code AS from_wh, wt.code AS to_wh, st.transfer_date,
       SUM(sti.quantity) AS units, SUM(sti.quantity * p.unit_cost) AS value_kzt
FROM stock_transfers st
JOIN stock_transfer_items sti ON sti.transfer_id = st.transfer_id
JOIN products p ON p.product_id = sti.product_id
JOIN warehouses wf ON wf.warehouse_id = st.from_warehouse_id
JOIN warehouses wt ON wt.warehouse_id = st.to_warehouse_id
WHERE st.status = 'in_transit'
GROUP BY st.transfer_number, wf.code, wt.code, st.transfer_date
ORDER BY value_kzt DESC;
