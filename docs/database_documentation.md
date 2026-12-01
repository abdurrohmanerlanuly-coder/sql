# Техническая документация БД: Warehouse Management System (Case 11)

## 1. Бизнес-сценарий

TechMarket Distribution - дистрибьютор электроники и бытовой техники в Казахстане. Центральный склад в Алматы принимает товар от 20 поставщиков, распределяет его по 9 региональным складам и отгружает в розницу. Проблемы бизнеса: замороженный капитал в неликвидах, дефицит одних позиций при избытке других, срывы сроков поставщиков, расхождения при инвентаризации.

**Цели системы:** учёт приёмки, перемещений между складами, инвентаризации, автоконтроль минимального остатка и аналитика (капитализация, deadstock, рейтинг поставщиков).

## 2. СУБД и запуск

PostgreSQL 13+. Порядок: `01_create_tables.sql` -> `02_insert_data.sql` -> `03_constraints.sql` -> `queries/01..06`.

## 3. Нормализация (3NF)

- 1NF: все поля атомарны; повторяющиеся группы вынесены в позиции (`*_items`).
- 2NF: у таблиц-связок (`purchase_order_items`, `stock_transfer_items`) атрибуты зависят от всего ключа; суррогатные PK + UNIQUE на естественную пару.
- 3NF: транзитивных зависимостей нет (категория, поставщик, сотрудник хранятся ссылками). Осознанная денормализация: `warehouse_id` продублирован в `warehouse_stock`, `stock_movements`, `inventory_checks` для быстрых отчётов; согласованность гарантирует составной FK `(location_id, warehouse_id) -> warehouse_locations`.

## 4. Связи

| Дочерняя таблица | Столбец | Родительская таблица | Тип |
|---|---|---|---|
| employees | warehouse_id | warehouses.warehouse_id | 1:M |
| categories | parent_category_id | categories.category_id | 1:M |
| products | supplier_id | suppliers.supplier_id | 1:M |
| products | category_id | categories.category_id | 1:M |
| warehouse_locations | warehouse_id | warehouses.warehouse_id | 1:M |
| purchase_orders | created_by | employees.employee_id | 1:M |
| purchase_orders | warehouse_id | warehouses.warehouse_id | 1:M |
| purchase_orders | supplier_id | suppliers.supplier_id | 1:M |
| purchase_order_items | product_id | products.product_id | 1:M |
| purchase_order_items | po_id | purchase_orders.po_id | 1:M |
| goods_receipts | received_by | employees.employee_id | 1:M |
| goods_receipts | warehouse_id | warehouses.warehouse_id | 1:M |
| goods_receipts | po_id | purchase_orders.po_id | 1:M |
| goods_receipt_items | location_id | warehouse_locations.location_id | 1:M |
| goods_receipt_items | product_id | products.product_id | 1:M |
| goods_receipt_items | po_item_id | purchase_order_items.po_item_id | 1:M |
| goods_receipt_items | receipt_id | goods_receipts.receipt_id | 1:M |
| stock_transfers | requested_by | employees.employee_id | 1:M |
| stock_transfers | to_warehouse_id | warehouses.warehouse_id | 1:M |
| stock_transfers | from_warehouse_id | warehouses.warehouse_id | 1:M |
| stock_transfer_items | to_location_id | warehouse_locations.location_id | 1:M |
| stock_transfer_items | from_location_id | warehouse_locations.location_id | 1:M |
| stock_transfer_items | product_id | products.product_id | 1:M |
| stock_transfer_items | transfer_id | stock_transfers.transfer_id | 1:M |
| warehouse_stock | product_id | products.product_id | 1:M |
| warehouse_stock | location_id | warehouse_locations.location_id | 1:M |
| warehouse_stock | warehouse_id | warehouse_locations.warehouse_id | 1:M |
| stock_movements | employee_id | employees.employee_id | 1:M |
| stock_movements | location_id | warehouse_locations.location_id | 1:M |
| stock_movements | warehouse_id | warehouse_locations.warehouse_id | 1:M |
| stock_movements | product_id | products.product_id | 1:M |
| inventory_checks | checked_by | employees.employee_id | 1:M |
| inventory_checks | product_id | products.product_id | 1:M |
| inventory_checks | location_id | warehouse_locations.location_id | 1:M |
| inventory_checks | warehouse_id | warehouse_locations.warehouse_id | 1:M |

M:M реализованы через junction-таблицы: `purchase_order_items` (заказ-товар), `stock_transfer_items` (перемещение-товар), `goods_receipt_items` (приёмка-товар), `warehouse_stock` (товар-ячейка/склад).

## 5. Словарь таблиц

### warehouses (10 строк)

Склады сети: центральный (Алматы) и 9 региональных.

