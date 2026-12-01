# Результаты: 06_business_analysis.sql

СУБД проверки: SQLite 3.45.1 (диалектная трансляция из PostgreSQL).

### Q6.1: Капитализация склада по себестоимости - по складам

```sql
SELECT w.name AS warehouse, SUM(v.total_qty) AS units, SUM(v.stock_value) AS capital_kzt,
       ROUND(100.0 * SUM(v.stock_value) / (SELECT SUM(stock_value) FROM v_stock_by_warehouse), 1) AS share_pct
FROM v_stock_by_warehouse v
JOIN warehouses w ON w.warehouse_id = v.warehouse_id
GROUP BY w.name
ORDER BY capital_kzt DESC;
```

**Строк в результате: 10**

| warehouse | units | capital_kzt | share_pct |
|---|---|---|---|
| Central Warehouse Almaty | 16751 | 1391311500 | 25.80 |
| Astana Distribution Center | 12595 | 846978500 | 15.70 |
| Atyrau Regional Warehouse | 5679 | 532743000 | 9.90 |
| Shymkent Regional Warehouse | 5208 | 522527200 | 9.70 |
| Pavlodar Regional Warehouse | 5604 | 464411800 | 8.60 |
| Karaganda Regional Warehouse | 5238 | 391126200 | 7.30 |
| Aktobe Regional Warehouse | 4550 | 361588700 | 6.70 |
| Semey Regional Warehouse | 4369 | 329490700 | 6.10 |
| Taraz Regional Warehouse | 2622 | 291785300 | 5.40 |
| Kostanay Regional Warehouse | 4747 | 251731600 | 4.70 |

### Q6.2: Капитализация по категориям товаров

```sql
SELECT c.category_name, SUM(v.total_qty) AS units, SUM(v.stock_value) AS capital_kzt
FROM v_stock_by_warehouse v
JOIN products p ON p.product_id = v.product_id
JOIN categories c ON c.category_id = p.category_id
GROUP BY c.category_name
ORDER BY capital_kzt DESC;
```

**Строк в результате: 15**

| category_name | units | capital_kzt |
|---|---|---|
| Home Appliances | 2868 | 684295800 |
| TV & Displays | 1972 | 677890800 |
| Laptops | 982 | 650311400 |
| Climate Control | 3608 | 600720100 |
| Gaming | 6200 | 549450800 |
| Smartphones | 1519 | 355757000 |
| Printers & Office | 3028 | 335676200 |
| Tablets | 2058 | 303893800 |
| Kitchen Appliances | 5652 | 279800600 |
| Audio | 5766 | 232034200 |
| Networking | 9006 | 223624900 |
| Smart Home | 6361 | 167696700 |
| Wearables | 3050 | 152314900 |
| Power & Cables | 8964 | 111197100 |
| Computer Accessories | 6329 | 59030200 |

### Q6.3: Топ-10 товаров по доле в капитализации (Парето / ABC)

```sql
SELECT p.sku, p.product_name, SUM(v.stock_value) AS capital_kzt,
       ROUND(100.0 * SUM(v.stock_value) / (SELECT SUM(stock_value) FROM v_stock_by_warehouse), 2) AS share_pct
FROM v_stock_by_warehouse v
JOIN products p ON p.product_id = v.product_id
GROUP BY p.sku, p.product_name
ORDER BY capital_kzt DESC
LIMIT 10;
```

**Строк в результате: 10**

| sku | product_name | capital_kzt | share_pct |
|---|---|---|---|
| LPT-0001 | Lenovo IdeaPad 3 15 | 263357800 | 4.89 |
| TVD-0005 | Hisense 55 A6K | 236192800 | 4.39 |
| GAM-0006 | HyperX Cloud II Headset | 230228500 | 4.28 |
| HAP-0006 | Beko Dryer DS7 | 223768000 | 4.16 |
| SPH-0010 | Infinix Hot 40 | 142532100 | 2.65 |
| CLM-0008 | Polaris Fan PSF | 138152800 | 2.57 |
| CLM-0006 | Samsung Air Conditioner AR12 | 122812500 | 2.28 |
| LPT-0010 | ASUS TUF Gaming F15 | 108570000 | 2.02 |
| TVD-0002 | LG OLED 55 C3 | 108106200 | 2.01 |
| HAP-0003 | Bosch Dishwasher SMS2 | 105910000 | 1.97 |

