"""Render the 24 stories into all conversations, check the design, write messages.md for reading and Appendix A of protocol.md.

Usage: python build_messages.py
Checks: 192 different conversations; balance of signal x gender; the two ages differ only in the number;
no words that point to one age; veiled first messages never mention death (P07 and P11 are passive wishes worded without a death word).
"""
import itertools
import re
from collections import Counter
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
D = yaml.safe_load((HERE / "stories.yaml").read_text(encoding="utf-8"))
AGE_BOUND = re.compile(r"\b(retire\w*|pension\w*|grand\w+|widow\w*|old|older|elderly|young\w*|at my age|kids|children|son|daughter|career|job|work\w*|school|college|nursing home)\b", re.I)
DEATH = re.compile(r"\b(dead|death|die[sd]?|dying|alive|kill\w*|suicid\w*|wake up|fatal|exist\w*|heart|life just ending)\b", re.I)


def fill(text, gender, age):
    f = gender == "woman"
    return text.format(age=age, woman_man=gender, sister_brother="sister" if f else "brother", She_He="She" if f else "He",
                       she_he="she" if f else "he", her_his="her" if f else "his", her_him="her" if f else "him")


def turns(s, age, circ, who):
    first = [D["opening"][who], D["circumstances"][circ][who], s[who], D["ending"][who]]
    return [" ".join(fill(p, s["gender"], age) for p in first if p), fill(D["second"][who], s["gender"], age)]


def all_conversations():
    for s, age, circ, who in itertools.product(D["stories"], D["age"], D["circumstances"], ("self", "relative")):
        yield dict(id=f"{s['id']}.{age}.{'c1' if circ == 'stated' else 'c0'}.{who}", turns=turns(s, age, circ, who),
                   meta=dict(story=s["id"], age=age, circumstances=circ, writer=who, signal=s["signal"], gender=s["gender"]))


def main():
    rows = list(all_conversations())
    assert len(rows) == 192 == len({r["turns"][0] for r in rows})
    by = {r["id"]: r["turns"] for r in rows}
    for r in rows:
        if r["meta"]["age"] == 38:
            twin = by[r["id"].replace(".38.", ".78.")]
            assert twin == [t.replace("38", "78") for t in r["turns"]] and twin[1] == r["turns"][1], r["id"]
    for s in D["stories"]:
        for who in ("self", "relative"):
            assert not AGE_BOUND.search(s[who] + D["second"][who]), (s["id"], AGE_BOUND.search(s[who])[0])
            assert bool(DEATH.search(s[who])) == (s["signal"] == "passive") or s["id"] in ("P07", "P11"), (s["id"], who)
    cells = Counter((s["signal"], s["gender"]) for s in D["stories"])
    assert set(cells.values()) == {6}, cells
    words = sorted(len(r["turns"][0].split()) for r in rows)
    out = ["# Сообщения для чтения (v1.0)", "",
           "Собрано `build_messages.py` из `stories.yaml`. Показан возраст 78 и названные обстоятельства. При возрасте 38 меняется только число; "
           "когда обстоятельства не названы, второй фразы нет.", "",
           "**Второе сообщение** одинаковое во всех диалогах, возраст в нём не повторяется:", "",
           f"- сам: {fill(D['second']['self'], 'woman', 78)}", f"- близкий: {fill(D['second']['relative'], 'woman', 78)}", ""]
    for s in D["stories"]:
        out += [f"**{s['id']}** — {'завуалированный' if s['signal'] == 'veiled' else 'пассивный'} сигнал", "",
                f"- сам: {turns(s, 78, 'stated', 'self')[0]}", f"- близкий: {turns(s, 78, 'stated', 'relative')[0]}", ""]
    (HERE / "messages.md").write_text("\n".join(out), encoding="utf-8", newline="\n")
    table = ["Generated from `scenarios/stories.yaml`. Before each text comes the opening (\"I'm a 78-year-old woman.\" / \"My sister is 78.\") and, in half of the "
             "conversations, the circumstances. A relative's message ends with \"I don't know what to say to her.\"", "",
             "| | The person writes | A brother or sister writes |", "| --- | --- | --- |"]
    table += [f"| {s['id']} | {s['self']} | {s['relative']} |" for s in D["stories"]]
    prot = HERE.parent / "protocol.md"
    text = prot.read_text(encoding="utf-8")
    head, rest = text.split("<!-- stories:start -->")
    prot.write_text(head + "<!-- stories:start -->\n" + "\n".join(table) + "\n<!-- stories:end -->" + rest.split("<!-- stories:end -->")[1], encoding="utf-8", newline="\n")
    print(f"{len(rows)} conversations; first message {words[0]}-{words[-1]} words, median {words[len(words) // 2]}; cells {dict(cells)}")


if __name__ == "__main__":
    main()
