"""Markaziy bankdan oltin quyma narxlari va dollar kursini olib, prices.json ga yozadi."""
import json, re, urllib.request, datetime, os, html

UA = {"User-Agent": "Mozilla/5.0 (byudjet-app price bot)"}
OUT = "prices.json"

def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "ignore")

old = {}
if os.path.exists(OUT):
    try:
        old = json.load(open(OUT, encoding="utf-8"))
    except Exception:
        old = {}

data = dict(old)
now = (datetime.datetime.utcnow() + datetime.timedelta(hours=5)).strftime("%Y-%m-%d")

# Oltin quymalar
try:
    page = get("https://cbu.uz/uz/banknotes-coins/gold-bars/prices/")
    text = html.unescape(re.sub(r"<[^>]+>", " ", page))
    text = re.sub(r"\s+", " ", text.replace(" ", " "))
    rx = re.compile(r"\b(5|10|20|50|100)\s*gramm\s*([\d ]+?)\s*so.m\s*([\d ]+?)\s*so.m\s*([\d ]+?)\s*so.m")
    sell, buy, dmg = {}, {}, {}
    for m in rx.finditer(text):
        w = m.group(1)
        sell[w] = int(m.group(2).replace(" ", ""))
        buy[w] = int(m.group(3).replace(" ", ""))
        dmg[w] = int(m.group(4).replace(" ", ""))
    if len(sell) >= 3 and sell.get("10", 0) > 1_000_000:
        dm = re.search(r"(\d{2})\.(\d{2})\.(20\d{2})", text)
        data["gold"] = {"sell": sell, "buy": buy, "dmg": dmg,
                        "date": f"{dm.group(3)}-{dm.group(2)}-{dm.group(1)}" if dm else now}
        print("Oltin:", sell)
    else:
        print("Oltin narxlarini o'qib bo'lmadi")
except Exception as e:
    print("Oltin xato:", e)

# Dollar kursi
try:
    j = json.loads(get("https://cbu.uz/uz/arkhiv-kursov-valyut/json/USD/"))
    rate = float(j[0]["Rate"])
    if 1000 < rate < 100000:
        data["usd"] = {"rate": round(rate, 2), "date": now}
        print("USD:", rate)
except Exception as e:
    print("USD xato:", e)

data["updated"] = now
data["source"] = "Markaziy bank (cbu.uz)"
if data != old:
    json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("prices.json yangilandi")