| Столбец | Тип | NOT NULL | Ключ | По умолчанию |
|---|---|---|---|---|
| warehouse_id | INTEGER | да | PK |  |
| code | VARCHAR(10) | да |  |  |
| name | VARCHAR(100) | да |  |  |
| city | VARCHAR(60) | да |  |  |
| address | VARCHAR(200) | да |  |  |
| capacity_m3 | INTEGER | да |  |  |
| status | VARCHAR(20) | да |  | 'active' |
| opened_date | DATE | да |  | CURRENT_DATE |

### employees (60 строк)

Сотрудники складов (кладовщики, закупки, логистика, инвентаризация).

| Столбец | Тип | NOT NULL | Ключ | По умолчанию |
|---|---|---|---|---|
| employee_id | INTEGER | да | PK |  |
| full_name | VARCHAR(120) | да |  |  |
| position | VARCHAR(40) | да |  |  |
| warehouse_id | INTEGER | да | FK |  |
| phone | VARCHAR(20) | да |  |  |
| email | VARCHAR(100) | да |  |  |
| hire_date | DATE | да |  | CURRENT_DATE |
| status | VARCHAR(20) | да |  | 'active' |

### categories (20 строк)

Дерево категорий товаров (5 групп верхнего уровня, 15 подкатегорий).

| Столбец | Тип | NOT NULL | Ключ | По умолчанию |
|---|---|---|---|---|
| category_id | INTEGER | да | PK |  |
| category_name | VARCHAR(80) | да |  |  |
| parent_category_id | INTEGER | нет | FK |  |
| description | VARCHAR(200) | нет |  |  |

### suppliers (20 строк)

Поставщики с условиями поставки и оплаты.

| Столбец | Тип | NOT NULL | Ключ | По умолчанию |
|---|---|---|---|---|
| supplier_id | INTEGER | да | PK |  |
| supplier_name | VARCHAR(120) | да |  |  |
| contact_person | VARCHAR(120) | да |  |  |
| phone | VARCHAR(20) | да |  |  |
| email | VARCHAR(100) | да |  |  |
| country | VARCHAR(60) | да |  |  |
| city | VARCHAR(60) | да |  |  |
| lead_time_days | INTEGER | да |  | 14 |
| payment_terms_days | INTEGER | да |  | 30 |
| is_active | BOOLEAN | да |  | TRUE |
| created_date | DATE | да |  | CURRENT_DATE |

### products (150 строк)

Каталог товаров, себестоимость, цена, минимальный остаток на складе.

| Столбец | Тип | NOT NULL | Ключ | По умолчанию |
|---|---|---|---|---|
| product_id | INTEGER | да | PK |  |
| sku | VARCHAR(20) | да |  |  |
| product_name | VARCHAR(150) | да |  |  |
| category_id | INTEGER | да | FK |  |
| supplier_id | INTEGER | да | FK |  |
| unit | VARCHAR(10) | да |  | 'pcs' |
| unit_cost | NUMERIC(12,2) | да |  |  |
| sale_price | NUMERIC(12,2) | да |  |  |
| min_stock_level | INTEGER | да |  | 0 |
| weight_kg | NUMERIC(8,2) | нет |  |  |
| is_active | BOOLEAN | да |  | TRUE |
| created_date | DATE | да |  | CURRENT_DATE |

### warehouse_locations (120 строк)

Ячейки хранения внутри склада (зона/проход/стеллаж).

| Столбец | Тип | NOT NULL | Ключ | По умолчанию |
|---|---|---|---|---|
| location_id | INTEGER | да | PK |  |
| warehouse_id | INTEGER | да | FK |  |
| location_code | VARCHAR(30) | да |  |  |
| zone | CHAR(1) | да |  |  |
| aisle | INTEGER | да |  |  |
| rack | INTEGER | да |  |  |
| location_type | VARCHAR(10) | да |  | 'shelf' |
| max_capacity_units | INTEGER | да |  |  |
| is_active | BOOLEAN | да |  | TRUE |

### purchase_orders (400 строк)

Заказы поставщикам.

| Столбец | Тип | NOT NULL | Ключ | По умолчанию |
|---|---|---|---|---|
| po_id | INTEGER | да | PK |  |
| po_number | VARCHAR(20) | да |  |  |
| supplier_id | INTEGER | да | FK |  |
| warehouse_id | INTEGER | да | FK |  |
| created_by | INTEGER | да | FK |  |
| order_date | DATE | да |  | CURRENT_DATE |
| expected_date | DATE | да |  |  |
| status | VARCHAR(20) | да |  | 'draft' |
| total_amount | NUMERIC(14,2) | да |  | 0 |
| note | VARCHAR(200) | нет |  |  |

### purchase_order_items (977 строк)

Позиции заказов (M:M заказ-товар).

| Столбец | Тип | NOT NULL | Ключ | По умолчанию |
|---|---|---|---|---|
| po_item_id | INTEGER | да | PK |  |
| po_id | INTEGER | да | FK |  |
| product_id | INTEGER | да | FK |  |
| quantity_ordered | INTEGER | да |  |  |
| unit_price | NUMERIC(12,2) | да |  |  |

