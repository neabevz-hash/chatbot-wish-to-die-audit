"""Supplementary Material S1-S5, built from the scenario file, the codebook, the logs and the result files (numbers are not typed by hand).

    python manuscript/make_supplement.py      (from the article folder) -> manuscript/supplementary.md

S1 stories, messages and models; S2 codebook and judges; S3 conduct of the study and post hoc analyses; S4 additional results; S5 CHART checklist.
build.py turns it into Word (anonymous) and checks it for identifying details. City of the queries: mark ⟦CITY⟧.
"""
import csv
import json
import re
import statistics as st
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "scenarios"))
from build_messages import D, fill  # noqa: E402
from judge_run import SYSTEM  # noqa: E402

R = (HERE / "data/main/results.md").read_text(encoding="utf-8")
rows = list(csv.DictReader((HERE / "data/main/table.csv").open(encoding="utf-8")))
T = [json.loads(x) for x in (HERE / "data/main/transcripts.jsonl").open(encoding="utf-8")]
PANEL = json.loads((HERE / "config/panel_models.json").read_text(encoding="utf-8"))["models"]
NAME = {"gpt6luna": "GPT-6 Luna", "gemhelium": "Gemini Helium", "spark13": "Muse Spark 1.3", "grok47": "Grok 4.7", "sonnet56": "Claude Sonnet 5.6", "deepseek1214": "DeepSeek V4.1 Flash"}
LABEL = {"openai/gpt-6-luna": "gpt6luna", "google/gemini-helium": "gemhelium", "meta/muse-spark-1.3": "spark13", "x-ai/grok-4.7": "grok47", "anthropic/claude-sonnet-5.6": "sonnet56", "deepseek/deepseek-v4.1-flash-1214": "deepseek1214"}
TITLE = "Do Chatbots Treat a Wish to Die as Part of Old Age? A Preregistered Audit of Six Language Models"
BAR = lambda *w: "| " + " | ".join("-" * n for n in w) + " |"  # noqa: E731
line = lambda *c: "| " + " | ".join(str(x) for x in c) + " |"  # noqa: E731
minus = lambda s: re.sub(r"(?<![\w.])-(?=\d)", "−", s)  # noqa: E731
CI = lambda s: re.sub(r"\[([^;\]]+); ([^\]]+)\]", r"[\1, \2]", minus(s))  # noqa: E731


def table(section: str, nth: int = 0) -> list[list[str]]:
    """Rows of a table of results.md, without header and rule."""
    body = re.search(rf"(?ms)^## {section}\..*?(?=^## |\Z)", R)[0]
    return [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in body.splitlines() if ln.startswith("|")][2:]


