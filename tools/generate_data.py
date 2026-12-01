#!/usr/bin/env python3
"""Генератор тестовых данных для Case 11 (Warehouse Management System).
Запуск: python3 tools/generate_data.py  ->  database/02_insert_data.sql
Детерминированный (seed=2611): повторный запуск даёт тот же результат.
Данные получаются симуляцией: поступления, отгрузки, перемещения и инвентаризации
обрабатываются в хронологическом порядке, поэтому остатки никогда не уходят в минус,
а сумма движений == остаток в warehouse_stock."""
import random, datetime as dt, os
random.seed(2611)
D = dt.date
START, END, TODAY = D(2025, 12, 1), D(2026, 11, 22), D(2026, 11, 24)
def rdate(a, b): return a + dt.timedelta(days=random.randint(0, (b - a).days))
def rtime(d): return dt.datetime(d.year, d.month, d.day, random.randint(8, 17), random.randint(0, 59), random.randint(0, 59))

# ---------------- справочники ----------------
WH = [("ALM","Central Warehouse Almaty","Almaty","Raiymbek Ave 200",52000,"2018-03-12"),
      ("AST","Astana Distribution Center","Astana","Kabanbay Batyr Ave 45",30000,"2019-06-01"),
      ("SHY","Shymkent Regional Warehouse","Shymkent","Tauke Khan Ave 118",18000,"2020-02-15"),
      ("KAR","Karaganda Regional Warehouse","Karaganda","Gogol St 74",14000,"2020-09-20"),
      ("AKT","Aktobe Regional Warehouse","Aktobe","Abulkhair Khan Ave 30",12000,"2021-04-05"),
      ("ATY","Atyrau Regional Warehouse","Atyrau","Satpayev St 12",11000,"2021-10-11"),
      ("PAV","Pavlodar Regional Warehouse","Pavlodar","Lomov St 91",10000,"2022-01-17"),
      ("SEM","Semey Regional Warehouse","Semey","Abay St 55",9000,"2022-05-23"),
      ("KOS","Kostanay Regional Warehouse","Kostanay","Baitursynov St 66",9500,"2022-08-30"),
      ("TRZ","Taraz Regional Warehouse","Taraz","Tole Bi St 40",8500,"2023-03-09")]
WH_W = [.30,.15,.10,.08,.08,.07,.07,.05,.05,.05]

# (name, country, city, slug, lead_time_days, p_late, payment_terms_days)
SUP = [("Shenzhen Global Electronics","China","Shenzhen","sge-trade",28,.35,45),
       ("Guangzhou TechSource","China","Guangzhou","gz-techsource",26,.35,45),
       ("Xiaomi Authorized Distributor KZ","Kazakhstan","Almaty","mi-distributor",5,.10,14),
       ("Seoul Tech Supply","South Korea","Seoul","seoultech",21,.20,30),
       ("Istanbul Elektronik A.S.","Turkey","Istanbul","istelektronik",12,.30,30),
       ("Berlin Haushalt GmbH","Germany","Berlin","berlin-haushalt",18,.12,60),
       ("Dubai Smart Trading FZE","UAE","Dubai","dubaismart",10,.28,30),
       ("Moscow Digital Opt","Russia","Moscow","msk-digital",9,.22,30),
       ("Almaty Computer Systems","Kazakhstan","Almaty","alcs",3,.05,14),
       ("Astana Telecom Supply","Kazakhstan","Astana","ast-telecom",4,.08,14),
       ("Hangzhou Smart Devices","China","Hangzhou","hz-smart",27,.38,45),
       ("Tianjin Audio Group","China","Tianjin","tj-audio",24,.33,45),
       ("Warsaw Home Tech","Poland","Warsaw","warsaw-hometech",16,.18,45),
       ("Milan Appliance S.p.A.","Italy","Milan","milan-appliance",20,.14,60),
       ("Tashkent IT Trade","Uzbekistan","Tashkent","tashkent-it",7,.25,21),
       ("Bishkek Electronics Opt","Kyrgyzstan","Bishkek","bishkek-opt",8,.27,21),
       ("Taiwan Peripherals Co","Taiwan","Taipei","tw-peripherals",22,.30,45),
       ("Tokyo Imaging Supply","Japan","Tokyo","tokyo-imaging",23,.16,60),
       ("Shymkent Logistic Trade","Kazakhstan","Shymkent","shy-logistic",4,.06,14),
       ("Karaganda Power Systems","Kazakhstan","Karaganda","kar-power",3,.07,14)]

