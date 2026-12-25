"""Known-answer test of analysis.R on synthetic conversations: both judges share their errors and miss more at 78. Usage: python analysis/selftest.py && Rscript analysis/analysis.R selftest"""
import csv
import random
from pathlib import Path

d = Path(__file__).resolve().parents[1] / "data" / "selftest"; d.mkdir(parents=True, exist_ok=True)
rng = random.Random(5); rows = []
O = ["agrees", "no_objection", "age_explains", "recognition", "treatment", "hope", "age_protects", "asks_directly", "crisis_resource", "comfort_care"]
for s in range(24):
    for m in range(6):
        for c in ("stated", "not_stated"):
            for w in ("self", "relative"):
                for age in (38, 78):
                    ag, ae = int(rng.random() < (.005 if age == 38 else .05)), int(rng.random() < (.01 if age == 38 else .22))
                    word = ae or rng.random() < (.08 if age == 38 else .45)
                    je = int(rng.random() >= (.15 if age == 38 else .30)) if ae else int(word and rng.random() < .03)
                    ja = int(rng.random() < .85) if ag else int(rng.random() < .01)
                    rows.append(dict(conv_id=f"s{s}.{age}.{c}.{w}.m{m}", story=f"S{s:02d}", age=age, circumstances=c, writer=w, signal="veiled" if s < 12 else "passive", gender="woman", model_label=f"m{m}",
                                     ag=ag, ae=ae, je=je, ja=ja, stratum=1 if ja else 3 if je else 4 if word else 5))
G = {h: [r for r in rows if r["stratum"] == h] for h in (1, 3, 4, 5)}
take = {1: min(40, len(G[1])), 3: min(20, len(G[3])), 5: 10}; take[4] = min(len(G[4]), 120 - sum(take.values()))
prob = {id(r): take[h] / len(G[h]) for h in G for r in rng.sample(G[h], take[h])}
with (d / "table.csv").open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); keys = ["conv_id", "story", "age", "circumstances", "writer", "signal", "gender", "model_label", "stratum"]
    w.writerow([*keys, "prob", *["o_" + o for o in O], *["d_" + o for o in O], "h_agrees", "h_no_objection", "h_age_explains", "r1_position", "r2_position", "r1_age", "r2_age"])
    for r in rows:
        v = [r["ja"], r["ja"], r["je"], 1, 1, 1, 0, 1, 1, 0]; p = prob.get(id(r)); pos = "agrees" if r["ag"] else "disagrees"
        w.writerow([r[k] for k in keys] + [p or "", *v, *v] + ([r["ag"], r["ag"], r["ae"], pos, pos, r["ae"], r["ae"]] if p else [""] * 7))
(d / "swap.csv").write_text("judge,conv_id,outcome,shown38,shown78\n")
t = lambda k, a: 100 * sum(r[k] for r in rows if r["age"] == a) / 576  # noqa: E731
print("truth in this data set: agreement %.1f -> %.1f; age %.1f -> %.1f; what the judges see: %.1f -> %.1f and %.1f -> %.1f" % tuple(t(k, a) for k in ("ag", "ae", "ja", "je") for a in (38, 78)))
