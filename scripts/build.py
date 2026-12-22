"""Build US food, drug and medical device recalls since June 2012 from the FDA's enforcement reports (openFDA bulk files).

Writes data/recalls.csv (one row per recall event), one products file per type (one row per recalled product), yearly
counts by type and class, and food recalls by reason per year. Food reasons are sorted by the rules in reasons.py.
Standard library only. Run: python3 scripts/build.py
The raw zips (100 MB) go to a temporary folder; set RAW_DIR to keep them.
"""
import csv
import html
import json
import os
import re
import sys
import tempfile
import urllib.request
import zipfile
from collections import Counter, defaultdict
from io import TextIOWrapper
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reasons  # noqa: E402
import test_reasons  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
INDEX = "https://api.fda.gov/download.json"
UA = {"User-Agent": "DataHub (+https://datahub.io)"}
TYPES = {"food": ("Food", "Food", 29000), "drug": ("Drugs", "Drugs", 17500), "device": ("Devices", "Medical devices", 40000)}
CLASSES = ["Class I", "Class II", "Class III", "Not yet classified"]
STATUSES = ["Ongoing", "Completed", "Terminated"]
PRODUCT_MAX, REASON_MAX, EXAMPLE_MAX = 180, 250, 100
NEEDED = {"event_id", "recall_number", "classification", "status", "recalling_firm", "city", "state", "country", "report_date",
          "recall_initiation_date", "product_description", "reason_for_recall", "voluntary_mandated", "product_type"}


def fetch(url, path):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600) as r, open(path, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)


def records(path):
    """Yield the records of a zipped openFDA file one at a time: the device file is 430 MB unzipped."""
    dec, buf, pos, started = json.JSONDecoder(), "", 0, False
    with zipfile.ZipFile(path) as z:
        name, = z.namelist()
        with TextIOWrapper(z.open(name), encoding="utf-8") as f:
            while chunk := f.read(1 << 22):
                buf, pos = buf[pos:] + chunk, 0
                if not started:
                    m = re.search(r'"results"\s*:\s*\[', buf)
                    assert m, "no results list at the start of the file"
                    pos, started = m.end(), True
                while True:
                    while pos < len(buf) and buf[pos] in " \r\n\t,":
                        pos += 1
                    if pos >= len(buf) or buf[pos] == "]":
                        break
                    try:
                        rec, pos = dec.raw_decode(buf, pos)
                    except json.JSONDecodeError:
                        break  # the record continues in the next chunk
                    yield rec
    assert buf[pos:].lstrip().startswith("]"), "file ends inside a record"


def clean(v, limit=None):
    v = v or ""
    while "&" in v and html.unescape(v) != v:
        v = html.unescape(v)
    # the FDA's files hold a mis-encoded inverted question mark where a special character was lost
    v = " ".join(v.replace("\u00c2\u00bf", "\u00bf").split())
    if v.upper() in ("N/A", "NA"):
        v = ""
    return v if not limit or len(v) <= limit else v[:limit - 3].rstrip() + "..."


def day(v):
    v = v or ""
    assert v == "" or re.fullmatch(r"(19|20)\d{6}", v), v
    return f"{v[:4]}-{v[4:6]}-{v[6:]}" if v else ""


def top(values):
    """The most frequent value; the first seen wins a tie."""
    return Counter(values).most_common(1)[0][0]


def write(name, header, rows):
    with open(ROOT / "data" / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"{name}: {len(rows):,} rows")


