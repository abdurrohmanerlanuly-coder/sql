# Результаты: 03_aggregation.sql

СУБД проверки: SQLite 3.45.1 (диалектная трансляция из PostgreSQL).

### Q3.1: Количество и средняя себестоимость товаров по категориям (GROUP BY)

```sql
SELECT c.category_name, COUNT(*) AS products_cnt, ROUND(AVG(p.unit_cost), 2) AS avg_cost
FROM products p
JOIN categories c ON c.category_id = p.category_id
GROUP BY c.category_name
ORDER BY avg_cost DESC;
```

**Строк в результате: 15**

| category_name | products_cnt | avg_cost |
|---|---|---|
| Laptops | 10 | 610,110.00 |
| TV & Displays | 10 | 418,410.00 |
| Smartphones | 10 | 298,430.00 |
| Home Appliances | 10 | 234,980.00 |
| Tablets | 10 | 207,380.00 |
| Climate Control | 10 | 174,910.00 |
| Printers & Office | 10 | 145,140.00 |
| Gaming | 10 | 126,770.00 |
| Kitchen Appliances | 10 | 68,370.00 |
| Wearables | 10 | 58,930.00 |
| Audio | 10 | 57,830.00 |
| Networking | 10 | 38,670.00 |
| Smart Home | 10 | 28,760.00 |
| Power & Cables | 10 | 14,690.00 |
| Computer Accessories | 10 | 13,340.00 |

### Q3.2: Остаток единиц и позиций по складам (GROUP BY)

```sql
SELECT w.name AS warehouse, SUM(ws.quantity) AS units, COUNT(*) AS stock_rows
FROM warehouse_stock ws
JOIN warehouses w ON w.warehouse_id = ws.warehouse_id
GROUP BY w.name
ORDER BY units DESC;
```

**Строк в результате: 10**

| warehouse | units | stock_rows |
|---|---|---|
| Central Warehouse Almaty | 16751 | 226 |
| Astana Distribution Center | 12595 | 154 |
| Atyrau Regional Warehouse | 5679 | 75 |
| Pavlodar Regional Warehouse | 5604 | 87 |
| Karaganda Regional Warehouse | 5238 | 86 |
| Shymkent Regional Warehouse | 5208 | 90 |
| Kostanay Regional Warehouse | 4747 | 66 |
| Aktobe Regional Warehouse | 4550 | 72 |
| Semey Regional Warehouse | 4369 | 61 |
| Taraz Regional Warehouse | 2622 | 54 |

### Q3.3: Движения по типам: количество операций и сумма единиц (GROUP BY)

```sql
SELECT movement_type, COUNT(*) AS operations, SUM(quantity) AS units
FROM stock_movements
GROUP BY movement_type
ORDER BY units DESC;
```

**Строк в результате: 6**

| movement_type | operations | units |
|---|---|---|
| receipt | 817 | 82767 |
| issue | 959 | 14737 |
| transfer_out | 239 | 5227 |
| transfer_in | 214 | 4562 |
| adjustment_out | 24 | 65 |
| adjustment_in | 24 | 63 |

### Q3.4: Заказы поставщикам по статусам: количество и сумма (GROUP BY)

```sql
SELECT status, COUNT(*) AS orders_cnt, SUM(total_amount) AS total_kzt
FROM purchase_orders
GROUP BY status
ORDER BY total_kzt DESC;
```

**Строк в результате: 5**

| status | orders_cnt | total_kzt |
|---|---|---|
| received | 329 | 6808290160 |
| sent | 32 | 527831050 |
| partially_received | 19 | 494789460 |
| cancelled | 16 | 339922000 |
| draft | 4 | 92358100 |

### Q3.5: Сумма закупок по месяцам (GROUP BY по выражению)

```sql
SELECT SUBSTR(CAST(order_date AS VARCHAR(10)), 1, 7) AS order_month,
       COUNT(*) AS orders_cnt,
       SUM(total_amount) AS total_kzt
FROM purchase_orders
WHERE status <> 'cancelled'
GROUP BY SUBSTR(CAST(order_date AS VARCHAR(10)), 1, 7)
ORDER BY order_month;
```

**Строк в результате: 12**

| order_month | orders_cnt | total_kzt |
|---|---|---|
| 2025-12 | 26 | 538699860 |
| 2026-01 | 28 | 631754690 |
| 2026-02 | 25 | 489261820 |
| 2026-03 | 41 | 927034740 |
| 2026-04 | 39 | 877626920 |
| 2026-05 | 41 | 911703860 |
| 2026-06 | 45 | 845582740 |
| 2026-07 | 36 | 717720310 |
| 2026-08 | 30 | 670478130 |
| 2026-09 | 34 | 635734880 |
| 2026-10 | 22 | 317928660 |
| 2026-11 | 17 | 359742160 |

### Q3.6: Результаты инвентаризации по складам (GROUP BY)

```sql
SELECT w.name AS warehouse, COUNT(*) AS checks_cnt,
       SUM(CASE WHEN ic.difference <> 0 THEN 1 ELSE 0 END) AS with_discrepancy,
       SUM(ic.difference) AS net_difference_units
FROM inventory_checks ic
JOIN warehouses w ON w.warehouse_id = ic.warehouse_id
GROUP BY w.name
ORDER BY checks_cnt DESC;
```

**Строк в результате: 10**

