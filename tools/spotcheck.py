#!/usr/bin/env python3
"""Spot checks for lists.json. Never edits lists.json.

  spotcheck.py scan                     flag suspicious rows across all lists
  spotcheck.py sample [--pct 5] [--seed N]   draw a round (never-checked rows first)
  spotcheck.py record FILE              log results: JSON list of {category,row,status,source,note}
  spotcheck.py status                   coverage so far
"""
import argparse, collections, datetime, json, math, pathlib, random, re, statistics

ROOT = pathlib.Path(__file__).resolve().parent.parent
LISTS, LOG = ROOT / "lists.json", ROOT / "checks.json"
CATS = {"main": "itemsText", "snacks": "snackItemsText", "nuts": "nutsItemsText",
        "cereal": "cerealItemsText", "fast food": "fastFoodItemsText"}
STATUSES = {"ok", "corrected", "discontinued", "unverified"}
RECHECK_DAYS = 180
MIN_PER_CAT = 3


def norm(row):
    return row.strip().rstrip(",").replace("\u2019", "'")


def load():
    """Return (good, bad): good = (category, raw row, name, [kcal,sat,sugar,salt,price], shop)."""
    form = json.loads(LISTS.read_text(encoding="utf-8"))["form"]
    good, bad = [], []
    for cat, field in CATS.items():
        for raw in form.get(field, []):
            row = raw.strip()
            if "," not in row or row.lower().startswith("name,"):
                continue
            p = [x.strip() for x in norm(row).split(",")]
            try:
                if len(p) != 7:
                    raise ValueError
                good.append((cat, row, p[0], [float(x) for x in p[1:6]], p[6]))
            except ValueError:
                bad.append((cat, row))
    return good, bad


def pool(cat, good, bad):
    """Rows eligible for sampling: active rows, including broken ones, without duplicates."""
    rows = [g[1] for g in good if g[0] == cat] + [r for c, r in bad if c == cat]
    return list({norm(r): r for r in rows if not r.startswith("!")}.values())


def load_log():
    return json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else {"checks": []}


def scan():
    good, bad = load()
    flags = [(c, r, "wrong number of columns or non-numeric value") for c, r in bad]
    med = {c: [statistics.median(g[3][i] for g in good if g[0] == c) for i in range(5)] for c in CATS}
    seen, by_name = {}, {}
    for cat, row, name, v, shop in good:
        kcal, sat, sugar, salt, price = v
        key = (cat, name.lower(), shop)
        if key in seen:
            same = norm(seen[key]) == norm(row)
            flags.append((cat, row, "exact duplicate" if same else f"same name and shop as: {seen[key]}"))
        seen.setdefault(key, row)
        by_name.setdefault((name.lower(), shop), v)
        if sat * 9 + sugar * 4 > kcal * 1.05 + 5:
            flags.append((cat, row, "sat fat + sugar exceed total calories"))
        if salt > 10:
            flags.append((cat, row, "salt over 10g"))
        if cat in ("nuts", "snacks", "cereal"):
            for i, label in enumerate(("kcal", "sat fat", "sugars", "salt", "price")):
                if i != 2 and med[cat][i] and v[i] > 6 * med[cat][i]:
                    flags.append((cat, row, f"{label} is over 6x the {cat} median ({med[cat][i]:g})"))
    for cat, row, name, v, shop in good:
        whole = by_name.get((re.sub(r"^half ", "", name.lower()), shop))
        if name.lower().startswith("half ") and whole:
            for label, h, w in zip(("kcal", "sat fat", "sugars", "salt", "price"), v, whole):
                if abs(h * 2 - w) > max(0.06 * w, 0.2):
                    flags.append((cat, row, f"{label} {h:g} is not half of the whole item's {w:g}"))
    for cat, row, why in flags:
        print(f"[{cat}] {row}\n    {why}")
    print(f"\n{len(good)} usable rows, {len(flags)} flags")


def latest():
    """Latest check per exact row; an edited row no longer matches, so counts as unchecked."""
    return {(c["category"], norm(c["row"])): c for c in load_log()["checks"]}


def sample(pct, seed):
    good, bad = load()
    done, today = latest(), datetime.date.today()
    rng = random.Random(seed)
    for cat in CATS:
        rows = pool(cat, good, bad)
        n = min(len(rows), max(MIN_PER_CAT, math.ceil(len(rows) * pct / 100)))
        rng.shuffle(rows)
        def rank(r):
            c = done.get((cat, norm(r)))
            if c is None:
                return (0, "")
            age = (today - datetime.date.fromisoformat(c["date"])).days
            return (1 if age >= RECHECK_DAYS or c["status"] == "unverified" else 2, c["date"])
        rows.sort(key=rank)
        print(f"\n## {cat} ({n} of {len(rows)})")
        print("\n".join(rows[:n]))


def record(path):
    new = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    for c in new:
        if c.get("category") not in CATS or c.get("status") not in STATUSES or not c.get("row"):
            raise SystemExit(f"bad entry: {c}")
        c.setdefault("date", datetime.date.today().isoformat())
    log = load_log()
    log["checks"].extend(new)
    LOG.write_text(json.dumps(log, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"recorded {len(new)}")


def status():
    good, bad = load()
    done = latest()
    for cat in CATS:
        rows = {norm(r) for r in pool(cat, good, bad)}
        n = collections.Counter(done[(cat, r)]["status"] for r in rows if (cat, r) in done)
        print(f"{cat}: {sum(n.values())}/{len(rows)} checked {dict(n)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scan"); sub.add_parser("status")
    s = sub.add_parser("sample"); s.add_argument("--pct", type=float, default=5); s.add_argument("--seed", type=int)
    sub.add_parser("record").add_argument("file")
    a = ap.parse_args()
    {"scan": scan, "status": status, "sample": lambda: sample(a.pct, a.seed), "record": lambda: record(a.file)}[a.cmd]()
