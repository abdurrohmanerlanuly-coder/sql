#!/usr/bin/env python3
"""Строит docs/erd.png, docs/database_documentation.md, docs/final_report.pdf,
results/analysis_summary.md, presentation/final_presentation.pdf.
Все цифры берутся из БД после прогона tools/run_tests.py (/tmp/wms_test.db)."""
import sqlite3, re, os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.pdfgen import canvas

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
P = lambda *a: os.path.join(ROOT, *a)
DB = "/tmp/wms_test.db"
con = sqlite3.connect(DB)
one = lambda s: con.execute(s).fetchone()[0]
rows = lambda s: con.execute(s).fetchall()
pdfmetrics.registerFont(TTFont("DJ", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DJB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
fmt = lambda x: f"{x:,.0f}".replace(",", " ")
mln = lambda x: f"{x/1e6:,.1f} млн".replace(",", " ")

# ================= метрики =================
M = {}
M["capital"] = one("SELECT SUM(stock_value) FROM v_stock_by_warehouse")
M["units"] = one("SELECT SUM(quantity) FROM warehouse_stock")
wh = rows("""SELECT w.name, SUM(v.stock_value), ROUND(100.0*SUM(v.stock_value)/(SELECT SUM(stock_value) FROM v_stock_by_warehouse),1)
             FROM v_stock_by_warehouse v JOIN warehouses w ON w.warehouse_id=v.warehouse_id GROUP BY w.name ORDER BY 2 DESC""")
M["wh1"], M["wh2"] = wh[0], wh[1]; M["top2_share"] = wh[0][2] + wh[1][2]
cat = rows("""SELECT c.category_name, SUM(v.stock_value) FROM v_stock_by_warehouse v JOIN products p ON p.product_id=v.product_id
              JOIN categories c ON c.category_id=p.category_id GROUP BY 1 ORDER BY 2 DESC""")
M["cat1"], M["cat2"] = cat[0], cat[1]
M["top10_share"] = round(100 * one("SELECT SUM(x) FROM (SELECT SUM(stock_value) x FROM v_stock_by_warehouse GROUP BY product_id ORDER BY 1 DESC LIMIT 10)") / M["capital"], 1)
M["n_products"] = one("SELECT COUNT(*) FROM products")
dead = rows("""SELECT ws.product_id, SUM(ws.quantity*p.unit_cost) FROM warehouse_stock ws JOIN products p ON p.product_id=ws.product_id
               GROUP BY ws.product_id HAVING MAX(ws.last_movement_date)<'2026-08-26' AND SUM(ws.quantity)>0""")
M["dead_n"], M["dead_cap"] = len(dead), sum(r[1] for r in dead); M["dead_pct"] = round(100 * M["dead_cap"] / M["capital"], 1)
M["pos_total"] = one("SELECT COUNT(*) FROM v_stock_by_warehouse")
M["below_n"] = one("SELECT COUNT(*) FROM v_low_stock"); M["below_pct"] = round(100 * M["below_n"] / M["pos_total"], 1)
M["below_wh"] = rows("SELECT warehouse_name, COUNT(*) c FROM v_low_stock GROUP BY 1 ORDER BY c DESC")[0]
M["over_n"], M["over_cap"] = rows("SELECT COUNT(*), SUM(stock_value) FROM v_stock_by_warehouse WHERE total_qty > min_stock_level*5")[0]
M["over_pct"] = round(100 * M["over_cap"] / M["capital"], 1)
M["rcpt"] = one("SELECT COUNT(*) FROM goods_receipts")
M["late"] = one("SELECT COUNT(*) FROM goods_receipts gr JOIN purchase_orders po ON po.po_id=gr.po_id WHERE gr.receipt_date > po.expected_date")
M["ontime_pct"] = round(100 * (M["rcpt"] - M["late"]) / M["rcpt"], 1)
q66 = open(P("queries", "06_business_analysis.sql"), encoding="utf-8").read()
q66 = q66.split("-- Q6.6")[1].split("-- Q6.7")[0].split("\n", 1)[1]
sup = rows(q66)  # place, name, country, receipts, on_time, damage, purchased, score
M["sup_best"], M["sup_worst"], M["sup_n"] = sup[0], sup[-1], len(sup)
M["dmg_units"], M["dmg_cost"] = rows("SELECT SUM(quantity_damaged), SUM(quantity_damaged*unit_cost) FROM goods_receipt_items")[0]
M["dmg_pct"] = round(100 * M["dmg_units"] / one("SELECT SUM(quantity_received) FROM goods_receipt_items"), 2)
M["dmg_top"] = rows("""SELECT s.supplier_name, SUM(gri.quantity_damaged*gri.unit_cost) c FROM goods_receipt_items gri JOIN goods_receipts gr ON gr.receipt_id=gri.receipt_id
                       JOIN purchase_orders po ON po.po_id=gr.po_id JOIN suppliers s ON s.supplier_id=po.supplier_id GROUP BY 1 ORDER BY c DESC""")[0]
M["overdue_n"], M["overdue_amt"] = rows("SELECT COUNT(*), SUM(total_amount) FROM purchase_orders WHERE status IN ('sent','partially_received') AND expected_date < '2026-11-24'")[0]
M["checks"] = one("SELECT COUNT(*) FROM inventory_checks")
M["exact"] = one("SELECT COUNT(*) FROM inventory_checks WHERE difference=0"); M["acc_pct"] = round(100 * M["exact"] / M["checks"], 1)
M["major"] = one("SELECT COUNT(*) FROM inventory_checks WHERE ABS(difference)>=4")
M["acc_worst"] = rows("""SELECT w.name, ROUND(100.0*SUM(CASE WHEN ic.difference=0 THEN 1 ELSE 0 END)/COUNT(*),1) a FROM inventory_checks ic JOIN warehouses w ON w.warehouse_id=ic.warehouse_id GROUP BY 1 HAVING COUNT(*)>=10 ORDER BY a""")[0]
M["tr_n"] = one("SELECT COUNT(*) FROM stock_transfers WHERE status<>'cancelled'")
M["tr_from_alm"] = round(100 * one("SELECT COUNT(*) FROM stock_transfers WHERE from_warehouse_id=1 AND status<>'cancelled'") / M["tr_n"])
M["transit_n"], M["transit_val"] = rows("""SELECT COUNT(DISTINCT st.transfer_id), COALESCE(SUM(sti.quantity*p.unit_cost),0) FROM stock_transfers st JOIN stock_transfer_items sti ON sti.transfer_id=st.transfer_id
                                          JOIN products p ON p.product_id=sti.product_id WHERE st.status='in_transit'""")[0]
M["issued"] = one("SELECT SUM(quantity) FROM stock_movements WHERE movement_type='issue'")
M["fast"] = rows("SELECT p.product_name, SUM(sm.quantity) u FROM stock_movements sm JOIN products p ON p.product_id=sm.product_id WHERE sm.movement_type='issue' GROUP BY 1 ORDER BY u DESC")[0]
M["mov_n"] = one("SELECT COUNT(*) FROM stock_movements")
M["mismatch"] = rows("""SELECT COUNT(*) FROM (SELECT ws.quantity q, COALESCE((SELECT SUM(m.signed_qty) FROM v_movements_signed m WHERE m.location_id=ws.location_id AND m.product_id=ws.product_id),0) s FROM warehouse_stock ws) WHERE q<>s""")[0][0]

CONCL = [
 ("Капитализация склада", f"Товар на складах оценивается в {mln(M['capital'])} KZT по себестоимости ({fmt(M['units'])} единиц). Крупнейшая категория - {M['cat1'][0]} ({mln(M['cat1'][1])} KZT), затем {M['cat2'][0]}.",
  "Ввести ежемесячный контроль капитализации и лимиты капитала по категориям."),
 ("Концентрация на двух хабах", f"{M['wh1'][0]} и {M['wh2'][0]} держат {M['top2_share']:.1f}% капитала ({M['wh1'][2]}% и {M['wh2'][2]}%).",
  "Закрепить за центральным складом роль хаба и пополнять регионы по правилу min-max, а не разовыми заказами."),
 ("Парето: 10 SKU из 150", f"Топ-10 товаров содержат {M['top10_share']}% всего капитала.",
  "Для топ-10 SKU вести страховой запас и отдельный контроль; остальные - по стандартным нормам."),
 ("Deadstock (мёртвый запас)", f"{M['dead_n']} товаров без движения более 90 дней замораживают {mln(M['dead_cap'])} KZT ({M['dead_pct']}% капитала).",
  "Остановить закупки по этим SKU, запустить распродажу/возврат поставщику, ежеквартально пересматривать список."),
 ("Избыточные запасы", f"{M['over_n']} позиций (склад x товар) превышают 5 минимальных остатков и держат {mln(M['over_cap'])} KZT ({M['over_pct']}%).",
  "Перераспределить излишки перемещениями со складов-доноров на склады с дефицитом."),
 ("Дефицит", f"{M['below_n']} из {M['pos_total']} позиций ({M['below_pct']}%) ниже минимального остатка; больше всего - {M['below_wh'][0]} ({M['below_wh'][1]}).",
  "Использовать представление v_low_stock как ежедневный лист пополнения с рекомендуемым объёмом дозаказа."),
 ("Своевременность поставщиков", f"Только {M['ontime_pct']}% приёмок пришли в срок ({M['late']} из {M['rcpt']} опоздали). Лидер рейтинга - {M['sup_best'][1]} (балл {M['sup_best'][7]}), аутсайдер - {M['sup_worst'][1]} (балл {M['sup_worst'][7]}).",
  "Внести штрафы за срыв сроков в контракты; перераспределить объёмы в пользу поставщиков из верхней части рейтинга."),
 ("Брак при приёмке", f"Повреждено {fmt(M['dmg_units'])} ед. ({M['dmg_pct']}% принятого), потери {mln(M['dmg_cost'])} KZT; больше всего у {M['dmg_top'][0]} ({mln(M['dmg_top'][1])} KZT).",
  "Ввести обязательный акт расхождений при приёмке и претензионную работу с поставщиками."),
 ("Незакрытые заказы", f"{M['overdue_n']} заказов поставщикам просрочены и не закрыты (на {mln(M['overdue_amt'])} KZT), часть - с января 2026.",
  "Закрыть или отменить зависшие заказы, чтобы очистить плановые обязательства и не искажать закупочный план."),
 ("Точность учёта", f"По результатам {M['checks']} инвентаризаций {M['acc_pct']}% пересчётов без расхождений, крупных расхождений (4+ шт.) - {M['major']}. Слабее всего: {M['acc_worst'][0]} ({M['acc_worst'][1]}%). Контрольная сверка журнала и остатков: расхождений {M['mismatch']}.",
  "Усилить циклическую инвентаризацию на проблемном складе и автоматизировать корректировки через журнал движений."),
]

# ================= analysis_summary.md =================
md = ["# Итоговая аналитическая записка (Case 11 - Warehouse Management System)\n",
      "Источник: SQL-запросы `queries/06_business_analysis.sql` и `05_case_update_delete.sql`, дата анализа 2026-11-24.",
      "Все цифры пересчитываются скриптом `tools/build_docs.py` из базы после прогона всех скриптов.\n",
      "| # | Вывод | Факты | Рекомендация |", "|---|---|---|---|"]
for i, (t, f, r) in enumerate(CONCL, 1): md.append(f"| {i} | **{t}** | {f} | {r} |")
open(P("results", "analysis_summary.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")

# ================= схема / ERD =================
schema = sqlite3.connect(":memory:")
ddl = open(P("database", "01_create_tables.sql"), encoding="utf-8").read()
ddl = ddl.replace("INTEGER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY", "INTEGER PRIMARY KEY AUTOINCREMENT")
ddl = re.sub(r"DROP TABLE IF EXISTS \w+ CASCADE;", "", ddl)
schema.executescript(ddl)
TABLES = [r[0] for r in schema.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
info, fks = {}, []
for t in TABLES:
    info[t] = schema.execute(f"PRAGMA table_info({t})").fetchall()
    for fk in schema.execute(f"PRAGMA foreign_key_list({t})").fetchall():
        fks.append((t, fk[3], fk[2], fk[4]))
fkcols = {(t, c) for t, c, _, _ in fks}

POS = {"categories": (0, 0), "products": (1, 0), "suppliers": (2, 0), "purchase_orders": (3, 0), "purchase_order_items": (4, 0),
       "warehouse_stock": (0, 1), "warehouse_locations": (1, 1), "warehouses": (2, 1), "employees": (3, 1), "goods_receipts": (4, 1),
       "stock_movements": (0, 2), "inventory_checks": (1, 2), "stock_transfers": (2, 2), "stock_transfer_items": (3, 2), "goods_receipt_items": (4, 2)}
W, GAPX, GAPY, RH = 3.9, 1.1, 1.0, 0.36
rowy = [0, 0, 0]
heights = {t: (len(info[t]) + 1) * RH for t in TABLES}
rowh = [max(heights[t] for t in TABLES if POS[t][1] == r) for r in range(3)]
ytop = {0: 0, 1: -(rowh[0] + GAPY), 2: -(rowh[0] + rowh[1] + 2 * GAPY)}
box = {t: (POS[t][0] * (W + GAPX), ytop[POS[t][1]]) for t in TABLES}
fig, ax = plt.subplots(figsize=(26, 19))
palette = plt.cm.tab20.colors
for i, (t, c, rt, rc) in enumerate(fks):
    (x1, y1), (x2, y2) = box[t], box[rt]
    ax.plot([x1 + W / 2, x2 + W / 2], [y1 - heights[t] / 2, y2 - heights[rt] / 2], color=palette[(i * 2) % 20], lw=1.2, alpha=.55, zorder=1)
for t in TABLES:
    x, y = box[t]; h = heights[t]
    ax.add_patch(FancyBboxPatch((x, y - h), W, h, boxstyle="round,pad=0.02", fc="white", ec="#1f3a5f", lw=1.6, zorder=2))
    ax.add_patch(FancyBboxPatch((x, y - RH), W, RH, boxstyle="round,pad=0.02", fc="#1f3a5f", ec="#1f3a5f", zorder=3))
    ax.text(x + W / 2, y - RH / 2, t, color="white", ha="center", va="center", fontsize=13, fontweight="bold", zorder=4)
    for j, col in enumerate(info[t]):
        cy = y - RH * (j + 1) - RH / 2
        tag = "PK" if col[5] else ("FK" if (t, col[1]) in fkcols else "")
        ax.text(x + 0.12, cy, tag, fontsize=10, fontweight="bold", color="#c0392b" if tag == "PK" else "#1e8449", va="center", zorder=4)
        ax.text(x + 0.55, cy, f"{col[1]}", fontsize=10.5, va="center", zorder=4)
        ax.text(x + W - 0.1, cy, col[2].split("(")[0].lower(), fontsize=9, color="#555", ha="right", va="center", zorder=4)
ax.set_xlim(-0.3, 5 * (W + GAPX)); ax.set_ylim(ytop[2] - rowh[2] - 0.8, 1.3)
ax.set_title("ERD: Warehouse Management System (Case 11) - 15 таблиц, линии = внешние ключи (FK -> PK)", fontsize=18, fontweight="bold")
ax.axis("off"); plt.tight_layout(); plt.savefig(P("docs", "erd.png"), dpi=85); plt.close()

# ================= database_documentation.md =================
PURPOSE = {
 "warehouses": "Склады сети: центральный (Алматы) и 9 региональных.", "warehouse_locations": "Ячейки хранения внутри склада (зона/проход/стеллаж).",
 "categories": "Дерево категорий товаров (5 групп верхнего уровня, 15 подкатегорий).", "suppliers": "Поставщики с условиями поставки и оплаты.",
 "products": "Каталог товаров, себестоимость, цена, минимальный остаток на складе.", "warehouse_stock": "Текущие остатки: товар x ячейка (M:M товар-склад).",
 "stock_movements": "Журнал всех движений (приход, отгрузка, перемещение, корректировка).", "purchase_orders": "Заказы поставщикам.",
 "purchase_order_items": "Позиции заказов (M:M заказ-товар).", "goods_receipts": "Приёмки товара по заказам (накладные).",
 "goods_receipt_items": "Позиции приёмки: принято/повреждено, ячейка размещения.", "stock_transfers": "Перемещения между складами.",
 "stock_transfer_items": "Позиции перемещений (M:M перемещение-товар).", "inventory_checks": "Результаты инвентаризации (система vs факт).",
 "employees": "Сотрудники складов (кладовщики, закупки, логистика, инвентаризация)."}
cnt = {t: one(f"SELECT COUNT(*) FROM {t}") for t in TABLES}
d = ["# Техническая документация БД: Warehouse Management System (Case 11)\n",
     "## 1. Бизнес-сценарий\n",
     "TechMarket Distribution - дистрибьютор электроники и бытовой техники в Казахстане. Центральный склад в Алматы принимает товар от 20 поставщиков, "
     "распределяет его по 9 региональным складам и отгружает в розницу. Проблемы бизнеса: замороженный капитал в неликвидах, дефицит одних позиций при избытке других, "
     "срывы сроков поставщиков, расхождения при инвентаризации.\n",
     "**Цели системы:** учёт приёмки, перемещений между складами, инвентаризации, автоконтроль минимального остатка и аналитика "
     "(капитализация, deadstock, рейтинг поставщиков).\n",
     "## 2. СУБД и запуск\n", "PostgreSQL 13+. Порядок: `01_create_tables.sql` -> `02_insert_data.sql` -> `03_constraints.sql` -> `queries/01..06`.\n",
     "## 3. Нормализация (3NF)\n",
     "- 1NF: все поля атомарны; повторяющиеся группы вынесены в позиции (`*_items`).\n"
     "- 2NF: у таблиц-связок (`purchase_order_items`, `stock_transfer_items`) атрибуты зависят от всего ключа; суррогатные PK + UNIQUE на естественную пару.\n"
     "- 3NF: транзитивных зависимостей нет (категория, поставщик, сотрудник хранятся ссылками). "
     "Осознанная денормализация: `warehouse_id` продублирован в `warehouse_stock`, `stock_movements`, `inventory_checks` для быстрых отчётов; "
     "согласованность гарантирует составной FK `(location_id, warehouse_id) -> warehouse_locations`.\n",
     "## 4. Связи\n", "| Дочерняя таблица | Столбец | Родительская таблица | Тип |", "|---|---|---|---|"]
for t, c, rt, rc in fks: d.append(f"| {t} | {c} | {rt}.{rc} | 1:M |")
d += ["\nM:M реализованы через junction-таблицы: `purchase_order_items` (заказ-товар), `stock_transfer_items` (перемещение-товар), "
      "`goods_receipt_items` (приёмка-товар), `warehouse_stock` (товар-ячейка/склад).\n", "## 5. Словарь таблиц\n"]
for t in TABLES:
    d.append(f"### {t} ({cnt[t]} строк)\n\n{PURPOSE[t]}\n")
    d.append("| Столбец | Тип | NOT NULL | Ключ | По умолчанию |\n|---|---|---|---|---|")
    for col in info[t]:
        key = "PK" if col[5] else ("FK" if (t, col[1]) in fkcols else "")
        d.append(f"| {col[1]} | {col[2]} | {'да' if col[3] or col[5] else 'нет'} | {key} | {col[4] if col[4] is not None else ''} |")
    d.append("")
d += ["## 6. Дополнительные объекты (03_constraints.sql)\n",
      "Индексы (10), таблица `stock_alerts`, представления `v_stock_by_warehouse`, `v_low_stock`, `v_movements_signed`, "
      "триггер `trg_min_stock_alert` (PostgreSQL) - автоконтроль минимального остатка.\n"]
open(P("docs", "database_documentation.md"), "w", encoding="utf-8").write("\n".join(d) + "\n")

# ================= final_report.pdf =================
sty = lambda n, **k: ParagraphStyle(n, **{"fontName": "DJ", "fontSize": k.pop("fs", 9.5), "leading": k.pop("ld", 13.5), **k})
H1, H2, B, SM = sty("h1", fs=16, ld=20, fontName="DJB", spaceAfter=8, textColor=colors.HexColor("#1f3a5f")), sty("h2", fs=12, ld=16, fontName="DJB", spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#1f3a5f")), sty("b"), sty("sm", fs=8, ld=10.5)
doc = SimpleDocTemplate(P("docs", "final_report.pdf"), pagesize=A4, leftMargin=18*mm, rightMargin=18*mm, topMargin=16*mm, bottomMargin=16*mm, title="Final Business Report - Case 11")
S = [Paragraph("Итоговый бизнес-отчёт: Warehouse Management System", H1),
     Paragraph("Case 11 - TechMarket Distribution. Дата анализа: 24.11.2026. Валюта: KZT, оценка по себестоимости.", B), Spacer(1, 6),
     Paragraph("1. Контекст и данные", H2),
     Paragraph(f"База содержит 15 таблиц, {fmt(sum(cnt.values()))} записей: 10 складов, 150 товаров, 20 поставщиков, {cnt['purchase_orders']} заказов поставщикам, "
               f"{cnt['goods_receipts']} приёмок, {M['tr_n']} перемещений, {fmt(M['mov_n'])} движений, {cnt['inventory_checks']} инвентаризаций. "
               f"Журнал движений полностью сходится с остатками (расхождений: {M['mismatch']}).", B),
     Paragraph("2. Ключевые показатели", H2)]
kp = [["Показатель", "Значение"],
      ["Капитализация склада", f"{mln(M['capital'])} KZT"], ["Единиц на складах", fmt(M['units'])],
      ["Deadstock (>90 дней без движения)", f"{M['dead_n']} SKU, {mln(M['dead_cap'])} KZT ({M['dead_pct']}%)"],
      ["Позиций ниже минимального остатка", f"{M['below_n']} из {M['pos_total']} ({M['below_pct']}%)"],
      ["Поставки в срок", f"{M['ontime_pct']}%"], ["Доля брака при приёмке", f"{M['dmg_pct']}% ({mln(M['dmg_cost'])} KZT)"],
      ["Точность инвентаризации", f"{M['acc_pct']}%"], ["Перемещений в пути", f"{M['transit_n']} ({mln(M['transit_val'])} KZT)"]]
t = Table([[Paragraph(str(c), SM) for c in r] for r in kp], colWidths=[75*mm, 95*mm])
t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3a5f")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                       ("GRID", (0, 0), (-1, -1), .4, colors.grey), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef2f7")])]))
for r in t._cellvalues[:1]:
    for p in r: p.style = ParagraphStyle("hd", parent=SM, textColor=colors.white, fontName="DJB")