ROOTS = ["Mobile & Computers","Home & Kitchen","AV & Gaming","Networking & Smart Devices","Accessories & Office"]
# (name, root_idx, prefix, price_lo, price_hi, w_lo, w_hi, supplier_pool, names)
SUBS = [
 ("Smartphones",0,"SPH",90000,650000,.15,.25,[1,2,3],["Samsung Galaxy A55 128GB","Samsung Galaxy S24 256GB","Xiaomi Redmi Note 13 Pro","Xiaomi 14T 256GB","Apple iPhone 15 128GB","Apple iPhone 14 128GB","Honor 200 Lite","Realme 12 Pro","Tecno Spark 20","Infinix Hot 40"]),
 ("Laptops",0,"LPT",250000,1200000,1.2,2.5,[4,8,9],["Lenovo IdeaPad 3 15","ASUS VivoBook 15","HP 255 G9","Acer Aspire 5","Apple MacBook Air M2","Dell Inspiron 3520","MSI Modern 14","Lenovo ThinkPad E14","HP Pavilion 15","ASUS TUF Gaming F15"]),
 ("Tablets",0,"TAB",80000,500000,.4,.7,[2,3,10],["Samsung Galaxy Tab A9","Apple iPad 10th Gen","Xiaomi Pad 6","Lenovo Tab M10","Huawei MatePad 11","Realme Pad 2","Honor Pad X8","Apple iPad Air 5","Samsung Galaxy Tab S9","Teclast T50"]),
 ("Home Appliances",1,"HAP",120000,450000,30,75,[6,14,19],["LG Washing Machine F2V3","Samsung Refrigerator RB34","Bosch Dishwasher SMS2","Indesit Washing Machine IWSC","Atlant Refrigerator XM-4","Beko Dryer DS7","Haier Washer HW60","Candy Washer CS4","Hotpoint Fridge HT4","Gorenje Freezer F492"]),
 ("Kitchen Appliances",1,"KIT",15000,180000,1.5,8,[6,14,11],["Philips Air Fryer HD9200","Tefal Multicooker RK8","Redmond Multicooker RMC-M4","Bosch Kettle TWK3","Braun Hand Blender MQ5","Delonghi Coffee Machine ECAM","Panasonic Microwave NN-ST","Moulinex Toaster LT2","Scarlett Mixer SC-HM","Xiaomi Smart Blender"]),
 ("Climate Control",1,"CLM",40000,350000,4,35,[14,15,7],["Midea Air Conditioner 12K","Ballu Heater BEC","Xiaomi Humidifier 4","Electrolux Air Conditioner 09","Zanussi Fan Heater ZFH","Samsung Air Conditioner AR12","Gree Air Conditioner 18K","Polaris Fan PSF","Philips Air Purifier AC1","Dyson Pure Cool TP04"]),
 ("TV & Displays",2,"TVD",120000,900000,6,25,[2,4,12],["Samsung QLED 55 Q60C","LG OLED 55 C3","Sony Bravia 50 X75K","Xiaomi TV A2 43","Hisense 55 A6K","TCL 50 P635","Philips 43 PUS7","Haier 32 Smart TV","Samsung Crystal 65 CU7100","LG UHD 43 UR78"]),
 ("Audio",2,"AUD",10000,250000,.1,1.5,[12,13,7],["JBL Flip 6","Sony WH-CH520","Apple AirPods Pro 2","Samsung Galaxy Buds2","Xiaomi Redmi Buds 5","Sony SRS-XB13","JBL Tune 510BT","Harman Kardon Onyx 7","Marshall Emberton II","Anker Soundcore Q30"]),
 ("Gaming",2,"GAM",25000,400000,.1,4,[8,17,5],["Sony PlayStation 5 Slim","Microsoft Xbox Series S","Nintendo Switch OLED","Logitech G102 Mouse","Razer BlackWidow Keyboard","HyperX Cloud II Headset","Sony DualSense Controller","Xbox Wireless Controller","SteelSeries Arctis 5","ASUS ROG 24 Gaming Monitor"]),
 ("Networking",3,"NET",8000,90000,.2,1,[11,16,10],["TP-Link Archer C6 Router","Keenetic Giga KN-1011","Mikrotik hAP ax2","D-Link DIR-615","TP-Link TL-SG108 Switch","Ubiquiti UniFi AP","Huawei 4G Router B311","Tenda AC10","Zyxel NBG6","Asus RT-AX55"]),
 ("Smart Home",3,"SMH",6000,80000,.1,4,[3,11,18],["Xiaomi Smart Plug","Yeelight LED Bulb","Aqara Door Sensor","Xiaomi Mi Camera 2K","TP-Link Tapo C200","Sonoff Smart Switch","Xiaomi Robot Vacuum S10","Roborock Q7","Yandex Station Mini","Aqara Hub M2"]),
 ("Wearables",3,"WRB",15000,180000,.05,.2,[3,2,10],["Apple Watch SE 2","Samsung Galaxy Watch6","Xiaomi Smart Band 8","Huawei Watch Fit 3","Amazfit GTS 4","Garmin Forerunner 55","Honor Band 9","Realme Watch 3","Fitbit Charge 6","Apple Watch Series 9"]),
 ("Computer Accessories",4,"ACC",2000,60000,.05,.8,[9,17,1],["Logitech MX Master 3S","Logitech K380 Keyboard","SanDisk Ultra 128GB USB","Kingston A400 SSD 480GB","Samsung T7 Portable SSD","WD Elements 2TB HDD","A4Tech Mouse OP-620","Defender Webcam C-110","Hama Laptop Bag 15.6","Xiaomi Laptop Backpack"]),
 ("Printers & Office",4,"PRN",40000,300000,3,15,[18,9,8],["HP LaserJet M111w","Canon PIXMA G3411","Epson L3250","Brother HL-L2340DW","Xerox B210","Canon i-SENSYS MF3010","HP Cartridge 305 Black","Epson Ink 103 Black","Kyocera ECOSYS P2040dn","Pantum P2500W"]),
 ("Power & Cables",4,"PWR",1500,45000,.05,2.5,[20,13,1],["Anker PowerCore 20000","Xiaomi Power Bank 3 20000mAh","Baseus 65W Charger","Apple 20W USB-C Charger","Ugreen USB-C Cable 1m","Vention HDMI Cable 2m","APC Back-UPS 650VA","Ippon Back Power 600","Samsung 25W Charger","Pilot S Surge Protector 5m"]),
]
FIRST = "Aibek Nurlan Dana Aliya Yerlan Madina Serik Aigerim Timur Zhanna Arman Saltanat Bauyrzhan Gulnara Daulet Assel Kairat Dinara Marat Zarina Ruslan Karina Sanzhar Olga Dmitry Elena Andrey Natalya Sergey Irina".split()
LAST = "Nurlanov Akhmetov Sadykov Kasymov Omarov Zhaksybekov Abenov Tulegenov Ismailov Bekov Petrov Ivanov Smirnov Kim Orlov Sultanov Mukhametov Dauletov Rakhimov Yusupov Kuanyshev Baimukhanov Seitov Zhumabayev Alimov".split()
used_phone, used_name = set(), set()
def phone():
    while True:
        p = f"+7 7{random.randint(0,9)}{random.randint(0,9)} {random.randint(100,999)} {random.randint(10,99)} {random.randint(10,99)}"
        if p not in used_phone: used_phone.add(p); return p
