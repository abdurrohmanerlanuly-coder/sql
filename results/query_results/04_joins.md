# Результаты: 04_joins.sql

СУБД проверки: SQLite 3.45.1 (диалектная трансляция из PostgreSQL).

### Q4.1: INNER JOIN (3 таблицы): товар - категория - поставщик

```sql
SELECT p.sku, p.product_name, c.category_name, s.supplier_name, s.country
FROM products p
INNER JOIN categories c ON c.category_id = p.category_id
INNER JOIN suppliers s ON s.supplier_id = p.supplier_id
ORDER BY c.category_name, p.product_name
LIMIT 20;
```

**Строк в результате: 20** (показаны первые 15)

| sku | product_name | category_name | supplier_name | country |
|---|---|---|---|---|
| AUD-0010 | Anker Soundcore Q30 | Audio | Tianjin Audio Group | China |
| AUD-0003 | Apple AirPods Pro 2 | Audio | Dubai Smart Trading FZE | UAE |
| AUD-0008 | Harman Kardon Onyx 7 | Audio | Warsaw Home Tech | Poland |
| AUD-0001 | JBL Flip 6 | Audio | Tianjin Audio Group | China |
| AUD-0007 | JBL Tune 510BT | Audio | Tianjin Audio Group | China |
| AUD-0009 | Marshall Emberton II | Audio | Dubai Smart Trading FZE | UAE |
| AUD-0004 | Samsung Galaxy Buds2 | Audio | Tianjin Audio Group | China |
| AUD-0006 | Sony SRS-XB13 | Audio | Dubai Smart Trading FZE | UAE |
| AUD-0002 | Sony WH-CH520 | Audio | Warsaw Home Tech | Poland |
| AUD-0005 | Xiaomi Redmi Buds 5 | Audio | Warsaw Home Tech | Poland |
| CLM-0002 | Ballu Heater BEC | Climate Control | Tashkent IT Trade | Uzbekistan |
| CLM-0010 | Dyson Pure Cool TP04 | Climate Control | Milan Appliance S.p.A. | Italy |
| CLM-0004 | Electrolux Air Conditioner 09 | Climate Control | Milan Appliance S.p.A. | Italy |
| CLM-0007 | Gree Air Conditioner 18K | Climate Control | Milan Appliance S.p.A. | Italy |
| CLM-0001 | Midea Air Conditioner 12K | Climate Control | Milan Appliance S.p.A. | Italy |

### Q4.2: INNER JOIN (4 таблицы): где именно лежит товар (склад, ячейка, количество)

```sql
SELECT w.code AS warehouse, wl.location_code, p.sku, p.product_name, ws.quantity
FROM warehouse_stock ws
INNER JOIN warehouses w ON w.warehouse_id = ws.warehouse_id
INNER JOIN warehouse_locations wl ON wl.location_id = ws.location_id
INNER JOIN products p ON p.product_id = ws.product_id
ORDER BY ws.quantity DESC
LIMIT 20;
```

**Строк в результате: 20** (показаны первые 15)

| warehouse | location_code | sku | product_name | quantity |
|---|---|---|---|---|
| AST | AST-D-04-02 | PWR-0006 | Vention HDMI Cable 2m | 528 |
| KOS | KOS-D-04-01 | NET-0005 | TP-Link TL-SG108 Switch | 478 |
| ATY | ATY-C-03-02 | PWR-0006 | Vention HDMI Cable 2m | 397 |
| AST | AST-D-04-02 | NET-0008 | Tenda AC10 | 395 |
| KOS | KOS-C-03-03 | NET-0008 | Tenda AC10 | 395 |
| SHY | SHY-B-02-02 | ACC-0008 | Defender Webcam C-110 | 384 |
| PAV | PAV-D-04-02 | NET-0008 | Tenda AC10 | 380 |
| AST | AST-C-03-01 | SMH-0002 | Yeelight LED Bulb | 371 |
| AST | AST-A-01-01 | PWR-0005 | Ugreen USB-C Cable 1m | 369 |
| SEM | SEM-A-01-03 | NET-0005 | TP-Link TL-SG108 Switch | 368 |
| ALM | ALM-A-01-02 | NET-0006 | Ubiquiti UniFi AP | 367 |
| ALM | ALM-A-01-02 | ACC-0009 | Hama Laptop Bag 15.6 | 365 |
| SEM | SEM-D-04-01 | AUD-0003 | Apple AirPods Pro 2 | 365 |
| ALM | ALM-B-02-01 | PWR-0004 | Apple 20W USB-C Charger | 364 |
| KOS | KOS-A-01-03 | PWR-0009 | Samsung 25W Charger | 364 |