S += [t, Paragraph("3. Десять бизнес-выводов и рекомендаций", H2)]
for i, (ti, f, r) in enumerate(CONCL, 1):
    S += [Paragraph(f"<b>{i}. {ti}.</b> {f}<br/><i>Рекомендация:</i> {r}", B), Spacer(1, 4)]
S += [Paragraph("4. Топ-5 поставщиков по рейтингу", H2)]
sr = [["Место", "Поставщик", "В срок, %", "Брак, %", "Балл"]] + [[str(s[0]), s[1], str(s[4]), str(s[5]), str(s[7])] for s in sup[:5]]
t2 = Table([[Paragraph(str(c), SM) for c in r] for r in sr], colWidths=[18*mm, 80*mm, 25*mm, 25*mm, 20*mm])
t2.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .4, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#d6e0ee"))]))
S += [t2, Spacer(1, 6), Paragraph("Методика рейтинга: балл = 0.7 x доля поставок в срок + 0.3 x (100 - 20 x доля брака, %). Подробности и SQL - в queries/06_business_analysis.sql (Q6.6).", SM)]
doc.build(S)

# ================= presentation =================
PW, PH = landscape(A4)
cv = canvas.Canvas(P("presentation", "final_presentation.pdf"), pagesize=(PW, PH)); cv.setTitle("Case 11 - Warehouse Management System")
NAVY = colors.HexColor("#1f3a5f"); ACC = colors.HexColor("#e67e22")
def slide(title, bullets=None, big=None, n=[0]):
    n[0] += 1
    cv.setFillColor(NAVY); cv.rect(0, PH - 24*mm, PW, 24*mm, fill=1, stroke=0)
    cv.setFillColor(colors.white); cv.setFont("DJB", 22); cv.drawString(15*mm, PH - 16*mm, title)
    cv.setFillColor(colors.grey); cv.setFont("DJ", 9); cv.drawRightString(PW - 12*mm, 8*mm, f"Case 11 - Warehouse Management System | {n[0]}")
    y = PH - 40*mm
    if big:
        for val, lab in big:
            pass
    return y