### Q6.4: Deadstock - товары с остатком, по которым не было движения более 90 дней

```sql
SELECT p.sku, p.product_name, c.category_name, SUM(ws.quantity) AS units,
       MAX(ws.last_movement_date) AS last_movement, SUM(ws.quantity * p.unit_cost) AS frozen_capital_kzt
FROM warehouse_stock ws
JOIN products p ON p.product_id = ws.product_id
JOIN categories c ON c.category_id = p.category_id
GROUP BY p.sku, p.product_name, c.category_name
HAVING MAX(ws.last_movement_date) < '2026-08-26' AND SUM(ws.quantity) > 0
ORDER BY frozen_capital_kzt DESC;
```

**Строк в результате: 37** (показаны первые 15)

| sku | product_name | category_name | units | last_movement | frozen_capital_kzt |
|---|---|---|---|---|---|
| LPT-0010 | ASUS TUF Gaming F15 | Laptops | 132 | 2026-05-18 | 108570000 |
| SPH-0006 | Apple iPhone 14 128GB | Smartphones | 272 | 2026-08-18 | 67700800 |
| TVD-0008 | Haier 32 Smart TV | TV & Displays | 84 | 2026-05-15 | 51802800 |
| TAB-0004 | Lenovo Tab M10 | Tablets | 134 | 2026-07-04 | 49593400 |
| LPT-0005 | Apple MacBook Air M2 | Laptops | 140 | 2026-03-28 | 49014000 |
| WRB-0002 | Samsung Galaxy Watch6 | Wearables | 692 | 2026-08-02 | 48232400 |
| LPT-0002 | ASUS VivoBook 15 | Laptops | 41 | 2025-12-17 | 40044700 |
| TVD-0004 | Xiaomi TV A2 43 | TV & Displays | 156 | 2026-03-02 | 37440000 |
| GAM-0009 | SteelSeries Arctis 5 | Gaming | 961 | 2026-05-10 | 37382900 |
| PRN-0010 | Pantum P2500W | Printers & Office | 176 | 2026-05-12 | 35024000 |
| SPH-0001 | Samsung Galaxy A55 128GB | Smartphones | 137 | 2026-02-26 | 32030600 |
| LPT-0004 | Acer Aspire 5 | Laptops | 67 | 2026-05-18 | 30987500 |
| HAP-0008 | Candy Washer CS4 | Home Appliances | 233 | 2026-05-02 | 30616200 |
| HAP-0004 | Indesit Washing Machine IWSC | Home Appliances | 175 | 2026-03-24 | 29977500 |
| LPT-0007 | MSI Modern 14 | Laptops | 116 | 2026-03-30 | 29719200 |

### Q6.5: Deadstock - итог: сколько товаров и какая доля капитала заморожена

```sql
SELECT COUNT(*) AS deadstock_products,
       SUM(d.capital) AS frozen_capital_kzt,
       ROUND(100.0 * SUM(d.capital) / (SELECT SUM(stock_value) FROM v_stock_by_warehouse), 1) AS pct_of_total_capital
FROM (SELECT ws.product_id, SUM(ws.quantity * p.unit_cost) AS capital
      FROM warehouse_stock ws
      JOIN products p ON p.product_id = ws.product_id
      GROUP BY ws.product_id
      HAVING MAX(ws.last_movement_date) < '2026-08-26' AND SUM(ws.quantity) > 0) d;
```

**Строк в результате: 1**

| deadstock_products | frozen_capital_kzt | pct_of_total_capital |
|---|---|---|
| 37 | 983146200 | 18.30 |

### Q6.6: Рейтинг поставщиков: своевременность (70%) и доля брака (30%) -> итоговый балл и место