### Q4.3: INNER JOIN (4 таблицы): заказы поставщикам со складом назначения и автором заказа

```sql
SELECT po.po_number, s.supplier_name, w.name AS destination, e.full_name AS created_by, po.status, po.total_amount
FROM purchase_orders po
INNER JOIN suppliers s ON s.supplier_id = po.supplier_id
INNER JOIN warehouses w ON w.warehouse_id = po.warehouse_id
INNER JOIN employees e ON e.employee_id = po.created_by
ORDER BY po.total_amount DESC
LIMIT 15;
```

**Строк в результате: 15**

| po_number | supplier_name | destination | created_by | status | total_amount |
|---|---|---|---|---|---|
| PO-00013 | Seoul Tech Supply | Astana Distribution Center | Saltanat Zhumabayev | received | 68026950 |
| PO-00131 | Seoul Tech Supply | Shymkent Regional Warehouse | Olga Akhmetov | partially_received | 66289770 |
| PO-00122 | Seoul Tech Supply | Central Warehouse Almaty | Marat Petrov | received | 65036160 |
| PO-00311 | Seoul Tech Supply | Atyrau Regional Warehouse | Sanzhar Nurlanov | received | 57454110 |
| PO-00287 | Shymkent Logistic Trade | Karaganda Regional Warehouse | Madina Sadykov | received | 56945830 |
| PO-00150 | Shymkent Logistic Trade | Central Warehouse Almaty | Marat Petrov | received | 56791500 |
| PO-00051 | Guangzhou TechSource | Taraz Regional Warehouse | Marat Smirnov | received | 55971040 |
| PO-00233 | Milan Appliance S.p.A. | Aktobe Regional Warehouse | Sergey Kasymov | received | 55620120 |
| PO-00064 | Guangzhou TechSource | Pavlodar Regional Warehouse | Irina Smirnov | received | 54574860 |
| PO-00358 | Seoul Tech Supply | Shymkent Regional Warehouse | Olga Akhmetov | received | 52851780 |
| PO-00186 | Shymkent Logistic Trade | Central Warehouse Almaty | Marat Petrov | received | 52732720 |
| PO-00360 | Berlin Haushalt GmbH | Central Warehouse Almaty | Marat Petrov | received | 51972780 |
| PO-00400 | Seoul Tech Supply | Central Warehouse Almaty | Marat Petrov | draft | 50598280 |
| PO-00273 | Milan Appliance S.p.A. | Taraz Regional Warehouse | Marat Smirnov | partially_received | 50572440 |
| PO-00032 | Shymkent Logistic Trade | Kostanay Regional Warehouse | Bauyrzhan Seitov | received | 49777530 |

### Q4.4: LEFT JOIN: товары, которых нет ни на одном складе (IS NULL справа)

```sql
SELECT p.product_id, p.sku, p.product_name
FROM products p
LEFT JOIN warehouse_stock ws ON ws.product_id = p.product_id
WHERE ws.stock_id IS NULL;
```

**Строк в результате: 1**

| product_id | sku | product_name |
|---|---|---|
| 5 | SPH-0005 | Apple iPhone 15 128GB |

### Q4.5: LEFT JOIN + GROUP BY: все поставщики и число их неотменённых заказов

```sql
SELECT s.supplier_name, COUNT(po.po_id) AS orders_cnt, COALESCE(SUM(po.total_amount), 0) AS total_kzt
FROM suppliers s
LEFT JOIN purchase_orders po ON po.supplier_id = s.supplier_id AND po.status <> 'cancelled'
GROUP BY s.supplier_name
ORDER BY total_kzt DESC;
```