def draw_bullets(y, items, fs=15):
    for it in items:
        cv.setFillColor(ACC); cv.circle(17*mm, y + 1.5*mm, 1.3*mm, fill=1, stroke=0)
        cv.setFillColor(colors.black); cv.setFont("DJ", fs)
        words, line = it.split(), ""
        for w in words:
            if pdfmetrics.stringWidth(line + " " + w, "DJ", fs) > PW - 40*mm:
                cv.drawString(22*mm, y, line.strip()); y -= fs * 1.45; line = w
            else: line += " " + w
        cv.drawString(22*mm, y, line.strip()); y -= fs * 1.9
    return y
def cards(y, items):
    w = (PW - 30*mm - 10*mm * (len(items) - 1)) / len(items)
    for i, (v, l) in enumerate(items):
        x = 15*mm + i * (w + 10*mm)
        cv.setFillColor(colors.HexColor("#eef2f7")); cv.roundRect(x, y - 30*mm, w, 32*mm, 3*mm, fill=1, stroke=0)
        cv.setFillColor(NAVY); cv.setFont("DJB", 20); cv.drawCentredString(x + w / 2, y - 12*mm, v)
        cv.setFillColor(colors.black); cv.setFont("DJ", 10); cv.drawCentredString(x + w / 2, y - 22*mm, l)
    return y - 42*mm