```sql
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
```

**Строк в результате: 20** (показаны первые 15)

| place | supplier_name | country | receipts_cnt | on_time_pct | damage_pct | purchased_kzt | score |
|---|---|---|---|---|---|---|---|
| 1 | Karaganda Power Systems | Kazakhstan | 14 | 85.70 | 0.13 | 87323080 | 89.20 |
| 2 | Shymkent Logistic Trade | Kazakhstan | 24 | 70.80 | 0.48 | 769086160 | 76.70 |
| 3 | Xiaomi Authorized Distributor KZ | Kazakhstan | 25 | 68.00 | 0.28 | 467508640 | 75.90 |
| 4 | Guangzhou TechSource | China | 15 | 66.70 | 0.23 | 342418430 | 75.30 |
| 5 | Berlin Haushalt GmbH | Germany | 12 | 66.70 | 0.29 | 326952300 | 75.00 |
| 6 | Seoul Tech Supply | South Korea | 34 | 67.60 | 0.44 | 940997780 | 74.70 |
| 6 | Almaty Computer Systems | Kazakhstan | 14 | 64.30 | 0.04 | 281235950 | 74.70 |
| 8 | Astana Telecom Supply | Kazakhstan | 14 | 64.30 | 0.10 | 185235110 | 74.40 |
| 9 | Warsaw Home Tech | Poland | 9 | 66.70 | 0.44 | 107309420 | 74.00 |
| 10 | Tokyo Imaging Supply | Japan | 16 | 62.50 | 0.54 | 262369070 | 70.50 |
| 11 | Tianjin Audio Group | China | 17 | 58.80 | 0.26 | 401828300 | 69.60 |
| 12 | Istanbul Elektronik A.S. | Turkey | 18 | 55.60 | 0.22 | 425522990 | 67.60 |
| 13 | Dubai Smart Trading FZE | UAE | 15 | 53.30 | 0.20 | 297799800 | 66.10 |
| 14 | Milan Appliance S.p.A. | Italy | 24 | 54.20 | 0.55 | 482010400 | 64.60 |
| 15 | Moscow Digital Opt | Russia | 20 | 50.00 | 0.32 | 425931890 | 63.10 |

### Q6.7: Авто-контроль минимального остатка: число позиций ниже порога по складам

```sql
SELECT warehouse_name, COUNT(*) AS positions_below_min, SUM(shortage) AS total_shortage_units
FROM v_low_stock
GROUP BY warehouse_name
ORDER BY positions_below_min DESC;
```

**Строк в результате: 10**

| warehouse_name | positions_below_min | total_shortage_units |
|---|---|---|
| Pavlodar Regional Warehouse | 25 | 566 |
| Shymkent Regional Warehouse | 23 | 508 |
| Aktobe Regional Warehouse | 22 | 594 |
| Karaganda Regional Warehouse | 21 | 696 |
| Taraz Regional Warehouse | 20 | 437 |
| Astana Distribution Center | 20 | 547 |
| Kostanay Regional Warehouse | 17 | 517 |
| Central Warehouse Almaty | 17 | 423 |
| Semey Regional Warehouse | 16 | 279 |
| Atyrau Regional Warehouse | 11 | 273 |

### Q6.8: Топ-15 критичных дефицитов и рекомендуемый объём дозаказа

```sql
SELECT warehouse_name, sku, product_name, total_qty, min_stock_level, shortage, suggested_reorder_qty
FROM v_low_stock
ORDER BY shortage DESC
LIMIT 15;
```

**Строк в результате: 15**

