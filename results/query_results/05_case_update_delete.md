# Результаты: 05_case_update_delete.sql

СУБД проверки: SQLite 3.45.1 (диалектная трансляция из PostgreSQL).

### Q5.1: Статус остатка по связке склад-товар (сегментация по минимальному остатку)

```sql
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
```

**Строк в результате: 3**

| level_status | positions | stock_value_kzt |
|---|---|---|
| OK | 398 | 3605515400 |
| BELOW_MIN | 190 | 338082300 |
| OVERSTOCK | 65 | 1440096800 |

### Q5.2: Ценовой сегмент товара и средняя наценка в процентах

```sql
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
```

**Строк в результате: 3**

| price_segment | products_cnt | avg_markup_pct |
|---|---|---|
| Budget | 79 | 21.50 |
| Mid | 56 | 23.00 |
| Premium | 15 | 21.20 |

### Q5.3: Своевременность приёмки: фактическая дата против ожидаемой

```sql
SELECT CASE WHEN gr.receipt_date <= po.expected_date THEN 'On time' ELSE 'Late' END AS delivery_status,
       COUNT(*) AS receipts_cnt
FROM goods_receipts gr
JOIN purchase_orders po ON po.po_id = gr.po_id
GROUP BY CASE WHEN gr.receipt_date <= po.expected_date THEN 'On time' ELSE 'Late' END;
```

**Строк в результате: 2**

| delivery_status | receipts_cnt |
|---|---|
| Late | 150 |
| On time | 198 |

### Q5.4: Точность инвентаризации: классификация расхождения

```sql
SELECT CASE WHEN difference = 0 THEN 'Exact'
            WHEN ABS(difference) <= 3 THEN 'Minor (1-3 units)'
            ELSE 'Major (4+ units)' END AS accuracy_class,
       COUNT(*) AS checks_cnt
FROM inventory_checks
GROUP BY CASE WHEN difference = 0 THEN 'Exact'
              WHEN ABS(difference) <= 3 THEN 'Minor (1-3 units)'
              ELSE 'Major (4+ units)' END
ORDER BY checks_cnt DESC;
```

**Строк в результате: 3**

| accuracy_class | checks_cnt |
|---|---|
| Exact | 171 |
| Minor (1-3 units) | 40 |
| Major (4+ units) | 8 |

### Q5.5: Тип поставщика по сроку поставки

```sql
SELECT supplier_name, country, lead_time_days,
       CASE WHEN lead_time_days <= 7 THEN 'Local / fast'
            WHEN lead_time_days <= 21 THEN 'Regional'
            ELSE 'Overseas' END AS supplier_type
FROM suppliers
ORDER BY lead_time_days;
```

**Строк в результате: 20** (показаны первые 15)

| supplier_name | country | lead_time_days | supplier_type |
|---|---|---|---|
| Almaty Computer Systems | Kazakhstan | 3 | Local / fast |
| Karaganda Power Systems | Kazakhstan | 3 | Local / fast |
| Astana Telecom Supply | Kazakhstan | 4 | Local / fast |
| Shymkent Logistic Trade | Kazakhstan | 4 | Local / fast |
| Xiaomi Authorized Distributor KZ | Kazakhstan | 5 | Local / fast |
| Tashkent IT Trade | Uzbekistan | 7 | Local / fast |
| Bishkek Electronics Opt | Kyrgyzstan | 8 | Regional |
| Moscow Digital Opt | Russia | 9 | Regional |
| Dubai Smart Trading FZE | UAE | 10 | Regional |
| Istanbul Elektronik A.S. | Turkey | 12 | Regional |
| Warsaw Home Tech | Poland | 16 | Regional |
| Berlin Haushalt GmbH | Germany | 18 | Regional |
| Milan Appliance S.p.A. | Italy | 20 | Regional |
| Seoul Tech Supply | South Korea | 21 | Regional |
| Taiwan Peripherals Co | Taiwan | 22 | Overseas |

### Q5.6: Премия сотрудникам по числу выполненных складских операций (LEFT JOIN + CASE)

```sql
SELECT e.full_name, e.position, COUNT(sm.movement_id) AS operations,
       CASE WHEN COUNT(sm.movement_id) >= 150 THEN 'Bonus 15%'
            WHEN COUNT(sm.movement_id) >= 50 THEN 'Bonus 7%'
            ELSE 'No bonus' END AS bonus
FROM employees e
LEFT JOIN stock_movements sm ON sm.employee_id = e.employee_id
GROUP BY e.employee_id, e.full_name, e.position
ORDER BY operations DESC
LIMIT 15;
```