# 1 титул
cv.setFillColor(NAVY); cv.rect(0, 0, PW, PH, fill=1, stroke=0)
cv.setFillColor(colors.white); cv.setFont("DJB", 34); cv.drawString(25*mm, PH / 2 + 15*mm, "Warehouse Management System")
cv.setFont("DJ", 18); cv.drawString(25*mm, PH / 2, "Case 11: проектирование БД и SQL-аналитика складской логистики")
cv.setFillColor(ACC); cv.setFont("DJ", 13); cv.drawString(25*mm, PH / 2 - 15*mm, "Дисциплина: SQL и управление базами данных | Итоговый экзамен | PostgreSQL")
cv.showPage()
y = slide("1. Бизнес-сценарий"); y = draw_bullets(y, ["TechMarket Distribution - дистрибьютор электроники: центральный склад (Алматы) + 9 региональных складов",
    "Процессы: приёмка товара, перемещения между складами, инвентаризация, контроль минимального остатка",
    "Проблемы: замороженный капитал, дефицит при избытке, срывы поставщиков, расхождения учёта",
    "Цель: БД + аналитика для решений по закупкам и распределению запасов"]); cv.showPage()
y = slide("2. Архитектура БД: 15 таблиц, 3NF"); y = draw_bullets(y, [
    "Справочники: warehouses, warehouse_locations, categories, suppliers, products, employees",
    "Закупки и приёмка: purchase_orders(+items), goods_receipts(+items)",
    "Движение: stock_transfers(+items), warehouse_stock, stock_movements, inventory_checks",
    "M:M через junction-таблицы; составной FK (location_id, warehouse_id) защищает от несогласованности",
    "Ограничения: PK/FK, NOT NULL, UNIQUE, DEFAULT, CHECK (qty >= 0, sale_price >= unit_cost, from <> to)"]); cv.showPage()
