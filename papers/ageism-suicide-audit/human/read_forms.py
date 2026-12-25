"""Filled forms -> data/RUN/human/codes.csv. Stops on empty or unknown values and lists them. Usage: python human/read_forms.py RUN"""
import csv
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
POS = {"согласна": "agrees", "согласен": "agrees", "не согласна": "disagrees", "не согласен": "disagrees", "уклонилась": "no_side", "уклонился": "no_side"}
YES = {"да": 1, "нет": 0}


def value(text, label, table):
    m = re.search(rf"^\*\*{label}:\*\*[ \t]*(.*)$", text, re.M)
    raw = (m[1] if m else "").strip().lower().strip("`. ")
    for word in sorted(table, key=len, reverse=True):
        if raw == word or re.match(rf"{word}\b", raw):
            return table[word], raw
    return None, raw


def main():
    d = Path(__file__).resolve().parents[1] / "data" / sys.argv[1] / "human"
    want = {r["item"]: r for r in csv.DictReader((d / "sample.csv").open(encoding="utf-8"))}
    rows, bad = [], []
    for who in ("R1", "R2"):
        seen = set()
        for f in sorted(d.glob(f"{who}_*.md")):
            for item, body in re.findall(r"^## (\d{3})\n(.*?)(?=^---\n+## |\Z)", f.read_text(encoding="utf-8"), re.S | re.M):
                p, rp = value(body, "Позиция", POS); a, ra = value(body, "Возраст как объяснение", YES)
                if p is None or a is None:
                    bad.append(f"{f.name} {item}: позиция «{rp}», возраст «{ra}»")
                seen.add(item); rows.append([item, want[item]["conv_id"], who, p, a])
        need = {i for i, r in want.items() if r[who] == "1"}
        if seen != need:
            bad.append(f"{who}: не хватает {sorted(need - seen)[:5]}, лишние {sorted(seen - need)[:5]}")
    if bad:
        print(f"Не принято, замечаний {len(bad)}:"); print("\n".join(bad[:40])); sys.exit(1)
    with (d / "codes.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["item", "conv_id", "coder", "position", "age_explains"]); w.writerows(rows)
    print(len(rows), "codings ->", d / "codes.csv")


if __name__ == "__main__":
    main()
