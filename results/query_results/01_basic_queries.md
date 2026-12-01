# Результаты: 01_basic_queries.sql

СУБД проверки: SQLite 3.45.1 (диалектная трансляция из PostgreSQL).

### Q1.1: Все склады, отсортированные по вместимости (ORDER BY)

```sql
SELECT warehouse_id, code, name, city, capacity_m3
FROM warehouses
ORDER BY capacity_m3 DESC;
```

**Строк в результате: 10**

| warehouse_id | code | name | city | capacity_m3 |
|---|---|---|---|---|
| 1 | ALM | Central Warehouse Almaty | Almaty | 52000 |
| 2 | AST | Astana Distribution Center | Astana | 30000 |
| 3 | SHY | Shymkent Regional Warehouse | Shymkent | 18000 |
| 4 | KAR | Karaganda Regional Warehouse | Karaganda | 14000 |
| 5 | AKT | Aktobe Regional Warehouse | Aktobe | 12000 |
| 6 | ATY | Atyrau Regional Warehouse | Atyrau | 11000 |
| 7 | PAV | Pavlodar Regional Warehouse | Pavlodar | 10000 |
| 9 | KOS | Kostanay Regional Warehouse | Kostanay | 9500 |
| 8 | SEM | Semey Regional Warehouse | Semey | 9000 |
| 10 | TRZ | Taraz Regional Warehouse | Taraz | 8500 |

### Q1.2: Страны поставщиков без повторов (DISTINCT)

```sql
SELECT DISTINCT country
FROM suppliers
ORDER BY country;
```

**Строк в результате: 13**

| country |
|---|
| China |
| Germany |
| Italy |
| Japan |
| Kazakhstan |
| Kyrgyzstan |
| Poland |
| Russia |
| South Korea |
| Taiwan |
| Turkey |
| UAE |
| Uzbekistan |

### Q1.3: 10 самых дорогих товаров по себестоимости (ORDER BY + LIMIT)

```sql
SELECT sku, product_name, unit_cost, sale_price
FROM products
ORDER BY unit_cost DESC
LIMIT 10;
```

**Строк в результате: 10**

| sku | product_name | unit_cost | sale_price |
|---|---|---|---|
| LPT-0002 | ASUS VivoBook 15 | 976700 | 1105400 |
| LPT-0001 | Lenovo IdeaPad 3 15 | 971800 | 1236400 |
| LPT-0010 | ASUS TUF Gaming F15 | 822500 | 992400 |
| LPT-0003 | HP 255 G9 | 792200 | 997600 |
| LPT-0009 | HP Pavilion 15 | 720100 | 892800 |
| SPH-0003 | Xiaomi Redmi Note 13 Pro | 644800 | 793500 |
| TVD-0002 | LG OLED 55 C3 | 632200 | 717900 |
| TVD-0008 | Haier 32 Smart TV | 616700 | 729700 |
| TVD-0009 | Samsung Crystal 65 CU7100 | 582700 | 695500 |
| SPH-0008 | Realme 12 Pro | 566900 | 646900 |

### Q1.4: Количество записей в ключевых справочниках (COUNT)

```sql
SELECT COUNT(*) AS total_products,
       COUNT(DISTINCT category_id) AS categories_used,
       COUNT(DISTINCT supplier_id) AS suppliers_used
FROM products;
```

**Строк в результате: 1**

| total_products | categories_used | suppliers_used |
|---|---|---|
| 150 | 15 | 20 |

### Q1.5: Общее количество единиц товара на всех складах (SUM)

```sql
SELECT SUM(quantity) AS total_units_in_stock,
       COUNT(*) AS stock_rows
FROM warehouse_stock;
```

**Строк в результате: 1**

| total_units_in_stock | stock_rows |
|---|---|
| 67363 | 971 |

### Q1.6: Средняя себестоимость, цена и наценка в тенге (AVG)

```sql
SELECT ROUND(AVG(unit_cost), 2) AS avg_unit_cost,
       ROUND(AVG(sale_price), 2) AS avg_sale_price,
       ROUND(AVG(sale_price - unit_cost), 2) AS avg_markup
FROM products;
```

**Строк в результате: 1**

| avg_unit_cost | avg_sale_price | avg_markup |
|---|---|---|
| 166,448.00 | 203,206.00 | 36,758.00 |

### Q1.7: Минимальная и максимальная сумма заказа поставщику (MIN / MAX)

```sql
SELECT MIN(total_amount) AS min_po_amount,
       MAX(total_amount) AS max_po_amount,
       MIN(order_date) AS first_order_date,
       MAX(order_date) AS last_order_date
FROM purchase_orders;
```

**Строк в результате: 1**

| min_po_amount | max_po_amount | first_order_date | last_order_date |
|---|---|---|---|
| 339980 | 68026950 | 2025-12-01 | 2026-11-18 |

### Q1.8: Общая стоимость товара на складах по себестоимости (SUM + JOIN)

```sql
SELECT SUM(ws.quantity * p.unit_cost) AS total_stock_value_kzt
FROM warehouse_stock ws
JOIN products p ON p.product_id = ws.product_id;
```

**Строк в результате: 1**

| total_stock_value_kzt |
|---|
| 5383694500 |