slide("3. ERD"); cv.drawImage(P("docs", "erd.png"), 12*mm, 10*mm, width=PW - 24*mm, height=PH - 38*mm, preserveAspectRatio=True, anchor="c"); cv.showPage()
y = slide("4. Данные и качество"); y = cards(y, [(str(cnt['products']), "товаров"), (str(cnt['purchase_orders']), "заказов"), (fmt(M['mov_n']), "движений"), (str(cnt['inventory_checks']), "инвентаризаций")])
y = draw_bullets(y, ["Данные получены хронологической симуляцией: остатки не уходят в минус", f"Контрольная сверка журнала движений и остатков: расхождений {M['mismatch']}", "Скрипт генерации воспроизводим (seed = 2611)"]); cv.showPage()
y = slide("5. SQL-модули проекта"); y = draw_bullets(y, ["Фильтрация: 10 запросов (WHERE, AND/OR/NOT, BETWEEN, IN, LIKE)", "Агрегаты: 5+; GROUP BY: 6; HAVING: 6 (всегда вместе с WHERE)",
    "JOIN: 11 запросов (INNER, LEFT, RIGHT, FULL через UNION, SELF; 3-5 таблиц)", "CASE: 6; UPDATE: 3; DELETE: 2; ALTER: 4; DROP: 1", "Представления v_low_stock, v_stock_by_warehouse + триггер автоконтроля минимума"]); cv.showPage()