**Строк в результате: 20** (показаны первые 15)

| supplier_name | orders_cnt | total_kzt |
|---|---|---|
| Seoul Tech Supply | 35 | 1119712480 |
| Shymkent Logistic Trade | 25 | 855747300 |
| Milan Appliance S.p.A. | 25 | 601625590 |
| Xiaomi Authorized Distributor KZ | 28 | 568031480 |
| Istanbul Elektronik A.S. | 20 | 457443760 |
| Tianjin Audio Group | 20 | 451665230 |
| Moscow Digital Opt | 22 | 449603910 |
| Guangzhou TechSource | 17 | 416310950 |
| Shenzhen Global Electronics | 28 | 414104020 |
| Tashkent IT Trade | 18 | 360625500 |
| Tokyo Imaging Supply | 20 | 351637380 |
| Dubai Smart Trading FZE | 16 | 332540520 |
| Berlin Haushalt GmbH | 12 | 327505980 |
| Almaty Computer Systems | 15 | 285905090 |
| Astana Telecom Supply | 16 | 232190170 |

### Q4.6: RIGHT JOIN: все заказы и их приёмки (заказы без приёмки видны как NULL слева)

```sql
SELECT po.po_number, po.status, gr.receipt_number, gr.receipt_date
FROM goods_receipts gr
RIGHT JOIN purchase_orders po ON po.po_id = gr.po_id
WHERE gr.receipt_id IS NULL
ORDER BY po.order_date;
```

**Строк в результате: 52** (показаны первые 15)

| po_number | status | receipt_number | receipt_date |
|---|---|---|---|
| PO-00016 | cancelled | NULL | NULL |
| PO-00026 | cancelled | NULL | NULL |
| PO-00038 | sent | NULL | NULL |
| PO-00040 | cancelled | NULL | NULL |
| PO-00045 | cancelled | NULL | NULL |
| PO-00054 | cancelled | NULL | NULL |
| PO-00067 | sent | NULL | NULL |
| PO-00071 | cancelled | NULL | NULL |
| PO-00078 | cancelled | NULL | NULL |
| PO-00080 | sent | NULL | NULL |
| PO-00082 | sent | NULL | NULL |
| PO-00089 | cancelled | NULL | NULL |
| PO-00094 | cancelled | NULL | NULL |
| PO-00104 | sent | NULL | NULL |
| PO-00130 | sent | NULL | NULL |

### Q4.7: FULL OUTER JOIN через UNION (LEFT + RIGHT): товары и число их перемещений

```sql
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
```

**Строк в результате: 15**

| sku | transfers_cnt |
|---|---|
| ACC-0001 | NULL |
| ACC-0004 | NULL |
| ACC-0005 | NULL |
| ACC-0007 | NULL |
| ACC-0009 | NULL |
| AUD-0009 | NULL |
| AUD-0010 | NULL |
| CLM-0001 | NULL |
| CLM-0003 | NULL |
| GAM-0002 | NULL |
| GAM-0007 | NULL |
| GAM-0008 | NULL |
| GAM-0009 | NULL |
| HAP-0001 | NULL |
| HAP-0002 | NULL |

### Q4.8: INNER JOIN (4 таблицы, склад подключён дважды): маршрут перемещения

```sql
SELECT st.transfer_number, wf.code AS from_wh, wt.code AS to_wh, e.full_name AS requested_by, st.transfer_date, st.status
FROM stock_transfers st
INNER JOIN warehouses wf ON wf.warehouse_id = st.from_warehouse_id
INNER JOIN warehouses wt ON wt.warehouse_id = st.to_warehouse_id
INNER JOIN employees e ON e.employee_id = st.requested_by
ORDER BY st.transfer_date DESC
LIMIT 15;
```

**Строк в результате: 15**