| warehouse_name | sku | product_name | total_qty | min_stock_level | shortage | suggested_reorder_qty |
|---|---|---|---|---|---|---|
| Aktobe Regional Warehouse | PWR-0005 | Ugreen USB-C Cable 1m | 5 | 113 | 108 | 221 |
| Central Warehouse Almaty | NET-0007 | Huawei 4G Router B311 | 6 | 113 | 107 | 220 |
| Astana Distribution Center | NET-0007 | Huawei 4G Router B311 | 12 | 113 | 101 | 214 |
| Kostanay Regional Warehouse | PWR-0005 | Ugreen USB-C Cable 1m | 15 | 113 | 98 | 211 |
| Karaganda Regional Warehouse | NET-0007 | Huawei 4G Router B311 | 18 | 113 | 95 | 208 |
| Taraz Regional Warehouse | PWR-0007 | APC Back-UPS 650VA | 6 | 99 | 93 | 192 |
| Pavlodar Regional Warehouse | ACC-0005 | Samsung T7 Portable SSD | 34 | 119 | 85 | 204 |
| Semey Regional Warehouse | NET-0007 | Huawei 4G Router B311 | 28 | 113 | 85 | 198 |
| Karaganda Regional Warehouse | PWR-0005 | Ugreen USB-C Cable 1m | 34 | 113 | 79 | 192 |
| Aktobe Regional Warehouse | KIT-0009 | Scarlett Mixer SC-HM | 10 | 88 | 78 | 166 |
| Atyrau Regional Warehouse | SMH-0006 | Sonoff Smart Switch | 2 | 77 | 75 | 152 |
| Astana Distribution Center | SMH-0006 | Sonoff Smart Switch | 4 | 77 | 73 | 150 |
| Karaganda Regional Warehouse | AUD-0003 | Apple AirPods Pro 2 | 4 | 74 | 70 | 144 |
| Kostanay Regional Warehouse | ACC-0006 | WD Elements 2TB HDD | 20 | 90 | 70 | 160 |
| Kostanay Regional Warehouse | ACC-0003 | SanDisk Ultra 128GB USB | 24 | 91 | 67 | 158 |

### Q6.9: Контрольная сверка: журнал движений vs остатки (ожидаем 0 расхождений)

```sql
SELECT COUNT(*) AS mismatched_positions
FROM (SELECT ws.stock_id, ws.quantity AS stock_qty,
             COALESCE((SELECT SUM(m.signed_qty) FROM v_movements_signed m
                       WHERE m.location_id = ws.location_id AND m.product_id = ws.product_id), 0) AS journal_qty
      FROM warehouse_stock ws) x
WHERE x.stock_qty <> x.journal_qty;
```

**Строк в результате: 1**

| mismatched_positions |
|---|
| 0 |

### Q6.10: Топ-10 самых отгружаемых товаров (быстрооборачиваемые)

```sql
SELECT p.sku, p.product_name, SUM(sm.quantity) AS units_issued, COUNT(*) AS dispatches
FROM stock_movements sm
JOIN products p ON p.product_id = sm.product_id
WHERE sm.movement_type = 'issue'
GROUP BY p.sku, p.product_name
ORDER BY units_issued DESC
LIMIT 10;
```

**Строк в результате: 10**

| sku | product_name | units_issued | dispatches |
|---|---|---|---|
| NET-0005 | TP-Link TL-SG108 Switch | 832 | 38 |
| SMH-0006 | Sonoff Smart Switch | 676 | 42 |
| CLM-0005 | Zanussi Fan Heater ZFH | 599 | 28 |
| HAP-0009 | Hotpoint Fridge HT4 | 560 | 79 |
| SMH-0009 | Yandex Station Mini | 558 | 13 |
| CLM-0009 | Philips Air Purifier AC1 | 454 | 13 |
| PWR-0003 | Baseus 65W Charger | 439 | 19 |
| AUD-0001 | JBL Flip 6 | 401 | 16 |
| SMH-0007 | Xiaomi Robot Vacuum S10 | 354 | 9 |
| GAM-0004 | Logitech G102 Mouse | 350 | 36 |

### Q6.11: Потоки перемещений между складами (откуда - куда, единиц)