| warehouse | checks_cnt | with_discrepancy | net_difference_units |
|---|---|---|---|
| Central Warehouse Almaty | 70 | 15 | 24 |
| Astana Distribution Center | 31 | 9 | -7 |
| Shymkent Regional Warehouse | 25 | 5 | -2 |
| Aktobe Regional Warehouse | 24 | 3 | -3 |
| Atyrau Regional Warehouse | 18 | 4 | 2 |
| Semey Regional Warehouse | 14 | 4 | -1 |
| Karaganda Regional Warehouse | 13 | 5 | -15 |
| Kostanay Regional Warehouse | 10 | 2 | 3 |
| Pavlodar Regional Warehouse | 10 | 1 | -3 |
| Taraz Regional Warehouse | 4 | 0 | 0 |

### Q3.7: HAVING - дорогие категории: средняя себестоимость активных товаров выше 100 000

```sql
SELECT category_id, COUNT(*) AS products_cnt, ROUND(AVG(unit_cost), 2) AS avg_cost
FROM products
WHERE is_active = TRUE
GROUP BY category_id
HAVING AVG(unit_cost) > 100000
ORDER BY avg_cost DESC;
```

**Строк в результате: 8**

| category_id | products_cnt | avg_cost |
|---|---|---|
| 7 | 10 | 610,110.00 |
| 12 | 10 | 418,410.00 |
| 6 | 10 | 298,430.00 |
| 9 | 10 | 234,980.00 |
| 8 | 10 | 207,380.00 |
| 11 | 10 | 174,910.00 |
| 19 | 10 | 145,140.00 |
| 14 | 10 | 126,770.00 |

### Q3.8: HAVING - склады с остатком более 5000 единиц (WHERE отсекает пустые ячейки)

```sql
SELECT warehouse_id, SUM(quantity) AS units
FROM warehouse_stock
WHERE quantity > 0
GROUP BY warehouse_id
HAVING SUM(quantity) > 5000
ORDER BY units DESC;
```

**Строк в результате: 6**

| warehouse_id | units |
|---|---|
| 1 | 16751 |
| 2 | 12595 |
| 6 | 5679 |
| 7 | 5604 |
| 4 | 5238 |
| 3 | 5208 |

### Q3.9: HAVING - поставщики с суммой неотменённых заказов более 300 млн KZT

```sql
SELECT supplier_id, COUNT(*) AS orders_cnt, SUM(total_amount) AS total_kzt
FROM purchase_orders
WHERE status <> 'cancelled'
GROUP BY supplier_id
HAVING SUM(total_amount) > 300000000
ORDER BY total_kzt DESC;
```

**Строк в результате: 13**

| supplier_id | orders_cnt | total_kzt |
|---|---|---|
| 4 | 35 | 1119712480 |
| 19 | 25 | 855747300 |
| 14 | 25 | 601625590 |
| 3 | 28 | 568031480 |
| 5 | 20 | 457443760 |
| 12 | 20 | 451665230 |
| 8 | 22 | 449603910 |
| 2 | 17 | 416310950 |
| 1 | 28 | 414104020 |
| 15 | 18 | 360625500 |
| 18 | 20 | 351637380 |
| 7 | 16 | 332540520 |
| 6 | 12 | 327505980 |

### Q3.10: HAVING - товары, отгруженные в сумме не менее 200 единиц

```sql
SELECT product_id, COUNT(*) AS dispatches, SUM(quantity) AS units_issued
FROM stock_movements
WHERE movement_type = 'issue'
GROUP BY product_id
HAVING SUM(quantity) >= 200
ORDER BY units_issued DESC;
```

**Строк в результате: 25** (показаны первые 15)

| product_id | dispatches | units_issued |
|---|---|---|
| 95 | 38 | 832 |
| 106 | 42 | 676 |
| 55 | 28 | 599 |
| 39 | 79 | 560 |
| 109 | 13 | 558 |
| 59 | 13 | 454 |
| 143 | 19 | 439 |
| 71 | 16 | 401 |
| 107 | 9 | 354 |
| 84 | 36 | 350 |
| 150 | 10 | 349 |
| 33 | 31 | 337 |
| 36 | 37 | 336 |
| 53 | 29 | 326 |
| 120 | 14 | 320 |

### Q3.11: HAVING - кладовщики с 20+ приёмками за период (WHERE по статусу приёмки)

```sql
SELECT received_by, COUNT(*) AS receipts_cnt
FROM goods_receipts
WHERE status IN ('completed', 'partial')
GROUP BY received_by
HAVING COUNT(*) >= 20
ORDER BY receipts_cnt DESC;
```

**Строк в результате: 6**

| received_by | receipts_cnt |
|---|---|
| 2 | 64 |
| 3 | 45 |
| 9 | 28 |
| 26 | 26 |
| 8 | 22 |
| 15 | 20 |

### Q3.12: HAVING - товары, лежащие минимум на 7 складах одновременно

```sql
SELECT product_id, COUNT(DISTINCT warehouse_id) AS warehouses_cnt, SUM(quantity) AS units
FROM warehouse_stock
WHERE quantity > 0
GROUP BY product_id
HAVING COUNT(DISTINCT warehouse_id) >= 7
ORDER BY warehouses_cnt DESC, units DESC;
```

**Строк в результате: 24** (показаны первые 15)

| product_id | warehouses_cnt | units |
|---|---|---|
| 65 | 10 | 779 |
| 11 | 10 | 271 |
| 141 | 9 | 868 |
| 33 | 9 | 700 |
| 86 | 9 | 685 |
| 59 | 9 | 491 |
| 62 | 9 | 171 |
| 98 | 8 | 3142 |
| 84 | 8 | 829 |
| 48 | 8 | 641 |
| 58 | 8 | 596 |
| 71 | 8 | 560 |
| 57 | 8 | 306 |
| 95 | 7 | 2704 |
| 83 | 7 | 1743 |