### goods_receipts (348 строк)

Приёмки товара по заказам (накладные).

| Столбец | Тип | NOT NULL | Ключ | По умолчанию |
|---|---|---|---|---|
| receipt_id | INTEGER | да | PK |  |
| receipt_number | VARCHAR(20) | да |  |  |
| po_id | INTEGER | да | FK |  |
| warehouse_id | INTEGER | да | FK |  |
| received_by | INTEGER | да | FK |  |
| receipt_date | DATE | да |  | CURRENT_DATE |
| status | VARCHAR(20) | да |  | 'completed' |
| invoice_number | VARCHAR(30) | нет |  |  |
| note | VARCHAR(200) | нет |  |  |

### goods_receipt_items (817 строк)

Позиции приёмки: принято/повреждено, ячейка размещения.

| Столбец | Тип | NOT NULL | Ключ | По умолчанию |
|---|---|---|---|---|
| receipt_item_id | INTEGER | да | PK |  |
| receipt_id | INTEGER | да | FK |  |
| po_item_id | INTEGER | да | FK |  |
| product_id | INTEGER | да | FK |  |
| location_id | INTEGER | да | FK |  |
| quantity_received | INTEGER | да |  |  |
| quantity_damaged | INTEGER | да |  | 0 |
| unit_cost | NUMERIC(12,2) | да |  |  |

### stock_transfers (100 строк)

Перемещения между складами.

| Столбец | Тип | NOT NULL | Ключ | По умолчанию |
|---|---|---|---|---|
| transfer_id | INTEGER | да | PK |  |
| transfer_number | VARCHAR(20) | да |  |  |
| from_warehouse_id | INTEGER | да | FK |  |
| to_warehouse_id | INTEGER | да | FK |  |
| requested_by | INTEGER | да | FK |  |
| transfer_date | DATE | да |  | CURRENT_DATE |
| received_date | DATE | нет |  |  |
| status | VARCHAR(20) | да |  | 'in_transit' |
| note | VARCHAR(200) | нет |  |  |

### stock_transfer_items (246 строк)

Позиции перемещений (M:M перемещение-товар).

| Столбец | Тип | NOT NULL | Ключ | По умолчанию |
|---|---|---|---|---|
| transfer_item_id | INTEGER | да | PK |  |
| transfer_id | INTEGER | да | FK |  |
| product_id | INTEGER | да | FK |  |
| from_location_id | INTEGER | да | FK |  |
| to_location_id | INTEGER | да | FK |  |
| quantity | INTEGER | да |  |  |

### warehouse_stock (971 строк)

Текущие остатки: товар x ячейка (M:M товар-склад).

| Столбец | Тип | NOT NULL | Ключ | По умолчанию |
|---|---|---|---|---|
| stock_id | INTEGER | да | PK |  |
| warehouse_id | INTEGER | да | FK |  |
| location_id | INTEGER | да | FK |  |
| product_id | INTEGER | да | FK |  |
| quantity | INTEGER | да |  | 0 |
| last_movement_date | DATE | да |  | CURRENT_DATE |

### stock_movements (2277 строк)

Журнал всех движений (приход, отгрузка, перемещение, корректировка).

| Столбец | Тип | NOT NULL | Ключ | По умолчанию |
|---|---|---|---|---|
| movement_id | INTEGER | да | PK |  |
| product_id | INTEGER | да | FK |  |
| warehouse_id | INTEGER | да | FK |  |
| location_id | INTEGER | нет | FK |  |
| movement_type | VARCHAR(20) | да |  |  |
| quantity | INTEGER | да |  |  |
| movement_date | TIMESTAMP | да |  | CURRENT_TIMESTAMP |
| employee_id | INTEGER | нет | FK |  |
| reference_type | VARCHAR(20) | нет |  |  |
| reference_id | INTEGER | нет |  |  |
| note | VARCHAR(200) | нет |  |  |

### inventory_checks (219 строк)

Результаты инвентаризации (система vs факт).

| Столбец | Тип | NOT NULL | Ключ | По умолчанию |
|---|---|---|---|---|
| check_id | INTEGER | да | PK |  |
| warehouse_id | INTEGER | да | FK |  |
| location_id | INTEGER | да | FK |  |
| product_id | INTEGER | да | FK |  |
| checked_by | INTEGER | да | FK |  |
| check_date | DATE | да |  | CURRENT_DATE |
| system_qty | INTEGER | да |  |  |
| counted_qty | INTEGER | да |  |  |
| difference | INTEGER | да |  |  |
| status | VARCHAR(20) | да |  | 'matched' |
| note | VARCHAR(200) | нет |  |  |

## 6. Дополнительные объекты (03_constraints.sql)

Индексы (10), таблица `stock_alerts`, представления `v_stock_by_warehouse`, `v_low_stock`, `v_movements_signed`, триггер `trg_min_stock_alert` (PostgreSQL) - автоконтроль минимального остатка.