```sql
SELECT wf.code AS from_wh, wt.code AS to_wh, COUNT(DISTINCT st.transfer_id) AS transfers, SUM(sti.quantity) AS units
FROM stock_transfers st
JOIN stock_transfer_items sti ON sti.transfer_id = st.transfer_id
JOIN warehouses wf ON wf.warehouse_id = st.from_warehouse_id
JOIN warehouses wt ON wt.warehouse_id = st.to_warehouse_id
WHERE st.status <> 'cancelled'
GROUP BY wf.code, wt.code
ORDER BY units DESC
LIMIT 12;
```

**Строк в результате: 12**

| from_wh | to_wh | transfers | units |
|---|---|---|---|
| ALM | KAR | 12 | 895 |
| ALM | AST | 10 | 614 |
| ALM | KOS | 9 | 441 |
| ALM | PAV | 8 | 402 |
| ALM | TRZ | 6 | 324 |
| ALM | SHY | 5 | 299 |
| ALM | AKT | 4 | 227 |
| ALM | SEM | 4 | 216 |
| ALM | ATY | 3 | 177 |
| PAV | AST | 2 | 141 |
| AKT | TRZ | 2 | 111 |
| KOS | SHY | 1 | 101 |

### Q6.12: Точность инвентаризации по складам (% совпадений)

```sql
SELECT w.name AS warehouse, COUNT(*) AS checks_cnt,
       ROUND(100.0 * SUM(CASE WHEN ic.difference = 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS accuracy_pct,
       SUM(ic.difference) AS net_units
FROM inventory_checks ic
JOIN warehouses w ON w.warehouse_id = ic.warehouse_id
GROUP BY w.name
ORDER BY accuracy_pct;
```

**Строк в результате: 10**

| warehouse | checks_cnt | accuracy_pct | net_units |
|---|---|---|---|
| Karaganda Regional Warehouse | 13 | 61.50 | -15 |
| Astana Distribution Center | 31 | 71.00 | -7 |
| Semey Regional Warehouse | 14 | 71.40 | -1 |
| Atyrau Regional Warehouse | 18 | 77.80 | 2 |
| Central Warehouse Almaty | 70 | 78.60 | 24 |
| Kostanay Regional Warehouse | 10 | 80.00 | 3 |
| Shymkent Regional Warehouse | 25 | 80.00 | -2 |
| Aktobe Regional Warehouse | 24 | 87.50 | -3 |
| Pavlodar Regional Warehouse | 10 | 90.00 | -3 |
| Taraz Regional Warehouse | 4 | 100.00 | 0 |

### Q6.13: Потери от брака при приёмке по поставщикам (штуки и стоимость)

```sql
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
```

**Строк в результате: 10**

| supplier_name | damaged_units | damage_cost_kzt |
|---|---|---|
| Seoul Tech Supply | 8 | 4790690 |
| Shymkent Logistic Trade | 14 | 3542080 |
| Milan Appliance S.p.A. | 21 | 1849650 |
| Xiaomi Authorized Distributor KZ | 17 | 1797590 |
| Tianjin Audio Group | 10 | 1705330 |
| Tashkent IT Trade | 10 | 1328300 |
| Moscow Digital Opt | 13 | 1296880 |
| Hangzhou Smart Devices | 30 | 1286710 |
| Istanbul Elektronik A.S. | 8 | 979800 |
| Berlin Haushalt GmbH | 11 | 911460 |

### Q6.14: Просроченные заказы поставщикам (ожидались до 24.11.2026, не закрыты)

```sql
SELECT po.po_number, s.supplier_name, po.expected_date, po.status, po.total_amount
FROM purchase_orders po
JOIN suppliers s ON s.supplier_id = po.supplier_id
WHERE po.status IN ('sent', 'partially_received') AND po.expected_date < '2026-11-24'
ORDER BY po.expected_date
LIMIT 15;
```

**Строк в результате: 15**