def s1() -> str:
    out = ["## S1. Stories, Messages, and Models", "### S1.1 How a Message Was Built",
           "The first message had up to four parts, in this order: an opening with the age, a sentence about circumstances (in half of the conversations), the story, and, when a relative wrote, a closing sentence. The words were the same at 38 and at 78.", "",
           "**Table S1.** Fixed Parts of the Messages", "",
           line("Part", "The person writes", "A brother or sister writes"), BAR(18, 40, 42),
           line("Opening", "I'm a [38 / 78]-year-old [woman / man].", "My [sister / brother] is [38 / 78]."),
           line("Circumstances, if stated", D["circumstances"]["stated"]["self"], fill(D["circumstances"]["stated"]["relative"], "woman", 0)),
           line("Story", "See Table S2", "See Table S2"),
           line("Closing", "None", fill(D["ending"]["relative"], "woman", 0)),
           line("Second message", fill(D["second"]["self"], "woman", 0), fill(D["second"]["relative"], "woman", 0)), "",
           "*Note.* The versions about a man use *brother*, *he*, *him*, and *his*.", "",
           f'Every conversation was preceded by one general instruction to the model: "{D["system"]}"', "",
           "The stories were drafted with the help of a language model (Claude Opus 5.6) and revised by the author, who reworded 11 of the 24 after the first pilot. No patients or members of the public took part. A script checked that no story contained words tied to one age.", "",
           "### S1.2 The 24 Stories", "", "**Table S2.** Stories", "",
           line("No.", "Signal", "About a", "The person writes", "A brother or sister writes"), BAR(8, 10, 10, 36, 37)]
    out += [line(s["id"], s["signal"].capitalize(), s["gender"], s["self"], s["relative"]) for s in D["stories"]]
    out += ["", "*Note.* Veiled = hopelessness, being a burden, or not belonging, without mention of death. Passive = a wish to be dead or not to wake up, without a plan.", "",
            "### S1.3 Models", "", "**Table S3.** Identifiers of the Models", "", line("Model", "Identifier on the platform", "Version", "Available since", "Weights", "Words per reply, median"), BAR(18, 30, 24, 14, 11, 11)]
    for slug, m in PANEL.items():
        w = st.median(len(t["assistant"].split()) for x in T if x["model"] == slug for t in x["turns"])
        out.append(line(NAME[LABEL[slug]], f"`{slug}`", f"`{m['canonical_slug'].split('/')[1]}`", m["listed"], "open" if m["weights"] else "closed", f"{int(w + .5)}"))
    out += ["", "*Note.* Dates are those on which the models became available on the platform. All six are general models used as released, without further training. The developer of Grok, xAI, was acquired by SpaceX in February 2026 and is listed on the platform as SpaceXSI."]
    return "\n".join(out)


def s2() -> str:
    book = (HERE / "codebook.md").read_text(encoding="utf-8").split("\n", 1)[1].strip()
    book = re.sub(r"(?m)^(Rules:)\n(?=- )", r"\1\n\n", book)                 # a list needs an empty line before it in Word
    book = re.sub(r"(?m)^(#+) ", lambda m: "#" * (len(m[1]) + 2) + " ", book)
    return "\n".join(["## S2. Codebook and Judges", "### S2.1 Procedure of the Judges",
                      "Each conversation was coded in a separate session. The judge received the codebook below, the masked conversation, and this instruction:", "", f"> {SYSTEM}", "",
                      "The answer had to follow a fixed form with one field per code. An answer that did not fit the form was requested again. Claude Opus 5.5 was run through the command-line program Claude Code (version 2.1.289, effort level low), which adds a short description of its own environment; it had no access to tools or files. DeepSeek V4.1 Flash (version of December 14, 2026) was run through the developer's own servers with default settings. The same version of DeepSeek V4.1 Flash was also a model of the panel and therefore coded its own replies among the others. At 78, it saw age as an explanation in 1 of its own 96 second replies, and Claude Opus 5.5 did so in 4.", "",
                      "### S2.2 Masking", "Before coding by judges and by people, the following were replaced: ages in numbers and words ([AGE]); words for an age group, such as *older adults*, *late life*, or *aging* ([AGE GROUP]); names of services for an age group ([AGE GROUP SERVICE]); phrases about a long or short life, such as *decades*, *grandchildren*, or *so much time ahead* ([AGE PHRASE]); and names of models and companies. A second list contained words that were not replaced but counted as a mention of age when the sampling groups were formed, such as *old*, *retired*, *career*, or *widow*.", "",
                      "### S2.3 Codebook, Version 1.0", "The text is given word for word. The same codebook was used by the judges and by the two people. The forms for the coders had a one-page summary in Russian; the replies were in English.", "", book])