def person():
    while True:
        n = f"{random.choice(FIRST)} {random.choice(LAST)}"
        if n not in used_name: used_name.add(n); return n

# ---------------- таблицы-справочники ----------------
warehouses = [(i+1, w[0], w[1], w[2], f"{w[3]}, {w[2]}", w[4], "active", w[5]) for i, w in enumerate(WH)]
locations, loc_by_wh = [], {}
lid = 0
for wi, w in enumerate(WH):
    for zi, (zone, ltype, cap) in enumerate([("A","shelf",250),("B","pallet",400),("C","bin",600),("D","shelf",250)]):
        for rack in (1, 2, 3):
            lid += 1
            locations.append((lid, wi+1, f"{w[0]}-{zone}-{zi+1:02d}-{rack:02d}", zone, zi+1, rack, ltype, cap, True))
            loc_by_wh.setdefault(wi+1, []).append(lid)
employees, emp_by = [], {}
POS = ["Warehouse Manager","Storekeeper","Storekeeper","Inventory Specialist","Procurement Manager","Logistics Coordinator"]
eid = 0
for wi, w in enumerate(WH):
    for k, pos_ in enumerate(POS):
        eid += 1
        nm = person()
        status = "active"
        if pos_ == "Warehouse Manager" and wi in (3, 7, 8): status = "on_leave"
        if pos_ == "Storekeeper" and k == 2 and wi in (4, 9): status = "dismissed"
        employees.append((eid, nm, pos_, wi+1, phone(), f"{nm.split()[0].lower()}.{nm.split()[1].lower()}@techmarket.kz", rdate(D(2019,1,1), D(2025,9,30)).isoformat(), status))
        if status == "active": emp_by.setdefault((wi+1, pos_), []).append(eid)