| transfer_number | from_wh | to_wh | requested_by | transfer_date | status |
|---|---|---|---|---|---|
| TR-00099 | TRZ | KAR | Sanzhar Alimov | 2026-11-23 | in_transit |
| TR-00100 | SEM | SHY | Yerlan Seitov | 2026-11-23 | in_transit |
| TR-00095 | ALM | KAR | Sanzhar Akhmetov | 2026-11-22 | in_transit |
| TR-00096 | ALM | PAV | Sanzhar Akhmetov | 2026-11-22 | in_transit |
| TR-00097 | ALM | TRZ | Sanzhar Akhmetov | 2026-11-22 | in_transit |
| TR-00098 | KAR | SHY | Arman Ivanov | 2026-11-22 | cancelled |
| TR-00094 | ALM | ATY | Sanzhar Akhmetov | 2026-11-21 | in_transit |
| TR-00090 | ALM | KAR | Sanzhar Akhmetov | 2026-11-20 | in_transit |
| TR-00091 | ALM | KAR | Sanzhar Akhmetov | 2026-11-20 | in_transit |
| TR-00092 | ALM | TRZ | Sanzhar Akhmetov | 2026-11-20 | completed |
| TR-00093 | ALM | TRZ | Sanzhar Akhmetov | 2026-11-20 | in_transit |
| TR-00089 | SEM | KAR | Yerlan Seitov | 2026-11-11 | completed |
| TR-00088 | ALM | PAV | Sanzhar Akhmetov | 2026-11-06 | completed |
| TR-00087 | ALM | KOS | Sanzhar Akhmetov | 2026-11-05 | completed |
| TR-00086 | ALM | KOS | Sanzhar Akhmetov | 2026-11-04 | completed |

### Q4.9: INNER JOIN (5 таблиц): детали приёмки - накладная, товар, поставщик, ячейка

```sql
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
```

**Строк в результате: 15**

| receipt_number | receipt_date | product_name | supplier_name | location_code | quantity_received | quantity_damaged |
|---|---|---|---|---|---|---|
| GR-00147 | 2026-05-16 | TP-Link TL-SG108 Switch | Bishkek Electronics Opt | SEM-A-01-03 | 385 | 17 |
| GR-00022 | 2026-01-15 | Sonoff Smart Switch | Tokyo Imaging Supply | ALM-B-02-02 | 322 | 15 |
| GR-00072 | 2026-03-10 | Scarlett Mixer SC-HM | Hangzhou Smart Devices | ALM-A-01-01 | 273 | 11 |
| GR-00251 | 2026-08-05 | Hama Laptop Bag 15.6 | Shenzhen Global Electronics | ALM-A-01-02 | 376 | 11 |
| GR-00158 | 2026-05-23 | Yandex Station Mini | Tokyo Imaging Supply | KAR-C-03-01 | 291 | 9 |
| GR-00217 | 2026-07-06 | Xiaomi Robot Vacuum S10 | Xiaomi Authorized Distributor KZ | KAR-C-03-02 | 180 | 8 |
| GR-00215 | 2026-07-04 | APC Back-UPS 650VA | Karaganda Power Systems | ATY-C-03-01 | 235 | 7 |
| GR-00234 | 2026-07-19 | Redmond Multicooker RMC-M4 | Hangzhou Smart Devices | AST-B-02-01 | 198 | 7 |
| GR-00324 | 2026-10-18 | Yeelight LED Bulb | Hangzhou Smart Devices | TRZ-C-03-03 | 221 | 7 |
| GR-00040 | 2026-01-31 | Kyocera ECOSYS P2040dn | Moscow Digital Opt | ATY-A-01-03 | 189 | 6 |
| GR-00066 | 2026-03-04 | Xiaomi Redmi Buds 5 | Warsaw Home Tech | PAV-B-02-01 | 144 | 6 |
| GR-00119 | 2026-04-20 | Philips Air Purifier AC1 | Dubai Smart Trading FZE | TRZ-A-01-01 | 162 | 6 |
| GR-00345 | 2026-11-17 | Zanussi Fan Heater ZFH | Tashkent IT Trade | ATY-A-01-01 | 178 | 6 |
| GR-00077 | 2026-03-12 | Panasonic Microwave NN-ST | Berlin Haushalt GmbH | KAR-A-01-02 | 135 | 5 |
| GR-00094 | 2026-04-01 | Braun Hand Blender MQ5 | Milan Appliance S.p.A. | PAV-B-02-03 | 123 | 5 |

