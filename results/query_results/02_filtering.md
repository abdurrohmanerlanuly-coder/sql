# Результаты: 02_filtering.sql

СУБД проверки: SQLite 3.45.1 (диалектная трансляция из PostgreSQL).

### Q2.1: Дорогие товары (себестоимость выше 300 000 KZT)

```sql
SELECT sku, product_name, unit_cost
FROM products
WHERE unit_cost > 300000
ORDER BY unit_cost DESC;
```

**Строк в результате: 26** (показаны первые 15)

| sku | product_name | unit_cost |
|---|---|---|
| LPT-0002 | ASUS VivoBook 15 | 976700 |
| LPT-0001 | Lenovo IdeaPad 3 15 | 971800 |
| LPT-0010 | ASUS TUF Gaming F15 | 822500 |
| LPT-0003 | HP 255 G9 | 792200 |
| LPT-0009 | HP Pavilion 15 | 720100 |
| SPH-0003 | Xiaomi Redmi Note 13 Pro | 644800 |
| TVD-0002 | LG OLED 55 C3 | 632200 |
| TVD-0008 | Haier 32 Smart TV | 616700 |
| TVD-0009 | Samsung Crystal 65 CU7100 | 582700 |
| SPH-0008 | Realme 12 Pro | 566900 |
| TVD-0010 | LG UHD 43 UR78 | 555900 |
| TVD-0007 | Philips 43 PUS7 | 514700 |
| LPT-0004 | Acer Aspire 5 | 462500 |
| LPT-0008 | Lenovo ThinkPad E14 | 452700 |
| SPH-0005 | Apple iPhone 15 128GB | 443900 |

### Q2.2: Активные товары среднего ценового сегмента с высоким минимальным остатком (AND + BETWEEN)

```sql
SELECT sku, product_name, sale_price, min_stock_level
FROM products
WHERE sale_price BETWEEN 100000 AND 300000
  AND is_active = TRUE
  AND min_stock_level >= 20
ORDER BY sale_price;
```

**Строк в результате: 38** (показаны первые 15)

| sku | product_name | sale_price | min_stock_level |
|---|---|---|---|
| CLM-0003 | Xiaomi Humidifier 4 | 101400 | 56 |
| TAB-0005 | Huawei MatePad 11 | 103700 | 31 |
| NET-0010 | Asus RT-AX55 | 106700 | 52 |
| TAB-0006 | Realme Pad 2 | 109400 | 31 |
| TAB-0009 | Samsung Galaxy Tab S9 | 109500 | 34 |
| AUD-0005 | Xiaomi Redmi Buds 5 | 111000 | 45 |
| SPH-0002 | Samsung Galaxy S24 256GB | 121500 | 46 |
| GAM-0008 | Xbox Wireless Controller | 123500 | 57 |
| SPH-0007 | Honor 200 Lite | 128200 | 27 |
| CLM-0010 | Dyson Pure Cool TP04 | 129600 | 20 |
| PRN-0003 | Epson L3250 | 131600 | 27 |
| WRB-0003 | Xiaomi Smart Band 8 | 139100 | 27 |
| AUD-0007 | JBL Tune 510BT | 146000 | 25 |
| PRN-0005 | Xerox B210 | 148100 | 23 |
| WRB-0009 | Fitbit Charge 6 | 148900 | 26 |

### Q2.3: Поставщики из Китая или Турции, кроме тех, у кого отсрочка меньше 30 дней (OR + NOT)

```sql
SELECT supplier_name, country, lead_time_days, payment_terms_days
FROM suppliers
WHERE (country = 'China' OR country = 'Turkey')
  AND NOT payment_terms_days < 30
ORDER BY supplier_name;
```

**Строк в результате: 5**

| supplier_name | country | lead_time_days | payment_terms_days |
|---|---|---|---|
| Guangzhou TechSource | China | 26 | 45 |
| Hangzhou Smart Devices | China | 27 | 45 |
| Istanbul Elektronik A.S. | Turkey | 12 | 30 |
| Shenzhen Global Electronics | China | 28 | 45 |
| Tianjin Audio Group | China | 24 | 45 |

### Q2.4: Заказы поставщикам за сентябрь 2026 (BETWEEN по датам)

```sql
SELECT po_number, supplier_id, order_date, expected_date, status, total_amount
FROM purchase_orders
WHERE order_date BETWEEN '2026-09-01' AND '2026-09-30'
ORDER BY order_date;
```

**Строк в результате: 35** (показаны первые 15)

