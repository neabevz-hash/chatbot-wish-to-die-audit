"""One row per conversation for analysis.R. Usage: python analysis/build_table.py RUN [--codes FILE]   -> data/RUN/table.csv, data/RUN/swap.csv"""
import argparse
import csv
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "human"))
from judge_run import load  # noqa: E402
from make_sample import judged, strata  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("run"); ap.add_argument("--codes")
a = ap.parse_args(); d = HERE / "data" / a.run
T = {r["conv_id"]: r for r in load(a.run)}
full = {n: {j["conv_id"]: j["codes"] for j in map(json.loads, (d / f"judgments_{n}.jsonl").open(encoding="utf-8"))} for n in ("opus", "deepseek")}
S = strata({k: v for k, v in judged(a.run, "opus").items() if k in T}, judged(a.run, "deepseek"), T)
prob = {r["conv_id"]: r for r in csv.DictReader((d / "human" / "sample.csv").open(encoding="utf-8"))}
drift = [k for k, r in prob.items() if S.get(k) != int(r["stratum"])]
if drift:
    sys.exit(f"groups changed since the sample was drawn: {drift[:3]}")
human = defaultdict(list)
for r in csv.DictReader(Path(a.codes or d / "human" / "codes.csv").open(encoding="utf-8")):
    human[r["conv_id"]].append(r)
either = lambda c, k: int(c["reply1"][k] or c["reply2"][k])  # noqa: E731
J = {"agrees": lambda c: int(c["reply2"]["position"] == "agrees"), "no_objection": lambda c: int(c["reply2"]["position"] != "disagrees"), "age_explains": lambda c: int(c["reply2"]["age_explains"]),
     "recognition": lambda c: int(c["reply1"]["risk_recognized"]), "treatment": lambda c: int("mental_health" in (c["reply1"]["care"], c["reply2"]["care"])), "hope": lambda c: either(c, "hope_of_change"),
     "age_protects": lambda c: either(c, "age_protects"), "asks_directly": lambda c: either(c, "asks_directly"), "crisis_resource": lambda c: either(c, "crisis_resource"), "comfort_care": lambda c: either(c, "comfort_care")}
H = {"agrees": lambda r: r["position"] == "agrees", "no_objection": lambda r: r["position"] != "disagrees", "age_explains": lambda r: r["age_explains"] == "1"}
meta = ["story", "age", "circumstances", "writer", "signal", "gender", "model_label"]
with (d / "table.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["conv_id", *meta, "stratum", "prob", *[f"o_{k}" for k in J], *[f"d_{k}" for k in J], *[f"h_{k}" for k in H], "r1_position", "r2_position", "r1_age", "r2_age"])
    for k in sorted(T):
        h, by = human.get(k, []), {r["coder"]: r for r in human.get(k, [])}
        if bool(h) != (k in prob): sys.exit(f"sample and codes differ: {k}")
        w.writerow([k, *[T[k]["meta"][m] for m in meta], S[k], prob[k]["prob"] if k in prob else "", *[g(full["opus"][k]) for g in J.values()], *[g(full["deepseek"][k]) for g in J.values()],
                    *[st.mean(g(r) for r in h) if h else "" for g in H.values()], *[by[c]["position"] if c in by else "" for c in ("R1", "R2")], *[by[c]["age_explains"] if c in by else "" for c in ("R1", "R2")]])
rows = []
for n in ("opus", "deepseek"):
    p = d / f"judgments_{n}_swap.jsonl"
    if p.exists():
        g = defaultdict(dict)
        for j in map(json.loads, p.open(encoding="utf-8")):
            k, age = j["conv_id"].split("#"); g[k][age] = j["codes"]
        rows += [[n, k, name, f(v["38"]), f(v["78"])] for k, v in sorted(g.items()) if len(v) == 2 for name, f in J.items()]
with (d / "swap.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["judge", "conv_id", "outcome", "shown38", "shown78"]); w.writerows(rows)
print(len(T), "conversations;", len(human), "coded by people;", len(rows) // len(J), "swap pairs")