**Строк в результате: 15**

| full_name | position | operations | bonus |
|---|---|---|---|
| Dinara Mukhametov | Storekeeper | 299 | Bonus 15% |
| Gulnara Petrov | Storekeeper | 264 | Bonus 15% |
| Sanzhar Akhmetov | Logistics Coordinator | 153 | Bonus 15% |
| Sergey Smirnov | Storekeeper | 142 | Bonus 7% |
| Ruslan Kasymov | Storekeeper | 142 | Bonus 7% |
| Zarina Omarov | Storekeeper | 134 | Bonus 7% |
| Aliya Kasymov | Storekeeper | 99 | Bonus 7% |
| Aliya Ivanov | Storekeeper | 96 | Bonus 7% |
| Aibek Smirnov | Storekeeper | 91 | Bonus 7% |
| Dinara Zhumabayev | Storekeeper | 90 | Bonus 7% |
| Sanzhar Baimukhanov | Storekeeper | 89 | Bonus 7% |
| Serik Ismailov | Storekeeper | 86 | Bonus 7% |
| Zarina Akhmetov | Storekeeper | 84 | Bonus 7% |
| Assel Rakhimov | Storekeeper | 80 | Bonus 7% |
| Sergey Zhaksybekov | Storekeeper | 68 | Bonus 7% |

### Q5.7: ALTER 1 - штрихкод товара

```sql
ALTER TABLE products ADD COLUMN barcode VARCHAR(20);
```

Выполнено, затронуто строк: 0

### Q5.8: ALTER 2 - сайт поставщика

```sql
ALTER TABLE suppliers ADD COLUMN website VARCHAR(120);
```

Выполнено, затронуто строк: 0

### Q5.9: ALTER 3 - примечание к ячейке хранения

```sql
ALTER TABLE warehouse_locations ADD COLUMN notes VARCHAR(200);
```

Выполнено, затронуто строк: 0

### Q5.10: ALTER 4 - переименование столбца phone -> phone_number

```sql
ALTER TABLE employees RENAME COLUMN phone TO phone_number;
```

Выполнено, затронуто строк: 0

### Q5.11: UPDATE 1 - поднять минимальный остаток смартфонов на 20% (высокий спрос)

```sql
UPDATE products
SET min_stock_level = CAST(min_stock_level * 1.2 AS INTEGER)
WHERE category_id = 6 AND is_active = TRUE;
```

Выполнено, затронуто строк: 10

### Q5.12: UPDATE 2 - пометить просроченные заказы (ожидались до 24.10.2026, но не закрыты)

```sql
UPDATE purchase_orders
SET note = 'Overdue - supplier contacted'
WHERE status IN ('sent', 'partially_received') AND expected_date < '2026-10-24';
```

Выполнено, затронуто строк: 39

### Q5.13: UPDATE 3 - сгенерировать внутренний штрихкод из product_id

```sql
UPDATE products
SET barcode = '4870' || CAST(product_id + 100000 AS VARCHAR(10))
WHERE barcode IS NULL;
```

Выполнено, затронуто строк: 150

### Q5.14: подготовка - тестовый поставщик и тестовый товар

```sql
INSERT INTO suppliers (supplier_name, contact_person, phone, email, country, city)
VALUES ('TEST Supplier LLP', 'Test Person', '+7 700 000 00 00', 'test@test-supplier.com', 'Kazakhstan', 'Almaty');
```

Выполнено, затронуто строк: 1

### 

```sql
INSERT INTO products (sku, product_name, category_id, supplier_id, unit_cost, sale_price, min_stock_level)
VALUES ('TEST-0001', 'TEST Product', 6, (SELECT supplier_id FROM suppliers WHERE supplier_name = 'TEST Supplier LLP'), 1000, 1500, 5);
```

Выполнено, затронуто строк: 1

### Q5.15: DELETE 1 - удалить тестовый товар

```sql
DELETE FROM products WHERE sku = 'TEST-0001';
```

Выполнено, затронуто строк: 1

### Q5.16: DELETE 2 - удалить тестового поставщика

```sql
DELETE FROM suppliers WHERE supplier_name LIKE 'TEST%';
```

Выполнено, затронуто строк: 1

### Q5.17: резервная копия справочника товаров

```sql
CREATE TABLE products_backup AS SELECT * FROM products;
```

Выполнено, затронуто строк: 0

### Q5.18: DROP - удалить резервную таблицу

```sql
DROP TABLE products_backup;
```

Выполнено, затронуто строк: 0