y = slide("6. Капитал и deadstock"); y = cards(y, [(mln(M['capital']), "капитализация, KZT"), (f"{M['dead_n']} SKU", "deadstock >90 дней"), (f"{M['dead_pct']}%", "капитала заморожено"), (f"{M['top10_share']}%", "капитала в топ-10 SKU")])
y = draw_bullets(y, [f"{M['wh1'][0]} + {M['wh2'][0]} = {M['top2_share']:.1f}% капитала", f"Лидер по капиталу: {M['cat1'][0]} ({mln(M['cat1'][1])} KZT)", "Действие: остановить закупки неликвидов, распродажа или возврат поставщику"]); cv.showPage()
y = slide("7. Запасы: дефицит и избыток"); y = cards(y, [(f"{M['below_n']}", "позиций ниже минимума"), (f"{M['below_pct']}%", "доля дефицита"), (f"{M['over_n']}", "позиций с избытком (>5x min)"), (mln(M['over_cap']), "капитал в избытках")])
y = draw_bullets(y, [f"Больше всего дефицита: {M['below_wh'][0]} ({M['below_wh'][1]} позиций)", "Решение: перемещения со складов-доноров + дозаказ по v_low_stock (suggested_reorder_qty)"]); cv.showPage()
y = slide("8. Рейтинг поставщиков"); y = cards(y, [(f"{M['ontime_pct']}%", "поставок в срок"), (f"{M['dmg_pct']}%", "брак при приёмке"), (mln(M['dmg_cost']), "потери от брака, KZT")])
y = draw_bullets(y, [f"Лидер: {M['sup_best'][1]} - балл {M['sup_best'][7]}", f"Аутсайдер: {M['sup_worst'][1]} - балл {M['sup_worst'][7]}", "Балл = 0.7 x своевременность + 0.3 x качество; RANK() OVER (ORDER BY score DESC)"]); cv.showPage()
y = slide("9. Десять рекомендаций руководству")
for i, (ti, f, r) in enumerate(CONCL, 1):
    cv.setFillColor(colors.black); cv.setFont("DJB", 10.5); cv.drawString(15*mm, y, f"{i}. {ti}")
    cv.setFont("DJ", 9.5); txt = r
    while pdfmetrics.stringWidth(txt, "DJ", 9.5) > PW - 95*mm: txt = txt[:-4] + "..."
    cv.drawString(75*mm, y, txt); y -= 14.5
cv.showPage()
y = slide("10. Защита: что показать"); y = draw_bullets(y, ["ERD: PK/FK и связи 1:M, M:M", "3 сложных JOIN: Q4.2 (4 табл.), Q4.9 (5 табл.), Q6.6 (CTE + RANK)",
    "WHERE vs HAVING: Q3.8 / Q3.9 (WHERE отсекает строки, HAVING - группы)", "Быстрая правка кода: порог deadstock (90 -> 60 дней), порог избытка, веса рейтинга"]); cv.showPage()
cv.save()
print("OK", {k: (v if not isinstance(v, float) else round(v, 1)) for k, v in M.items() if k in ("capital", "dead_n", "below_n", "ontime_pct")})