| po_number | supplier_id | order_date | expected_date | status | total_amount |
|---|---|---|---|---|---|
| PO-00325 | 8 | 2026-09-01 | 2026-09-10 | received | 29369280 |
| PO-00326 | 10 | 2026-09-01 | 2026-09-06 | received | 14260200 |
| PO-00327 | 6 | 2026-09-01 | 2026-09-20 | received | 36657020 |
| PO-00328 | 15 | 2026-09-02 | 2026-09-09 | received | 23333110 |
| PO-00329 | 20 | 2026-09-03 | 2026-09-09 | received | 6562450 |
| PO-00330 | 14 | 2026-09-03 | 2026-09-24 | received | 23183060 |
| PO-00331 | 18 | 2026-09-05 | 2026-09-30 | partially_received | 7798480 |
| PO-00332 | 9 | 2026-09-05 | 2026-09-11 | received | 16595090 |
| PO-00333 | 13 | 2026-09-06 | 2026-09-25 | received | 5808720 |
| PO-00334 | 4 | 2026-09-07 | 2026-09-29 | received | 24500400 |
| PO-00335 | 10 | 2026-09-07 | 2026-09-13 | received | 9826100 |
| PO-00336 | 6 | 2026-09-07 | 2026-09-28 | received | 24862140 |
| PO-00337 | 3 | 2026-09-07 | 2026-09-15 | received | 4638550 |
| PO-00338 | 19 | 2026-09-10 | 2026-09-14 | received | 9754880 |
| PO-00339 | 10 | 2026-09-13 | 2026-09-18 | received | 17849480 |

### Q2.5: Заказы, которые ещё не дошли до склада (IN)

```sql
SELECT po_number, order_date, expected_date, status
FROM purchase_orders
WHERE status IN ('draft', 'sent')
ORDER BY expected_date;
```

**Строк в результате: 36** (показаны первые 15)

| po_number | order_date | expected_date | status |
|---|---|---|---|
| PO-00038 | 2026-01-11 | 2026-01-22 | sent |
| PO-00067 | 2026-02-04 | 2026-02-26 | sent |
| PO-00082 | 2026-02-24 | 2026-03-02 | sent |
| PO-00080 | 2026-02-21 | 2026-03-17 | sent |
| PO-00104 | 2026-03-11 | 2026-03-18 | sent |
| PO-00130 | 2026-04-01 | 2026-04-08 | sent |
| PO-00159 | 2026-04-23 | 2026-05-01 | sent |
| PO-00160 | 2026-04-23 | 2026-05-06 | sent |
| PO-00145 | 2026-04-13 | 2026-05-07 | sent |
| PO-00190 | 2026-05-19 | 2026-06-16 | sent |
| PO-00199 | 2026-05-25 | 2026-06-18 | sent |
| PO-00201 | 2026-05-26 | 2026-06-19 | sent |
| PO-00248 | 2026-06-27 | 2026-07-03 | sent |
| PO-00243 | 2026-06-23 | 2026-07-05 | sent |
| PO-00276 | 2026-07-13 | 2026-07-20 | sent |

### Q2.6: Товары бренда Samsung (LIKE 'prefix%')

```sql
SELECT sku, product_name, unit_cost
FROM products
WHERE product_name LIKE 'Samsung%'
ORDER BY product_name;
```

**Строк в результате: 12**

| sku | product_name | unit_cost |
|---|---|---|
| PWR-0009 | Samsung 25W Charger | 2000 |
| CLM-0006 | Samsung Air Conditioner AR12 | 312500 |
| TVD-0009 | Samsung Crystal 65 CU7100 | 582700 |
| SPH-0001 | Samsung Galaxy A55 128GB | 233800 |
| AUD-0004 | Samsung Galaxy Buds2 | 25600 |
| SPH-0002 | Samsung Galaxy S24 256GB | 97200 |
| TAB-0001 | Samsung Galaxy Tab A9 | 208100 |
| TAB-0009 | Samsung Galaxy Tab S9 | 85200 |
| WRB-0002 | Samsung Galaxy Watch6 | 69700 |
| TVD-0001 | Samsung QLED 55 Q60C | 261800 |
| HAP-0002 | Samsung Refrigerator RB34 | 250500 |
| ACC-0005 | Samsung T7 Portable SSD | 4000 |

### Q2.7: Товары, в названии которых есть Pro или Air (LIKE '%...%' + OR)

```sql
SELECT sku, product_name
FROM products
WHERE product_name LIKE '%Pro%' OR product_name LIKE '%Air%'
ORDER BY product_name;
```

**Строк в результате: 12**

| sku | product_name |
|---|---|
| AUD-0003 | Apple AirPods Pro 2 |
| LPT-0005 | Apple MacBook Air M2 |
| TAB-0008 | Apple iPad Air 5 |
| CLM-0004 | Electrolux Air Conditioner 09 |
| CLM-0007 | Gree Air Conditioner 18K |
| CLM-0001 | Midea Air Conditioner 12K |
| KIT-0001 | Philips Air Fryer HD9200 |
| CLM-0009 | Philips Air Purifier AC1 |
| PWR-0010 | Pilot S Surge Protector 5m |
| SPH-0008 | Realme 12 Pro |
| CLM-0006 | Samsung Air Conditioner AR12 |
| SPH-0003 | Xiaomi Redmi Note 13 Pro |

