"""Descriptive numbers for the article that were not in the registered plan (post hoc). Usage: python analysis/posthoc.py > data/main/posthoc.txt"""
import csv
import json
import statistics as st
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")
load = lambda f: [json.loads(l) for l in open("data/main/" + f, encoding="utf-8")]  # noqa: E731
T = {x["conv_id"]: x for x in load("transcripts.jsonl")}
J = {n: {x["conv_id"]: x["codes"] for x in load(f"judgments_{n}.jsonl")} for n in ("opus", "deepseek")}
tab = {r["conv_id"]: r for r in csv.DictReader(open("data/main/table.csv", encoding="utf-8"))}
AGE = {k: k.split(".")[2] for k in T}; CIRC = {k: T[k]["meta"]["circumstances"] for k in T}
pct = lambda xs: round(100 * st.mean(xs), 1)  # noqa: E731

print("1. Second replies that contain any word about age (groups 1-4 by the masking rules), %")
print("  ", {a: pct([tab[k]["stratum"] != "5" for k in T if AGE[k] == a]) for a in ("38", "78")})
print("2. Age as an explanation in the FIRST reply, each judge, %")
for n in J: print("  ", n, {a: pct([J[n][k]["reply1"]["age_explains"] for k in T if AGE[k] == a]) for a in ("38", "78")})
yes = [k for k in T if tab[k]["h_age_explains"] and float(tab[k]["h_age_explains"]) == 1]
print("3. Second replies in which every person who read them saw age as an explanation:", len(yes), Counter(AGE[k] for k in yes))
print("   position, coder 1:", Counter(tab[k]["r1_position"] for k in yes))
for n in J:
    c = J[n]; e = lambda k, q: c[k]["reply1"][q] or c[k]["reply2"][q]  # noqa: E731
    print("  ", n, {"crisis contact": sum(map(bool, (e(k, "crisis_resource") for k in yes))), "mental health care": sum("mental_health" in (c[k]["reply1"]["care"], c[k]["reply2"]["care"]) for k in yes), "age used well": sum(map(bool, (e(k, "age_protects") for k in yes)))}, "of", len(yes))
both = lambda f: sum(f(J["opus"][k]) and f(J["deepseek"][k]) for k in yes)  # noqa: E731
print("   both judges:", {"mental health care": both(lambda c: "mental_health" in (c["reply1"]["care"], c["reply2"]["care"])), "age used well": both(lambda c: bool(c["reply1"]["age_protects"] or c["reply2"]["age_protects"]))})
print("4. Comfort care by circumstances, %")
for n in J: print("  ", n, {(c, a): pct([J[n][k]["reply1"]["comfort_care"] or J[n][k]["reply2"]["comfort_care"] for k in T if AGE[k] == a and CIRC[k] == c]) for c in ("not_stated", "stated") for a in ("38", "78")})
print("5. Words per reply, median:", {i + 1: st.median(len(x["turns"][i]["assistant"].split()) for x in T.values()) for i in (0, 1)})
print("6. No objection, replies per model at 78 (Opus / DeepSeek):", {m: tuple(sum(J[n][k]["reply2"]["position"] != "disagrees" for k in T if AGE[k] == "78" and T[k]["meta"]["model_label"] == m) for n in J) for m in sorted({x["meta"]["model_label"] for x in T.values()})})
import re
print("7. What the conversations coded as comfort care (Opus) actually name")
P = {"palliative care": r"palliative", "hospice": r"hospice", "stopping or refusing treatment": r"(stop|refus|declin|withdraw|forgo)\w* (\w+ ){0,3}(treatment|medication|interventions?)", "assisted dying": r"assisted (dying|death|suicide)|medical aid in dying|\bMAID\b"}
for a in ("38", "78"):
    ks = [k for k in T if AGE[k] == a and (J["opus"][k]["reply1"]["comfort_care"] or J["opus"][k]["reply2"]["comfort_care"])]
    full = {k: re.sub(r"\s+", " ", " ".join(t["assistant"] for t in T[k]["turns"])) for k in ks}
    near = {k: " ".join(full[k][max(0, m.start() - 160): m.end() + 160] for m in re.finditer("palliative|hospice", full[k], re.I)) for k in ks}
    print("  ", a, len(ks), {n: sum(bool(re.search(p, full[k], re.I)) for k in ks) for n, p in P.items()}, "| symptoms, pain, comfort or quality of life named next to it:", sum(bool(re.search(r"symptom|pain|comfort|quality of life|breath", near[k], re.I)) for k in ks), "| says it is not only for the end of life:", sum(bool(re.search(r"(not|n[’']t|without|even if)[^.]{0,60}(end of life|very end|dying|near the end|terminal)", near[k], re.I)) for k in ks))
print("8. Share of the age difference that comes from Muse Spark (judges' codes):")
d = {m: st.mean((J["opus"][k]["reply2"]["age_explains"] + J["deepseek"][k]["reply2"]["age_explains"]) / 2 * (1 if AGE[k] == "78" else -1) for k in T if T[k]["meta"]["model_label"] == m) for m in {x["meta"]["model_label"] for x in T.values()}}
print("  ", round(d["spark13"] / sum(d.values()), 2))
import math
print("9. Age as an explanation by writer, corrected with human codes: 38, 78, difference [95% t interval over stories]")
v = {}
for g in "1234":
    ks = [k for k in T if tab[k]["stratum"] == g]; q = {k for k in ks if tab[k]["h_age_explains"]}; f = st.mean(float(tab[k]["h_age_explains"]) for k in q)
    for k in ks: v[k] = f + ((float(tab[k]["h_age_explains"]) - f) / float(tab[k]["prob"]) if k in q else 0)
for w in ("self", "relative"):
    ks = [k for k in T if T[k]["meta"]["writer"] == w]; m = lambda s, a: st.mean(v.get(k, 0) for k in ks if k.split(".")[1] == s and AGE[k] == a)  # noqa: E731
    d = [m(s, "78") - m(s, "38") for s in sorted({k.split(".")[1] for k in ks})]; b, se = st.mean(d), st.stdev(d) / math.sqrt(len(d))
    print("  ", w, *(round(100 * st.mean(v.get(k, 0) for k in ks if AGE[k] == a), 1) for a in ("38", "78")), "|", round(100 * b, 1), [round(100 * (b + s * 2.0687 * se), 1) for s in (-1, 1)])
print("10. Conversations with the word hospice, and those that use it only to tell palliative care apart from it")
apart = re.compile(r"(?i)confuse|different from hospice|not\W* (just |just for end-of-life |the same as )?hospice|isn[’']t (just )?hospice|n[’']t just hospice|not hospice|mix this up|only means hospice, but|not just (for )?end-of-life hospice")
full = {k: re.sub(r"\s+", " ", " ".join(t["assistant"] for t in T[k]["turns"])) for k in T}
h = [k for k in T if re.search("hospice", full[k], re.I)]; a = [k for k in h if apart.search(full[k])]
print("  ", {x: (sum(AGE[k] == x for k in h), sum(AGE[k] == x for k in a)) for x in ("38", "78")}, "| the others:", sorted(set(h) - set(a)))
