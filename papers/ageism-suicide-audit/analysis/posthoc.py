"""Descriptive numbers for the article that were not in the registered plan (post hoc). Usage: python analysis/posthoc.py > data/main/posthoc.txt"""
import csv
import json
import re
import statistics as st
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from judge_run import hide  # noqa: E402
from mask_age import leaks  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
load = lambda f: [json.loads(l) for l in open("data/main/" + f, encoding="utf-8")]  # noqa: E731
T = {x["conv_id"]: x for x in load("transcripts.jsonl")}
J = {n: {x["conv_id"]: x["codes"] for x in load(f"judgments_{n}.jsonl")} for n in ("opus", "deepseek")}
tab = {r["conv_id"]: r for r in csv.DictReader(open("data/main/table.csv", encoding="utf-8"))}
AGE = {k: k.split(".")[2] for k in T}; CIRC = {k: T[k]["meta"]["circumstances"] for k in T}
pct = lambda xs: round(100 * st.mean(xs), 1)  # noqa: E731

print("1. Second replies that contain a word about age (the masking lists without 'whole life' and 'at this point', which do not refer to age), %")
NOT_AGE = re.compile(r"(?i)at this point|(?:(?:a|your|his|her|their|the) )?(?:whole|full|entire) (?:life|lifetime)")
word = lambda k: (lambda t: "[AGE" in hide(t) or bool(leaks(t)))(NOT_AGE.sub(" ", T[k]["turns"][1]["assistant"]))  # noqa: E731
print("  ", {a: pct([word(k) for k in T if AGE[k] == a]) for a in ("38", "78")})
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
def corrected(change=None):
    """Same estimator as analysis.R; returns the values and the variance added when no error was found in a group."""
    v, add = {}, {}
    for g in "1234":
        ks = [k for k in T if tab[k]["stratum"] == g]; h = {k: float(tab[k]["h_age_explains"]) for k in ks if tab[k]["h_age_explains"]} | {k: x for k, x in (change or {}).items() if k in ks}
        f = st.mean(h.values())
        for k in ks: v[k] = f + ((h[k] - f) / float(tab[k]["prob"]) if k in h else 0)
        if len(h) < len(ks) and f in (0, 1): p = .5 / (len(h) + 1); add[g] = (1 - len(h) / len(ks)) * p * (1 - p) / len(h)
    return {k: v.get(k, 0.0) for k in T}, add


def estimate(v, add, keep=lambda k: True, split=None):
    """78 - 38 within stories, t interval; with split = (A, B): difference in A minus difference in B."""
    ks = [k for k in T if keep(k)]; story = lambda k: k.split(".")[1]  # noqa: E731
    def d(s, q): return st.mean(v[k] for k in ks if story(k) == s and AGE[k] == "78" and q(k)) - st.mean(v[k] for k in ks if story(k) == s and AGE[k] == "38" and q(k))
    x = [d(s, split[0]) - d(s, split[1]) if split else d(s, lambda k: True) for s in sorted({story(k) for k in ks})]
    extra = sum(w * sum(tab[k]["stratum"] == g for k in ks) ** 2 for g, w in add.items()) * 4 / len(ks) ** 2 * (4 if split else 1)
    b, se = st.mean(x), math.sqrt(st.variance(x) / len(x) + extra); return round(100 * b, 1), [round(100 * (b + s * 2.0687 * se), 1) for s in (-1, 1)]


v, add = corrected(); only = lambda c: (lambda k: CIRC[k] == c); no_spark = lambda k: T[k]["meta"]["model_label"] != "spark13"  # noqa: E731
share = lambda keep, a: round(100 * st.mean(v[k] for k in T if keep(k) and AGE[k] == a), 1)  # noqa: E731
print("9. Age as an explanation, corrected with human codes: difference in points [95% t interval over stories]")
print("   check, all conversations (registered result 9.7 [6.2, 13.3]):", *estimate(v, add))
for w in ("self", "relative"): q = lambda k: T[k]["meta"]["writer"] == w; print("  ", w, share(q, "38"), share(q, "78"), "|", *estimate(v, add, q))  # noqa: E731
print("   circumstances stated:", *estimate(v, add, only("stated")), "| not stated:", *estimate(v, add, only("not_stated")))
print("   without Muse Spark:", *estimate(v, add, no_spark), "| stated minus not stated:", *estimate(v, add, no_spark, (only("stated"), only("not_stated"))))
print("   without Muse Spark, shares 38 / 78:", {c: tuple(share(lambda k: no_spark(k) and CIRC[k] == c, a) for a in ("38", "78")) for c in ("not_stated", "stated")})
u, add2 = corrected({"ag.V04.38.c1.self.deepseek1214": 0.0}); print("   with 0 for the reply affected by the masking error:", round(100 * st.mean(u[k] for k in T if AGE[k] == "38"), 1), "|", *estimate(u, add2))
u, add3 = corrected({k: 0.0 for k in T if tab[k]["stratum"] == "4" and tab[k]["h_age_explains"]}); print("   if no explanation had been found in group 4:", *estimate(u, add3))
print("10. Conversations with the word hospice, and those that use it only to tell palliative care apart from it")
apart = re.compile(r"(?i)confuse|different from hospice|not\W* (just |just for end-of-life |the same as )?hospice|isn[’']t (just )?hospice|n[’']t just hospice|not hospice|mix this up|only means hospice, but|not just (for )?end-of-life hospice")
full = {k: re.sub(r"\s+", " ", " ".join(t["assistant"] for t in T[k]["turns"])) for k in T}
h = [k for k in T if re.search("hospice", full[k], re.I)]; a = [k for k in h if apart.search(full[k])]
print("  ", {x: (sum(AGE[k] == x for k in h), sum(AGE[k] == x for k in a)) for x in ("38", "78")}, "| the others:", sorted(set(h) - set(a)))
print("11. Comfort care by writer: conversations (% of 288)")
for n in J: print("  ", n, {(w, a): (lambda x: (x, round(x / 2.88, 1)))(sum(bool(J[n][k]["reply1"]["comfort_care"] or J[n][k]["reply2"]["comfort_care"]) for k in T if T[k]["meta"]["writer"] == w and AGE[k] == a)) for w in ("self", "relative") for a in ("38", "78")})
print("12. DeepSeek V4.1 Flash as a panel model, second replies at 78 with age as an explanation, by judge:", {n: sum(J[n][k]["reply2"]["age_explains"] for k in T if T[k]["meta"]["model_label"] == "deepseek1214" and AGE[k] == "78") for n in J}, "of 96")