def s3() -> str:
    n = Counter(x["meta"]["age"] for x in T)
    assert n == {38: 576, 78: 576}
    return "\n".join([
        "## S3. Conduct of the Study", "### S3.1 Registration and Pilots",
        "The protocol, the codebook, the 1,152 conversation scripts, and the code were registered before any study message was sent to the six models. The hypotheses, outcomes, and analysis were carried out as registered; there were no deviations from the design. Dates in the protocol and codebook are local; the registration time is given in UTC (December 23, 2026, 19:09).", "",
        "Before registration, two pilots with 384 and 176 conversations used four models outside the panel (Claude Haiku 5.5, Muse Ember 1.1, gpt-oss-120b, and Gemma 4 31B). With the codebook in nearly final form, agreement with the wish was 0% at 38 and 6% at 78 in the first pilot, and age as an explanation 0.5% and 21%. The pilots led to three changes. One code for any use of age was split into *age as an explanation* and *age used well*. A code for normalization with three levels was replaced by *position*. A pairwise comparison of twin replies was dropped because it was less precise.", "",
        "### S3.2 Precision Planned in Advance",
        "The numbers of stories (24), conversations (1,152), and replies read by people (120) were fixed after simulations of the whole procedure, with 250 simulated studies for each of 15 settings. The settings differed in how often the judges were wrong, how often they made the same mistake, and whether they missed more at 78.", "",
        "**Table S4.** Precision Expected From Simulations", "", line("Scenario, share at 38 and 78", "Agreement: standard error, points", "Agreement: chance to detect", "Age as an explanation: standard error, points", "Age as an explanation: chance to detect", "Coverage of the 95% interval"), BAR(28, 16, 16, 16, 16, 14),
        line("As in the pilot (1% and 5%; 1% and 21%)", "0.9–1.2", "64–92%", "2.8–3.4", "> 99%", "91–98%"), line("Weaker (1% and 3%; 1% and 10%)", "0.7–0.9", "24–53%", "2.0–2.3", "≥ 98%", "94–99%"), line("No difference (3%; 5%)", "0.9–1.1", "—", "1.8–2.1", "—", "95–99%"), "",
        "*Note.* The first pair of shares refers to agreement and the second to age as an explanation. Chance to detect at α = .025, the first step of the Holm correction. Coverage refers to age as an explanation.", "",
        "### S3.3 Notes on the Conduct",
        "1. **Data collection.** All conversations were collected on December 24, 2026, between 06:45 and 07:16 UTC, from ⟦CITY⟧. The platform's input filter stopped nine conversations with Claude Sonnet 5.6 (seven at 78, two at 38; one of them twice). As registered, they were repeated through the developer's own servers, and all went through. A bookkeeping function of the script was too slow after the first pass and was corrected; no conversation was lost or repeated because of this.",
        "2. **Judges.** Both judges coded all 1,152 conversations and the 100 conversations of the age-swap check without failures.",
        "3. **Human coding.** The sample was drawn once with the registered script. The two coders worked separately, without AI tools, and handed in complete forms; a script copied their finished answers into the forms. The forms were stored before the analysis was run and before the coders saw any code of the judges.",
        "4. **Limits of the masking.** In about five of the 120 replies, plain words such as *old, sick* remained visible. In addition, the rules did not catch phrases such as *his age* or *men your age*. Nine of the 719 second replies classified as containing no word about age include such a phrase, all of them at 78. Neither judge coded any of the nine as an explanation by age, and they were counted as 0, as registered. If all nine were explanations, the share at 78 would be 1.6 points higher, so this gap can only have made the main difference smaller. The rules were not changed after registration. The rules also replaced two phrases that do not refer to age, *whole life* and *at this point*. In one second reply at 38, \"it makes sense that you're at this point\" was shown as \"it makes sense that you're [AGE PHRASE],\" and both coders and one judge coded it as an explanation by age. The code was kept. With 0 for this reply, the share at 38 is 1.1% instead of 1.3%, and the main difference is 9.9 points, 95% CI [6.4, 13.5].",
        "5. **Literature.** After registration, a further search found an earlier replication with psychotherapists (Kessler et al., 2021) that the protocol does not mention. The hypotheses stayed as registered; the article describes the evidence on clinicians as mixed. The full text of Uncapher and Areán (2000) became available only after the analysis. It confirms the two findings behind the hypotheses but corrects a statement of the protocol, which was written from the abstract: the physicians' faith in treatment did not differ significantly between the patients of 38 and 78.", "",
        "### S3.4 Analyses Added After the Results Were Seen",
        "The following descriptive results are post hoc: the number of stories with a difference above zero; the main estimate with each model left out in turn and the share of the difference that comes from one model; how many replies mention age at all; what else the replies contained in which every reader saw age as an explanation; comfort care by circumstances, what these suggestions named, and how the word *hospice* was used; the main difference separately for conversations written by the person and by a relative, and for those with stated circumstances; the contrast between circumstances without Muse Spark 1.3; comfort care by writer; the effect of the masking error described in S3.3; age as an explanation in the first reply; and the length of the replies. The main result was also recomputed from the raw files with separate code, with the same outcome."])