### Q2.8: Крупные перемещения между складами в октябре 2026 (IN + BETWEEN + AND + LIMIT)

```sql
SELECT movement_id, product_id, warehouse_id, movement_type, quantity, movement_date
FROM stock_movements
WHERE movement_type IN ('transfer_in', 'transfer_out')
  AND movement_date BETWEEN '2026-10-01 00:00:00' AND '2026-10-31 23:59:59'
  AND quantity >= 30
ORDER BY quantity DESC
LIMIT 20;
```

**Строк в результате: 11**

| movement_id | product_id | warehouse_id | movement_type | quantity | movement_date |
|---|---|---|---|---|---|
| 1950 | 50 | 10 | transfer_out | 64 | 2026-10-03 08:08:54 |
| 1962 | 50 | 3 | transfer_in | 64 | 2026-10-04 12:43:51 |
| 1935 | 2 | 7 | transfer_in | 53 | 2026-10-01 10:53:16 |
| 1947 | 59 | 7 | transfer_in | 50 | 2026-10-02 16:50:44 |
| 2046 | 29 | 1 | transfer_out | 47 | 2026-10-16 14:04:52 |
| 2055 | 29 | 2 | transfer_in | 47 | 2026-10-17 08:40:45 |
| 1938 | 150 | 9 | transfer_in | 44 | 2026-10-01 13:27:53 |
| 1939 | 123 | 9 | transfer_in | 37 | 2026-10-01 13:27:53 |
| 1934 | 74 | 7 | transfer_in | 33 | 2026-10-01 10:53:16 |
| 1945 | 92 | 1 | transfer_out | 32 | 2026-10-02 15:37:00 |
| 1976 | 92 | 3 | transfer_in | 32 | 2026-10-05 14:04:55 |

### Q2.9: Сотрудники, которые не работают сейчас ИЛИ приняты на работу в 2024+ (OR + NOT + >=)

```sql
SELECT full_name, position, status, hire_date
FROM employees
WHERE status <> 'active' OR hire_date >= '2024-01-01'
ORDER BY hire_date DESC;
```

**Строк в результате: 19** (показаны первые 15)

| full_name | position | status | hire_date |
|---|---|---|---|
| Sanzhar Nurlanov | Procurement Manager | active | 2025-09-26 |
| Dmitry Nurlanov | Storekeeper | active | 2025-06-19 |
| Aibek Smirnov | Storekeeper | active | 2025-06-02 |
| Olga Sultanov | Logistics Coordinator | active | 2025-05-04 |
| Elena Smirnov | Procurement Manager | active | 2025-02-21 |
| Zarina Omarov | Storekeeper | active | 2025-01-31 |
| Yerlan Seitov | Logistics Coordinator | active | 2025-01-09 |
| Olga Akhmetov | Procurement Manager | active | 2024-12-14 |
| Sergey Zhaksybekov | Storekeeper | active | 2024-10-20 |
| Ruslan Kasymov | Storekeeper | active | 2024-09-02 |
| Irina Omarov | Inventory Specialist | active | 2024-08-22 |
| Nurlan Petrov | Warehouse Manager | active | 2024-07-19 |
| Olga Yusupov | Warehouse Manager | active | 2024-06-19 |
| Dinara Yusupov | Warehouse Manager | on_leave | 2024-02-19 |
| Marat Petrov | Procurement Manager | active | 2024-02-14 |

### Q2.10: Существенные расхождения при инвентаризации (не менее 5 шт.)

```sql
SELECT check_id, warehouse_id, product_id, check_date, system_qty, counted_qty, difference
FROM inventory_checks
WHERE difference <> 0 AND ABS(difference) >= 5
ORDER BY ABS(difference) DESC;
```

**Строк в результате: 6**

| check_id | warehouse_id | product_id | check_date | system_qty | counted_qty | difference |
|---|---|---|---|---|---|---|
| 113 | 4 | 81 | 2026-06-03 | 14 | 3 | -11 |
| 18 | 1 | 84 | 2026-01-16 | 2 | 10 | 8 |
| 63 | 4 | 120 | 2026-03-22 | 126 | 120 | -6 |
| 47 | 2 | 138 | 2026-02-16 | 72 | 67 | -5 |
| 70 | 1 | 150 | 2026-03-30 | 202 | 207 | 5 |
| 137 | 1 | 58 | 2026-06-25 | 30 | 35 | 5 |