### Q4.10: INNER JOIN (4 таблицы): инвентаризации с расхождениями - склад, товар, проверяющий

```sql
SELECT ic.check_date, w.name AS warehouse, p.product_name, e.full_name AS checked_by,
       ic.system_qty, ic.counted_qty, ic.difference
FROM inventory_checks ic
INNER JOIN warehouses w ON w.warehouse_id = ic.warehouse_id
INNER JOIN products p ON p.product_id = ic.product_id
INNER JOIN employees e ON e.employee_id = ic.checked_by
WHERE ic.difference <> 0
ORDER BY ic.check_date DESC
LIMIT 15;
```

**Строк в результате: 15**

| check_date | warehouse | product_name | checked_by | system_qty | counted_qty | difference |
|---|---|---|---|---|---|---|
| 2026-11-18 | Aktobe Regional Warehouse | Bosch Kettle TWK3 | Irina Omarov | 180 | 178 | -2 |
| 2026-11-16 | Central Warehouse Almaty | Sony SRS-XB13 | Dinara Nurlanov | 70 | 68 | -2 |
| 2026-11-15 | Central Warehouse Almaty | Bosch Dishwasher SMS2 | Dinara Nurlanov | 6 | 7 | 1 |
| 2026-11-08 | Astana Distribution Center | TP-Link TL-SG108 Switch | Dana Tulegenov | 268 | 270 | 2 |
| 2026-11-02 | Semey Regional Warehouse | Gree Air Conditioner 18K | Aibek Sadykov | 27 | 24 | -3 |
| 2026-10-23 | Shymkent Regional Warehouse | Hisense 55 A6K | Marat Abenov | 68 | 67 | -1 |
| 2026-10-15 | Astana Distribution Center | Epson Ink 103 Black | Dana Tulegenov | 60 | 61 | 1 |
| 2026-10-14 | Central Warehouse Almaty | Scarlett Mixer SC-HM | Dinara Nurlanov | 122 | 125 | 3 |
| 2026-09-15 | Central Warehouse Almaty | Logitech G102 Mouse | Dinara Nurlanov | 158 | 161 | 3 |
| 2026-08-26 | Central Warehouse Almaty | Samsung Crystal 65 CU7100 | Dinara Nurlanov | 20 | 16 | -4 |
| 2026-08-22 | Shymkent Regional Warehouse | Microsoft Xbox Series S | Marat Abenov | 65 | 67 | 2 |
| 2026-08-12 | Central Warehouse Almaty | Samsung Air Conditioner AR12 | Dinara Nurlanov | 60 | 59 | -1 |
| 2026-08-06 | Aktobe Regional Warehouse | Nintendo Switch OLED | Irina Omarov | 13 | 15 | 2 |
| 2026-08-04 | Central Warehouse Almaty | WD Elements 2TB HDD | Dinara Nurlanov | 294 | 292 | -2 |
| 2026-08-03 | Semey Regional Warehouse | Keenetic Giga KN-1011 | Aibek Sadykov | 83 | 85 | 2 |

### Q4.11: SELF JOIN: категория и её родительская группа

```sql
SELECT c.category_name AS category, p.category_name AS parent_group
FROM categories c
LEFT JOIN categories p ON p.category_id = c.parent_category_id
ORDER BY parent_group, category;
```

**Строк в результате: 20** (показаны первые 15)

| category | parent_group |
|---|---|
| AV & Gaming | NULL |
| Accessories & Office | NULL |
| Home & Kitchen | NULL |
| Mobile & Computers | NULL |
| Networking & Smart Devices | NULL |
| Audio | AV & Gaming |
| Gaming | AV & Gaming |
| TV & Displays | AV & Gaming |
| Computer Accessories | Accessories & Office |
| Power & Cables | Accessories & Office |
| Printers & Office | Accessories & Office |
| Climate Control | Home & Kitchen |
| Home Appliances | Home & Kitchen |
| Kitchen Appliances | Home & Kitchen |
| Laptops | Mobile & Computers |