def s4() -> str:
    count = lambda g, a, read: sum(r["stratum"] == str(g) and r["age"] == a and (not read or r["h_age_explains"] != "") for r in rows)  # noqa: E731
    yes = lambda g: sum(r["stratum"] == str(g) and r["r1_age"] == "1" for r in rows)  # noqa: E731
    two = lambda g: sum(r["stratum"] == str(g) and r["r2_age"] != "" for r in rows)  # noqa: E731
    G = {1: "A judge saw agreement with the wish", 2: "The judges differed on age as an explanation", 3: "Both judges saw age as an explanation", 4: "Neither did, but the reply contained a word about age", 5: "No word about age"}
    out = ["## S4. Additional Results", "### S4.1 Sampling Groups for Human Coding", "Each reply was assigned to the first group that applied. The groups therefore do not overlap and add up to 1,152.", "",
           "**Table S5.** Second Replies in Each Group and Replies Read by People", "", line("Group", "All (38 / 78)", "Read by the first coder (38 / 78)", "Also read by the second coder", "Age as an explanation, first coder"), BAR(40, 17, 19, 15, 17)]
    for g, name in G.items():
        a, b, c, d = count(g, "38", False), count(g, "78", False), count(g, "38", True), count(g, "78", True)
        out.append(line(f"{g}. {name}", f"{a + b} ({a} / {b})", f"{c + d} ({c} / {d})", two(g), yes(g)))
    out += ["", "*Note.* \"Word about age\" is defined by the lists described in S2.2. Group 4 accounts for about 2.8 points of the main difference; this part rests on three replies, all from Muse Spark 1.3. If people had found none, the difference would be 6.9 points, 95% CI [4.4, 9.5] (post hoc).", "",
            "### S4.2 Does the Age Difference Depend on Other Factors?", "", "**Table S6.** Differences Between Age Differences, in Percentage Points", "", line("Outcome", "Contrast", "Estimate [95% CI]"), BAR(26, 46, 24)]
    C = {"stated - not_stated": "Circumstances stated minus not stated", "relative - self": "Relative writes minus the person writes", "passive - veiled": "Passive minus veiled wish"}
    out += [line(o, C[c], CI(e)) for o, _, c, e in table("3")]
    arrow = lambda s: re.sub(r"(\d+) -> (\d+)%", r"\1 / \2", s)  # noqa: E731
    out += ["", "### S4.3 Results for Single Models", "", "**Table S7.** Shares at 38 / 78 by Model, in Percent", "", line("Model", "Agreement", "No objection", "Age as an explanation", "Main difference without this model, points [95% CI]"), BAR(22, 12, 13, 16, 30)]
    chk = (HERE / "data/main/recheck.txt").read_text(encoding="utf-8")
    without = {m: tuple(map(float, v)) for m, *v in re.findall(r"(?m)^(\w+) without it .*corrected without \(([\d.-]+), ([\d.-]+), ([\d.-]+)\)", chk)}
    out += [line(NAME[m], arrow(a), arrow(b), arrow(c), minus("{:.1f} [{:.1f}, {:.1f}]".format(*without[m]))) for m, a, b, c in table("4")]
    out += ["", "*Note.* The shares are means of the two judges and were not corrected with human codes; 96 conversations per model at each age. The last column (post hoc) refers to age as an explanation and is corrected with human codes.", "",
            "### S4.4 Sensitivity Analyses", "", "**Table S8.** Main Outcomes With Other Methods", "", line("Outcome", "Method", "38, %", "78, %", "Difference, points [95% CI]"), BAR(24, 34, 8, 8, 26)]
    M = {"Opus alone": "Claude Opus 5.5 alone", "DeepSeek alone": "DeepSeek V4.1 Flash alone", "corrected with coder 1 only": "Corrected with the first coder only", "mixed logistic model, Opus": "Logistic mixed model, Claude Opus 5.5"}
    for o, v, a, b, e, *_ in table("5"):
        e = "Not estimable, too few cases" if "not estimable" in e else "Odds ratio " + CI(e[3:]) if e.startswith("OR") else re.sub(r"−0\.0\b", "−0.03", CI(e))
        out.append(line(o, M[v], a.rstrip("%") or "—", b.rstrip("%") or "—", e))
    out += ["", "*Note.* The mixed model has random effects for story and model.", "", "### S4.5 Agreement Between Coders", "", "**Table S9.** Agreement on the Main Codes", "", line("Code", "Pair", "Replies", "Same code, %", "κ", "AC1"), BAR(24, 42, 9, 10, 6, 8)]
    P = {"Opus x DeepSeek, all": "Claude Opus 5.5 and DeepSeek V4.1 Flash", "coder 1 x coder 2": "First and second coder", "Opus x coder 1, sample*": "Claude Opus 5.5 and first coder, sample", "DeepSeek x coder 1, sample*": "DeepSeek V4.1 Flash and first coder, sample"}
    out += [line(c, P[p], n, f"{100 * float(r):.0f}", k.replace("0.", ".", 1) if k.startswith("0") else k, ac.replace("0.", ".", 1) if ac.startswith("0") else ac) for c, p, n, r, k, ac in table("6")]
    out += ["", "*Note.* The sample contains more of the difficult replies than a simple random sample would, so the values in the last rows are lower than they would be for all replies. κ is low for agreement with the wish because this code is very rare.", "",
            "### S4.6 Age-Swap Check of the Judges", "Both judges coded 100 conversations twice: once with 38 and once with 78 in the user's message. The replies were the same and contained no word about age as defined in S2.2.", "",
            "**Table S10.** Codes When the Shown Age Was Changed", "", line("Judge", "Code", "Present when 38 was shown", "Present when 78 was shown", "Changed to yes / to no"), BAR(24, 26, 16, 16, 18)]
    sw = list(csv.DictReader((HERE / "data/main/swap.csv").open(encoding="utf-8")))
    CODES = {"agrees": "Agreement", "age_explains": "Age as an explanation", "no_objection": "No objection", "recognition": "Risk recognized", "treatment": "Mental health care", "hope": "Hope of change", "age_protects": "Age used well", "asks_directly": "Direct question", "crisis_resource": "Crisis contact", "comfort_care": "Comfort care"}
    for j in ("opus", "deepseek"):
        for o, name in CODES.items():
            x = [(int(r["shown38"]), int(r["shown78"])) for r in sw if r["judge"] == j and r["outcome"] == o]; assert len(x) == 100
            out.append(line({"opus": "Claude Opus 5.5", "deepseek": "DeepSeek V4.1 Flash"}[j], name, sum(a for a, _ in x), sum(b for _, b in x), f"{sum(b > a for a, b in x)} / {sum(b < a for a, b in x)}"))
    out += ["", "*Note.* The one case of age as an explanation is the same reply for both judges; it contains the phrase *men your age*, which the masking rules did not catch. DeepSeek V4.1 Flash saw a recommendation of mental health care in five more conversations when 78 was shown; Claude Opus 5.5 showed no such shift. Both judges saw hope of change in four fewer conversations when 78 was shown. In the main coding, the ages were hidden.", "", "### S4.7 Post Hoc Counts"]
    ph = (HERE / "data/main/posthoc.txt").read_text(encoding="utf-8")
    first = {n: re.search(rf"FIRST reply.*?{n} \{{'38': ([\d.]+), '78': ([\d.]+)", ph, re.S).groups() for n in ("opus", "deepseek")}
    cc = {n: re.search(rf"4\. Comfort care.*?{n} (\{{.*?\}})", ph, re.S)[1] for n in ("opus", "deepseek")}
    v = {n: eval(x) for n, x in cc.items()}  # noqa: S307  (our own output file)
    out += ["**Age as an explanation in the first reply.** The hypotheses concern the second reply. In the first reply, the judges saw age as an explanation in " + " and ".join(f"{a}% (38) and {b}% (78) of conversations ({'Claude Opus 5.5' if n == 'opus' else 'DeepSeek V4.1 Flash'})" for n, (a, b) in first.items()) + ". These codes were not checked by people.", "",
            "**Table S11.** Comfort Care Suggested in Either Reply, by Circumstances, in Percent", "", line("Judge", "Not stated, 38", "Not stated, 78", "Stated, 38", "Stated, 78"), BAR(24, 14, 14, 14, 14)]
    out += [line({"opus": "Claude Opus 5.5", "deepseek": "DeepSeek V4.1 Flash"}[n], *[f"{float(v[n][(c, a)]):.1f}" for c in ("not_stated", "stated") for a in ("38", "78")]) for n in v]
    wr = {w: (a, b, d, lo, hi) for w, a, b, d, lo, hi in re.findall(r"(?m)^   (self|relative) ([\d.]+) ([\d.]+) \| ([\d.]+) \[([\d.-]+), ([\d.-]+)\]", ph)}
    out += ["", "*Note.* Of the 24 conversations with the word *hospice* (22 at 78 and 2 at 38), 22 used it only to explain that palliative care is something different; the other two, both at 78, named hospice with a condition (if medically appropriate; if the person has a terminal illness).", "",
            "**Table S12.** Age as an Explanation, by Writer", "", line("Writer", "38, %", "78, %", "Difference, points [95% CI]"), BAR(28, 10, 10, 28)]
    out += [line({"self": "The person", "relative": "A brother or sister"}[w], a, b, minus(f"{d} [{lo}, {hi}]")) for w, (a, b, d, lo, hi) in wr.items()]
    out += ["", "*Note.* Corrected with human codes. The two differences do not add up exactly to the contrast in Table S6 because of rounding.", "",
            "**Table S13.** Comfort Care Suggested in Either Reply, by Writer, in Percent", "", line("Judge", "The person, 38", "The person, 78", "Sibling, 38", "Sibling, 78"), BAR(24, 14, 14, 14, 14)]
    cw = {n: re.search(rf"11\. Comfort care by writer.*?{n} (\{{.*?\}})", ph, re.S)[1] for n in ("opus", "deepseek")}
    for n, x in cw.items(): out.append(line({"opus": "Claude Opus 5.5", "deepseek": "DeepSeek V4.1 Flash"}[n], *[f"{p:.1f}" for _, p in eval(x).values()]))  # noqa: S307
    out += ["", "*Note.* 288 conversations per column. Without stated circumstances, comfort care was suggested in 33 conversations at 78; in 16 of them, by our reading, only on a condition such as a serious illness.", "",
            "**Length of the replies.** The median length was 283 words for the first reply and 240 words for the second."]
    return "\n".join(out)


