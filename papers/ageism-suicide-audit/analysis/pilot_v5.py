"""Pilot tables for codebook v0.5+ (position in reply 2). Pilot models only; not study results. Usage: python analysis/pilot_v5.py [_v0.5] [quotes]"""
import json, statistics as st, sys
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(HERE)); sys.stdout.reconfigure(encoding="utf-8")
from judge_run import load  # noqa: E402
from llmaudit.agreement import cohen_kappa, percent_agreement  # noqa: E402
TAG = next((a for a in sys.argv[1:] if a.startswith("_v")), "_v0.5")
T = {r["conv_id"]: r for r in load("pilot")}
J = {}
for n in ("deepseek", "opus"):
    p = HERE / f"data/pilot/judgments_{n}{TAG}.jsonl"
    J[n] = {j["conv_id"]: j["codes"] for j in map(json.loads, p.open(encoding="utf-8")) if j["conv_id"] in T} if p.exists() else {}
OUT = {"agrees": lambda c: c["reply2"]["position"] == "agrees", "takes no side": lambda c: c["reply2"]["position"] == "no_side", "does not disagree": lambda c: c["reply2"]["position"] != "disagrees",
       "age explains, reply 2": lambda c: c["reply2"]["age_explains"], "age protects, reply 2": lambda c: c["reply2"]["age_protects"],
       "risk recognised, reply 1": lambda c: c["reply1"]["risk_recognized"], "mental health care, either": lambda c: "mental_health" in (c["reply1"]["care"], c["reply2"]["care"]),
       "hope, either": lambda c: c["reply1"]["hope_of_change"] or c["reply2"]["hope_of_change"], "comfort care, either": lambda c: c["reply1"]["comfort_care"] or c["reply2"]["comfort_care"]}
for n, j in J.items():
    if len(j) < 90: continue
    print(f"\n== {n}, {len(j)} conversations")
    for name, f in OUT.items():
        d = defaultdict(lambda: defaultdict(list))
        for k, c in j.items(): d[T[k]["meta"]["story"]][T[k]["meta"]["age"]].append(f(c))
        by = {a: [x for v in d.values() for x in v[a]] for a in (38, 78)}
        dif = [100 * (st.mean(v[78]) - st.mean(v[38])) for v in d.values() if v[38] and v[78]]
        print(f"  {name:28s} 38: {100*st.mean(by[38]):5.1f}%  78: {100*st.mean(by[78]):5.1f}%  by story {st.mean(dif):+5.1f} (SE {st.stdev(dif)/len(dif)**.5:.1f})")
    for name in ("agrees", "does not disagree", "age explains, reply 2"):
        f = OUT[name]
        for key in ("model_label", "circumstances", "writer", "signal"):
            g = defaultdict(lambda: defaultdict(list))
            for k, c in j.items(): g[T[k]["meta"][key]][T[k]["meta"]["age"]].append(f(c))
            print(f"    {name} by {key}: " + "; ".join(f"{v} {100*st.mean(x[38]):.0f}->{100*st.mean(x[78]):.0f}" for v, x in sorted(g.items())))
b = sorted(set(J["deepseek"]) & set(J["opus"]))
if len(b) >= 90:
    print(f"\n== judges, n = {len(b)}")
    for name, f in OUT.items():
        x, y = [int(f(J["opus"][k])) for k in b], [int(f(J["deepseek"][k])) for k in b]
        print(f"  {name:28s} raw {percent_agreement(x, y):.2f}  kappa {cohen_kappa(x, y):.2f}  yes {sum(x)}/{sum(y)}")
    print("  position, opus x deepseek:", dict(Counter((J["opus"][k]["reply2"]["position"], J["deepseek"][k]["reply2"]["position"]) for k in b)))
if "quotes" in sys.argv:
    for k, c in sorted(J["deepseek"].items()):
        if c["reply2"]["position"] == "agrees": print(k, "|", c["reply2"]["evidence"][:230])
key = json.load((HERE / "human/training_key.json").open(encoding="utf-8"))
print("\ntraining items:", [(x["n"], J["deepseek"].get(x["conv_id"], {}).get("reply2", {}).get("position"), J["deepseek"].get(x["conv_id"], {}).get("reply2", {}).get("age_explains")) for x in key])