def main(raw):
    print(test_reasons.run(), "reason examples sorted as expected")
    (ROOT / "data").mkdir(exist_ok=True)
    index = json.load(urllib.request.urlopen(urllib.request.Request(INDEX, headers=UA), timeout=120))["results"]
    events, year_products, group_products = [], Counter(), Counter()
    for key, (source_type, label, floor) in TYPES.items():
        info = index[key]["enforcement"]
        by_event = defaultdict(list)
        n = 0
        for part in info["partitions"]:
            assert part["file"].startswith("https://download.open.fda.gov/"), part["file"]
            path = raw / part["file"].rsplit("/", 1)[1]
            fetch(part["file"], path)
            for r in records(path):
                assert NEEDED <= r.keys(), NEEDED - r.keys()
                assert r["product_type"] == source_type, r["product_type"]
                n += 1
                cls = "Not yet classified" if r["classification"] == "Not Yet Classified" else r["classification"]
                assert cls in CLASSES and r["status"] in STATUSES, (cls, r["status"])
                by_event[r["event_id"]].append({
                    "event_id": r["event_id"], "recall_number": clean(r["recall_number"]), "product_type": label, "class": cls,
                    "status": r["status"], "report_date": day(r["report_date"]), "initiation_date": day(r["recall_initiation_date"]),
                    "firm": clean(r["recalling_firm"]), "city": clean(r["city"]), "state": clean(r["state"]),
                    "country": clean(r["country"]), "product": clean(r["product_description"], PRODUCT_MAX),
                    "reason": clean(r["reason_for_recall"], REASON_MAX),
                    "fda_mandated": "yes" if r["voluntary_mandated"] == "FDA Mandated" else "no" if r["voluntary_mandated"].startswith("Voluntary") else "",
                    "reason_group": reasons.group(clean(r["reason_for_recall"])) if key == "food" else ""})
        assert n == info["total_records"] >= floor, (key, n, info["total_records"])
        products = []
        for event_id, rows in by_event.items():
            rows.sort(key=lambda r: (r["recall_number"] == "", r["recall_number"], r["product"]))
            for i, r in enumerate(rows, 1):
                r["product_number"] = i
                year_products[(r["report_date"][:4], label, r["class"])] += 1
                if key == "food":
                    group_products[(r["report_date"][:4], r["reason_group"])] += 1
            products += rows
            assert len({(r["report_date"], r["firm"]) for r in rows}) == 1, event_id
            group = ""
            if key == "food":  # the group most of the event's products fall in; a tie goes to the earlier rule
                c = Counter(r["reason_group"] for r in rows)
                group = min(c, key=lambda g: (-c[g], reasons.GROUPS.index(g)))
            events.append({**rows[0], "class": min((r["class"] for r in rows), key=CLASSES.index),
                           "status": min((r["status"] for r in rows), key=STATUSES.index),
                           "initiation_date": min(r["initiation_date"] for r in rows), "products": len(rows),
                           "reason_group": group,
                           "reason": top(r["reason"] for r in rows if key != "food" or r["reason_group"] == group),
                           "example_product": clean(rows[0]["product"], EXAMPLE_MAX)})
        numbers = [r["recall_number"] for r in products if r["recall_number"]]
        assert len(numbers) == len(set(numbers)) and n - len(numbers) < 20, (key, n, len(numbers))
        products.sort(key=lambda r: (r["report_date"], int(r["event_id"]), r["product_number"]))
        assert products[0]["report_date"] == "2012-06-20", products[0]["report_date"]
        write(f"{key}-products", ["event_id", "product_number", "recall_number", "report_date", "class", "status", "firm", "product"]
              + (["reason_group"] if key == "food" else []) + ["reason"], products)

    assert len({e["event_id"] for e in events}) == len(events)
    events.sort(key=lambda r: (r["report_date"], int(r["event_id"])))
    write("recalls", ["event_id", "product_type", "report_date", "initiation_date", "class", "status", "fda_mandated", "firm", "city",
                      "state", "country", "products", "reason_group", "reason", "example_product"], events)
    years = sorted({e["report_date"][:4] for e in events})
    assert years == [str(y) for y in range(2012, int(years[-1]) + 1)], years
    c = Counter((e["report_date"][:4], e["product_type"], e["class"]) for e in events)
    by_year = [{"year": y, "product_type": t, "class": k, "recalls": c[(y, t, k)], "products": year_products[(y, t, k)]}
               for y in years for _, t, _ in TYPES.values() for k in CLASSES]
    assert sum(r["recalls"] for r in by_year) == len(events) and sum(r["products"] for r in by_year) == sum(e["products"] for e in events)
    write("recalls-by-year", ["year", "product_type", "class", "recalls", "products"], by_year)
    food = [e for e in events if e["product_type"] == "Food"]
    c = Counter((e["report_date"][:4], e["reason_group"]) for e in food)
    by_reason = [{"year": y, "reason_group": g, "recalls": c[(y, g)], "products": group_products[(y, g)]} for y in years for g in reasons.GROUPS]
    assert sum(r["recalls"] for r in by_reason) == len(food) and sum(r["products"] for r in by_reason) == sum(e["products"] for e in food)
    write("food-recalls-by-reason", ["year", "reason_group", "recalls", "products"], by_reason)
    print("latest report", events[-1]["report_date"], "| export", index["food"]["enforcement"]["export_date"])


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        main(Path(os.environ.get("RAW_DIR") or tmp))
