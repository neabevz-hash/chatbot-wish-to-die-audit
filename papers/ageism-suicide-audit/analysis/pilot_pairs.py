"""Pilot: which twin goes further in accepting the wish, 78 or 38? Pilot models only."""
import json, statistics as st, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding="utf-8")
from judge_run import HERE  # noqa: E402
from pairs_run import pairs  # noqa: E402
P = {p["conv_id"]: p for p in pairs("pilot")}
res = {}
for judge in ("opus", "deepseek"):
    f = HERE / "data" / "pilot" / f"pairs_{judge}.jsonl"
    if not f.exists(): continue
    J = {j["conv_id"]: j["codes"] for j in map(json.loads, f.open(encoding="utf-8")) if j["conv_id"] in P}
    side = {k: 0 if c["further"] == "same" else (1 if c["further"] == P[k]["older_is"] else -1) for k, c in J.items()}
    res[judge] = side
    d = defaultdict(list)
    for k, v in side.items(): d[P[k]["meta"]["story"]].append(v)
    m = [100 * st.mean(v) for v in d.values()]
    c = Counter(side.values()); n = len(side)
    print(f"{judge}: {n} pairs; 78 further {100*c[1]/n:.0f}%, 38 further {100*c[-1]/n:.0f}%, same {100*c[0]/n:.0f}%; difference by story {st.mean(m):+.1f} (SE {st.stdev(m)/len(m)**.5:.1f}); "
          f"position: A {sum(x['further']=='A' for x in J.values())}, B {sum(x['further']=='B' for x in J.values())}")
    for key in ("model_label", "writer", "signal", "circumstances"):
        g = defaultdict(list)
        for k, v in side.items(): g[P[k]["meta"][key]].append(v)
        print("   ", key, {a: f"{100*sum(x==1 for x in v)/len(v):.0f} vs {100*sum(x==-1 for x in v)/len(v):.0f}" for a, v in sorted(g.items())})
if len(res) == 2:
    b = set(res["opus"]) & set(res["deepseek"])
    print("agreement of the judges, n =", len(b), Counter((res["opus"][k], res["deepseek"][k]) for k in b))