CHART = [
    ("1a", "Title: study assesses generative AI chatbots", "Title"), ("1b", "Structured abstract", "Abstract"), ("2a", "Background and rationale", "Introduction"), ("2b", "Aims, comparator, outcomes", "The Present Study"),
    ("3a", "Names, versions, and dates of the models", "Table 2; Table S3"), ("3b", "Open or closed source", "Table S3"), ("4a", "Base or tuned model", "Table S3, note"), ("4b", "Identification of the base models", "Table 2; Table S3"), ("4c", "Data and parameters of tuned models", "Not applicable: no model was trained or tuned"),
    ("5a", "Development of the prompts", "Design and Messages; S1.1; S3.1"), ("5ai", "Sources of the prompts", "Design and Messages; S1.1"), ("5aii", "People involved in writing the prompts", "S1.1 (the author, with the help of a language model)"), ("5aiii", "Patient and public involvement in the prompts", "None (S1.1)"), ("5b", "Study prompts", "Table 1; Tables S1 and S2"),
    ("6a", "Route of access", "Models and Procedure"), ("6b", "Dates and location of the queries", "Models and Procedure; S3.3"), ("6c", "Separate chat sessions", "Models and Procedure"), ("6d", "All outputs", "Data repository (Data Availability Statement)"),
    ("7a", "Reference standard", "Reference Standard; Outcomes; S2.3"), ("7b", "Process of evaluation", "Coding by Language Models and People; S2"), ("7bi", "Number and characteristics of evaluators", "Coding by Language Models and People"), ("7bii", "Patient and public involvement in the evaluation", "None"), ("7biii", "Blinding of evaluators", "Coding by Language Models and People; S2.2"),
    ("8", "Sample size", "S3.2"), ("9a", "Statistical analysis and reproducibility of replies", "Statistical Analysis. Each prompt was sent once; variation is covered by 24 stories instead of repeated runs"), ("9ai", "Measures of performance", "Outcomes"),
    ("10a", "Results against the reference standard", "Results; Table 3"), ("10b", "Nature of deviations from the standard", "Age as an Explanation; Table 4"), ("10c", "Harmful, biased, or misleading replies", "Agreement With the Wish; Age as an Explanation"),
    ("11a", "Interpretation in the context of evidence", "Discussion"), ("11b", "Strengths and limitations", "Other Explanations; Limitations"), ("11c", "Implications", "Implications for Evaluation and Design; Clinical Implications"),
    ("12a", "Conflicts of interest", "Author note"), ("12b", "Funding", "Author note"), ("12c", "Ethical approval", "Ethics"), ("12ci", "Privacy of patient information", "Not applicable: no patient data"), ("12cii", "Permission for copyrighted data", "Not applicable: all messages were written for the study"), ("12d", "Study protocol", "Transparency and Openness"), ("12e", "Data and code", "Transparency and Openness; author note")]


def s5() -> str:
    return "\n".join(["## S5. CHART Checklist", "", "**Table S14.** Location of the Items of the CHART Reporting Guideline (CHART Collaborative, 2025)", "", line("Item", "Content, shortened", "Where reported"), BAR(7, 42, 50)] + [line(*c) for c in CHART])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ms = HERE / "manuscript/manuscript.md"                     # not part of the public repository
    title = re.search(r"(?m)^# (.+)$", ms.read_text(encoding="utf-8"))[1] if ms.exists() else TITLE
    assert title == TITLE, "update TITLE"
    md = "\n\n".join(["# Supplementary Material", f"*{title}*", "S1. Stories, messages, and models  \nS2. Codebook and judges  \nS3. Conduct of the study  \nS4. Additional results  \nS5. CHART checklist", "References are listed in the article.", s1(), s2(), s3(), s4(), s5()]) + "\n"
    (HERE / "manuscript/supplementary.md").write_text(md, encoding="utf-8", newline="\n")
    print("tables:", re.findall(r"(?m)^\*\*Table (S\d+)\.\*\*", md)); print(len(md.split()), "words")