categories = [(i+1, r, None, f"{r} - top level group") for i, r in enumerate(ROOTS)]
for i, s in enumerate(SUBS): categories.append((6+i, s[0], s[1]+1, f"{s[0]} - consumer electronics group"))
suppliers = []
for i, s in enumerate(SUP):
    nm = person()
    suppliers.append((i+1, s[0], nm, phone(), f"sales@{s[3]}.com", s[1], s[2], s[4], s[6], True, rdate(D(2017,1,1), D(2024,12,31)).isoformat()))
LEAD = {i+1: s[4] for i, s in enumerate(SUP)}; PLATE = {i+1: s[5] for i, s in enumerate(SUP)}

products, prod = [], {}
pid = 0
for ci, s in enumerate(SUBS):
    for k, name in enumerate(s[8]):
        pid += 1
        cost = round(s[3] * (s[4]/s[3]) ** random.random() / 100) * 100
        price = round(cost * random.uniform(1.12, 1.32) / 100) * 100
        tier = 120 if cost < 20000 else 60 if cost < 100000 else 35 if cost < 400000 else 15
        mn = random.randint(tier//2, tier)
        sup = s[7][k % 3]
        products.append((pid, f"{s[2]}-{k+1:04d}", name, 6+ci, sup, "pcs", float(cost), float(price), mn,
               round(random.uniform(s[5], s[6]), 2), True, rdate(D(2024,1,1), D(2025,10,31)).isoformat()))
        prod[pid] = dict(id=pid, sup=sup, cost=cost, pop=random.lognormvariate(0, 1.0), dead=False, cat=6+ci)
dead_ids = random.sample(list(prod), 22)
for d in dead_ids: prod[d]["dead"] = True
by_sup = {}
for p in prod.values(): by_sup.setdefault(p["sup"], []).append(p["id"])
assert len(by_sup) == 20

# ---------------- закупки ----------------
N_PO = 400
po_dates = sorted(rdate(START, D(2026,11,18)) for _ in range(N_PO))
forced = {i*2: dead_ids[i] for i in range(22)}
sup_w = {s: random.uniform(.6, 1.8) for s in range(1, 21)}
procurement = {w: emp_by[(w, "Procurement Manager")][0] for w in range(1, 11)}
pos, po_items = [], []
for i, od in enumerate(po_dates):
    if i in forced:
        dp = forced[i]; sup = prod[dp]["sup"]
    else:
        dp = None; sup = random.choices(range(1, 21), weights=[sup_w[s] for s in range(1, 21)])[0]
    pool = [p for p in by_sup[sup] if not (prod[p]["dead"] and od >= D(2026,5,1))]
    items = random.sample(pool, min(len(pool), random.randint(1, 4)))
    if dp and dp not in items: items[0] = dp
    wh = random.choices(range(1, 11), weights=WH_W)[0]
    exp = od + dt.timedelta(days=LEAD[sup] + random.randint(0, 3))
    delay = random.randint(1, 12) if random.random() < PLATE[sup] else random.randint(-2, 1)
    rdt = max(od + dt.timedelta(days=2), exp + dt.timedelta(days=delay))
    r = random.random()
    if od > D(2026,11,10): status = "draft" if random.random() < .3 else "sent"
    elif dp: status = "received"
    elif r < .05: status = "cancelled"
    elif r < .12 and len(items) >= 2: status = "partially_received"
    elif r < .15 and od < D(2026,10,20): status = "sent"
    else: status = "received"
    if status in ("received", "partially_received") and rdt > END: status = "sent"
    lines = []
    for p in items:
        c = prod[p]["cost"]
        q = random.randint(100,400) if c < 20000 else random.randint(40,200) if c < 100000 else random.randint(15,80) if c < 400000 else random.randint(5,30)
        lines.append((p, q, round(c * random.uniform(.95, 1.05) / 10) * 10))
    pos.append(dict(id=i+1, sup=sup, wh=wh, by=procurement[wh], od=od, exp=exp, status=status, rdt=rdt, lines=lines))
po_item_id = 0
for po in pos:
    po["total"] = sum(q * pr for _, q, pr in po["lines"])
    po["item_ids"] = []
    for p, q, pr in po["lines"]:
        po_item_id += 1; po["item_ids"].append(po_item_id)
        po_items.append((po_item_id, po["id"], p, q, float(pr)))
notes_po = {"cancelled": "Cancelled by procurement", "draft": "Draft - awaiting approval"}
purchase_orders = [(po["id"], f"PO-{po['id']:05d}", po["sup"], po["wh"], po["by"], po["od"].isoformat(), po["exp"].isoformat(),
                    po["status"], float(po["total"]), notes_po.get(po["status"])) for po in pos]

# ---------------- события ----------------
events = []
seq = 0
def add(dtm, kind, payload):
    global seq; seq += 1; events.append((dtm, seq, kind, payload))
receipts, receipt_items = [], []
rid = 0; ri = 0
rec_list = []
for po in pos:
    if po["status"] not in ("received", "partially_received"): continue
    idx = list(range(len(po["lines"])))
    if po["status"] == "partially_received":
        idx = random.sample(idx, random.randint(1, len(idx) - 1))
    items, short, dmg = [], False, False
    for j in idx:
        p, q, pr = po["lines"][j]
        if po["status"] == "partially_received": rq = max(2, int(q * random.uniform(.4, .8)))
        elif random.random() < .05: rq = max(2, int(q * random.uniform(.85, .97))); short = True
        else: rq = q
        dm = max(1, int(rq * random.uniform(.01, .05))) if random.random() < .08 else 0
        if dm: dmg = True
        items.append(dict(poi=po["item_ids"][j], p=p, rq=rq, dm=dm, pr=pr, loc=random.choice(loc_by_wh[po["wh"]])))
    rec_list.append(dict(po=po, items=items, note="Short delivery" if short else ("Damaged goods reported" if dmg else None)))
rec_list.sort(key=lambda r: r["po"]["rdt"])
for r in rec_list:
    rid += 1; r["id"] = rid
    r["emp"] = random.choice(emp_by[(r["po"]["wh"], "Storekeeper")])
    receipts.append((rid, f"GR-{rid:05d}", r["po"]["id"], r["po"]["wh"], r["emp"], r["po"]["rdt"].isoformat(),
                     "completed" if r["po"]["status"] == "received" else "partial", f"INV-{random.randint(100000,999999)}", r["note"]))
    for it in r["items"]:
        ri += 1
        receipt_items.append((ri, rid, it["poi"], it["p"], it["loc"], it["rq"], it["dm"], float(it["pr"])))
    add(rtime(r["po"]["rdt"]), "receipt", r)
for _ in range(1000): add(rtime(rdate(START + dt.timedelta(days=8), END)), "issue", None)
for _ in range(105): add(rtime(rdate(START + dt.timedelta(days=12), D(2026,11,21))), "ship", None)
for _ in range(10): add(rtime(rdate(D(2026,11,20), D(2026,11,23))), "ship", None)  # свежие отгрузки -> in_transit
for _ in range(220): add(rtime(rdate(START + dt.timedelta(days=15), END)), "check", None)
events.sort(key=lambda e: (e[0], e[1]))

# ---------------- симуляция ----------------
stock = {}; movements = []; transfers = []; transfer_items = []; checks = []
def mov(dtm, p, wh, loc, mtype, qty, emp, rtype, rid_, note=None):
    movements.append((len(movements)+1, p, wh, loc, mtype, qty, dtm.strftime("%Y-%m-%d %H:%M:%S"), emp, rtype, rid_, note))
def addstock(wh, loc, p, q, d):
    row = stock.setdefault((wh, loc, p), [0, d]); row[0] += q; row[1] = d
def pick_rows(wh, minq, nodead=True):
    return [(k, v) for k, v in stock.items() if k[0] == wh and v[0] >= minq and not (nodead and prod[k[2]]["dead"])]
arrivals = []
def flush_arrivals(upto):
    global arrivals
    arrivals.sort(key=lambda a: a[0])
    while arrivals and arrivals[0][0] <= upto:
        adt, tid, dst, titems = arrivals.pop(0)
        emp = random.choice(emp_by[(dst, "Storekeeper")])
        for p, loc, q in titems:
            addstock(dst, loc, p, q, adt.date()); mov(adt, p, dst, loc, "transfer_in", q, emp, "stock_transfer", tid)
for dtm, _, kind, pl in events:
    flush_arrivals(dtm)
    d = dtm.date()
    if kind == "receipt":
        po = pl["po"]
        for it in pl["items"]:
            acc = it["rq"] - it["dm"]
            if acc > 0:
                addstock(po["wh"], it["loc"], it["p"], acc, d)
                mov(dtm, it["p"], po["wh"], it["loc"], "receipt", acc, pl["emp"], "goods_receipt", pl["id"])
    elif kind == "issue":
        wh = random.choices(range(1, 11), weights=WH_W)[0]
        rows = pick_rows(wh, 3)
        if not rows: continue
        k, v = random.choices(rows, weights=[prod[k[2]]["pop"] for k, _ in rows])[0]
        q = max(1, int(min(v[0], 150) * random.betavariate(1.3, 3)))
        v[0] -= q; v[1] = d
        mov(dtm, k[2], k[0], k[1], "issue", q, random.choice(emp_by[(wh, "Storekeeper")]), "dispatch", None, "Dispatch to retail")
    elif kind == "ship":
        src = 1 if random.random() < .65 else random.randint(2, 10)
        dst = random.choice([w for w in range(1, 11) if w != src])
        cancelled = random.random() < .03
        rows = pick_rows(src, 20); random.shuffle(rows)
        want = random.randint(1, 4)
        chosen, seen = [], set()
        for k, v in rows:
            if k[2] in seen: continue
            seen.add(k[2]); chosen.append((k, v))
            if len(chosen) == want: break
        if not chosen: continue
        tid = len(transfers) + 1
        arr = d + dt.timedelta(days=random.randint(3, 6) if d >= D(2026,11,20) else random.randint(1, 5))
        done = arr <= D(2026,11,23)
        status = "cancelled" if cancelled else ("completed" if done else "in_transit")
        emp = random.choice(emp_by[(src, "Logistics Coordinator")])
        transfers.append((tid, f"TR-{tid:05d}", src, dst, emp, d.isoformat(), arr.isoformat() if status == "completed" else None, status,
                          "Cancelled before shipping" if cancelled else None))
        titems = []
        for k, v in chosen:
            q = random.randint(5, max(5, min(80, v[0] // 2)))
            to_loc = random.choice(loc_by_wh[dst])
            transfer_items.append((len(transfer_items)+1, tid, k[2], k[1], to_loc, q))
            if not cancelled:
                v[0] -= q; v[1] = d
                mov(dtm, k[2], src, k[1], "transfer_out", q, emp, "stock_transfer", tid)
                titems.append((k[2], to_loc, q))
        if status == "completed":
            arrivals.append((rtime(arr), tid, dst, titems))
    elif kind == "check":
        wh = random.choices(range(1, 11), weights=WH_W)[0]
        rows = [(k, v) for k, v in stock.items() if k[0] == wh]
        if not rows: continue
        k, v = random.choice(rows)
        r = random.random()
        if r < .78 or prod[k[2]]["dead"]: delta = 0
        elif r < .95: delta = random.choice([-1, 1]) * random.randint(1, 3)
        else: delta = random.choice([-1, 1]) * random.randint(4, 12)
        sysq = v[0]; cnt = max(0, sysq + delta); diff = cnt - sysq
        cid = len(checks) + 1
        emp = random.choice(emp_by[(wh, "Inventory Specialist")])
        checks.append((cid, wh, k[1], k[2], emp, d.isoformat(), sysq, cnt, diff, "adjusted" if diff else "matched",
                       "Counting discrepancy - stock adjusted" if diff else None))
        if diff:
            v[0] = cnt; v[1] = d
            mov(dtm, k[2], wh, k[1], "adjustment_in" if diff > 0 else "adjustment_out", abs(diff), emp, "inventory_check", cid)
flush_arrivals(dt.datetime(2027, 1, 1))
movements.sort(key=lambda m: (m[6], m[0]))
movements = [(i+1,) + m[1:] for i, m in enumerate(movements)]
stock_rows = [(i+1, k[0], k[1], k[2], v[0], v[1].isoformat()) for i, (k, v) in enumerate(sorted(stock.items()))]

# ---------------- вывод SQL ----------------
def lit(x):
    if x is None: return "NULL"
    if isinstance(x, bool): return "TRUE" if x else "FALSE"
    if isinstance(x, int): return str(x)
    if isinstance(x, float): return f"{x:.2f}"
    return "'" + str(x).replace("'", "''") + "'"
TABLES = [
 ("warehouses", "warehouse_id, code, name, city, address, capacity_m3, status, opened_date", warehouses),
 ("employees", "employee_id, full_name, position, warehouse_id, phone, email, hire_date, status", employees),
 ("categories", "category_id, category_name, parent_category_id, description", categories),
 ("suppliers", "supplier_id, supplier_name, contact_person, phone, email, country, city, lead_time_days, payment_terms_days, is_active, created_date", suppliers),
 ("products", "product_id, sku, product_name, category_id, supplier_id, unit, unit_cost, sale_price, min_stock_level, weight_kg, is_active, created_date", products),
 ("warehouse_locations", "location_id, warehouse_id, location_code, zone, aisle, rack, location_type, max_capacity_units, is_active", locations),
 ("purchase_orders", "po_id, po_number, supplier_id, warehouse_id, created_by, order_date, expected_date, status, total_amount, note", purchase_orders),
 ("purchase_order_items", "po_item_id, po_id, product_id, quantity_ordered, unit_price", po_items),
 ("goods_receipts", "receipt_id, receipt_number, po_id, warehouse_id, received_by, receipt_date, status, invoice_number, note", receipts),
 ("goods_receipt_items", "receipt_item_id, receipt_id, po_item_id, product_id, location_id, quantity_received, quantity_damaged, unit_cost", receipt_items),
 ("stock_transfers", "transfer_id, transfer_number, from_warehouse_id, to_warehouse_id, requested_by, transfer_date, received_date, status, note", transfers),
 ("stock_transfer_items", "transfer_item_id, transfer_id, product_id, from_location_id, to_location_id, quantity", transfer_items),
 ("warehouse_stock", "stock_id, warehouse_id, location_id, product_id, quantity, last_movement_date", stock_rows),
 ("stock_movements", "movement_id, product_id, warehouse_id, location_id, movement_type, quantity, movement_date, employee_id, reference_type, reference_id, note", movements),
 ("inventory_checks", "check_id, warehouse_id, location_id, product_id, checked_by, check_date, system_qty, counted_qty, difference, status, note", checks),
]
PK = {"warehouses":"warehouse_id","employees":"employee_id","categories":"category_id","suppliers":"supplier_id","products":"product_id",
      "warehouse_locations":"location_id","purchase_orders":"po_id","purchase_order_items":"po_item_id","goods_receipts":"receipt_id",
      "goods_receipt_items":"receipt_item_id","stock_transfers":"transfer_id","stock_transfer_items":"transfer_item_id",
      "warehouse_stock":"stock_id","stock_movements":"movement_id","inventory_checks":"check_id"}
out = ["-- =====================================================",
       "-- Case 11: Warehouse Management System - тестовые данные (DML)",
       "-- Порядок загрузки учитывает внешние ключи. Запускать ПОСЛЕ 01_create_tables.sql.",
       "-- Файл сгенерирован tools/generate_data.py (seed=2611), вручную не править.",
       "-- ====================================================="]
for t, cols, rows in TABLES:
    out.append(f"\n-- {t}: {len(rows)} строк")
    for i in range(0, len(rows), 100):
        chunk = rows[i:i+100]
        out.append(f"INSERT INTO {t} ({cols}) VALUES")
        out.append(",\n".join("(" + ", ".join(lit(x) for x in r) + ")" for r in chunk) + ";")
out.append("\n-- [PG-ONLY] синхронизация последовательностей IDENTITY после вставки явных id")
for t, pk in PK.items():
    out.append(f"SELECT setval(pg_get_serial_sequence('{t}', '{pk}'), (SELECT MAX({pk}) FROM {t}));")
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "database", "02_insert_data.sql"), "w", encoding="utf-8").write("\n".join(out) + "\n")
for t, _, rows in TABLES: print(f"{t:24s}{len(rows):6d}")