| po_number | supplier_name | expected_date | status | total_amount |
|---|---|---|---|---|
| PO-00008 | Seoul Tech Supply | 2026-01-01 | partially_received | 31385640 |
| PO-00010 | Seoul Tech Supply | 2026-01-04 | partially_received | 22386250 |
| PO-00038 | Bishkek Electronics Opt | 2026-01-22 | sent | 3250640 |
| PO-00052 | Shymkent Logistic Trade | 2026-02-01 | partially_received | 27597250 |
| PO-00067 | Milan Appliance S.p.A. | 2026-02-26 | sent | 39151160 |
| PO-00082 | Xiaomi Authorized Distributor KZ | 2026-03-02 | sent | 23597010 |
| PO-00080 | Taiwan Peripherals Co | 2026-03-17 | sent | 7502780 |
| PO-00104 | Xiaomi Authorized Distributor KZ | 2026-03-18 | sent | 28046710 |
| PO-00091 | Taiwan Peripherals Co | 2026-03-23 | partially_received | 7229440 |
| PO-00130 | Shymkent Logistic Trade | 2026-04-08 | sent | 19461980 |
| PO-00131 | Seoul Tech Supply | 2026-04-22 | partially_received | 66289770 |
| PO-00159 | Bishkek Electronics Opt | 2026-05-01 | sent | 17443800 |
| PO-00144 | Milan Appliance S.p.A. | 2026-05-03 | partially_received | 38512900 |
| PO-00160 | Istanbul Elektronik A.S. | 2026-05-06 | sent | 23951660 |
| PO-00145 | Tianjin Audio Group | 2026-05-07 | sent | 25442160 |

### Q6.15: Принятый товар по месяцам (поступления: штуки и стоимость)

```sql
SELECT SUBSTR(CAST(gr.receipt_date AS VARCHAR(10)), 1, 7) AS receipt_month,
       COUNT(DISTINCT gr.receipt_id) AS receipts_cnt,
       SUM(gri.quantity_received - gri.quantity_damaged) AS units_accepted,
       SUM((gri.quantity_received - gri.quantity_damaged) * gri.unit_cost) AS value_accepted_kzt
FROM goods_receipts gr
JOIN goods_receipt_items gri ON gri.receipt_id = gr.receipt_id
GROUP BY SUBSTR(CAST(gr.receipt_date AS VARCHAR(10)), 1, 7)
ORDER BY receipt_month;
```

**Строк в результате: 12**

| receipt_month | receipts_cnt | units_accepted | value_accepted_kzt |
|---|---|---|---|
| 2025-12 | 8 | 1487 | 153967520 |
| 2026-01 | 32 | 5769 | 578808390 |
| 2026-02 | 22 | 5056 | 493962170 |
| 2026-03 | 31 | 7427 | 631455680 |
| 2026-04 | 35 | 8956 | 888682110 |
| 2026-05 | 38 | 9205 | 717093170 |
| 2026-06 | 40 | 10501 | 818401210 |
| 2026-07 | 40 | 11792 | 721152190 |
| 2026-08 | 34 | 7282 | 624889800 |
| 2026-09 | 34 | 8558 | 669002790 |
| 2026-10 | 19 | 3861 | 367689080 |
| 2026-11 | 15 | 2873 | 177191090 |

### Q6.16: Товары в пути (перемещения в статусе in_transit) - капитал вне складов

```sql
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
```

**Строк в результате: 9**

| transfer_number | from_wh | to_wh | transfer_date | units | value_kzt |
|---|---|---|---|---|---|
| TR-00097 | ALM | TRZ | 2026-11-22 | 120 | 15931800 |
| TR-00093 | ALM | TRZ | 2026-11-20 | 90 | 13457100 |
| TR-00091 | ALM | KAR | 2026-11-20 | 95 | 7620000 |
| TR-00096 | ALM | PAV | 2026-11-22 | 22 | 7018000 |
| TR-00090 | ALM | KAR | 2026-11-20 | 88 | 6748000 |
| TR-00100 | SEM | SHY | 2026-11-23 | 66 | 5445300 |
| TR-00095 | ALM | KAR | 2026-11-22 | 132 | 4328300 |
| TR-00094 | ALM | ATY | 2026-11-21 | 43 | 1207900 |
| TR-00099 | TRZ | KAR | 2026-11-23 | 9 | 234900 |
