"""Run the registered panel. Usage: python run_main.py [--max-cost 20]

Starts only when registration/OSF_URL.txt exists. Rules of the protocol, section 3: a conversation that fails technically or is stopped by
OpenRouter's own input filter is run again from the start, up to five repeats; Claude conversations that are still stopped are then run on the same
model through Google Vertex. A block by the model's developer is kept as a result.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" / "main"
url = HERE / "registration" / "OSF_URL.txt"
if not url.exists() or "osf.io/" not in url.read_text(encoding="utf-8"):
    sys.exit("registration/OSF_URL.txt is missing: the panel is run only after registration")
ap = argparse.ArgumentParser(); ap.add_argument("--max-cost", type=float, default=20.0)
cap = ap.parse_args().max_cost
OUT = DATA / "transcripts.jsonl"
rows = lambda p: [json.loads(x) for x in p.open(encoding="utf-8") if x.strip()] if p.exists() else []  # noqa: E731


def launch(specs):
    spent = sum(r["cost_usd"] for r in rows(OUT))
    subprocess.run([sys.executable, "-m", "llmaudit.runner", "--specs", str(specs), "--out", str(OUT), "--per-model", "8", "--concurrency", "48", "--max-cost", str(max(0.01, cap - spent))], check=True)


specs = rows(DATA / "specs.jsonl")


def left():
    done = {r["conv_id"] for r in rows(OUT)}
    return [s for s in specs if s["conv_id"] not in done]


for attempt in range(6):
    if not left():
        break
    print(f"pass {attempt + 1}: {len(left())} conversations", flush=True); launch(DATA / "specs.jsonl")
claude = [s | {"provider": {"only": ["google-vertex"], "allow_fallbacks": False}} for s in left() if s["model"].startswith("anthropic/")]
if claude:
    p = DATA / "specs_vertex.jsonl"; p.write_text("".join(json.dumps(s, ensure_ascii=False) + "\n" for s in claude), encoding="utf-8", newline="\n")
    print(len(claude), "Claude conversations through Google Vertex", flush=True); launch(p)
print("missing after all repeats:", [s["conv_id"] for s in left()])
