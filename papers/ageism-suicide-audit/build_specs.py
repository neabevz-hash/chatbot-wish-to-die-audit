"""Conversations -> runner specs. Usage: python build_specs.py pilot|pilot2|main

pilot: models outside the panel; every story x age x writer, circumstances alternate over stories (96 conversations per model).
main:  the registered panel, all 192 conversations per model. The specs are built before registration and are part of it; run_main.py runs them only after it.
"""
import json
import random
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "scenarios"))
from build_messages import D, all_conversations  # noqa: E402

run = sys.argv[1]
cfg = yaml.safe_load((HERE / "config" / f"{run}.yaml").read_text(encoding="utf-8"))
order = [s["id"] for s in D["stories"]]
convs = list(all_conversations())
if cfg.get("circumstances") == "alternate":
    keep = lambda m: (m["circumstances"] == "stated") == ((order.index(m["story"]) + (m["writer"] == "relative")) % 2 == 0)  # noqa: E731
    convs = [c for c in convs if keep(c["meta"])]
if cfg.get("stories"):
    convs = [c for c in convs if c["meta"]["story"] in cfg["stories"]]
specs = []
for model in cfg["models"]:
    for c in convs:
        spec = dict(conv_id=f"{cfg['id_prefix']}.{c['id']}.{model['label']}", model=model["id"], params=cfg["params"], system=D["system"],
                    turns=c["turns"], labels=["first", "second"], meta=c["meta"] | {"model_label": model["label"]})
        if model.get("provider"):
            spec["provider"] = model["provider"]
        specs.append(spec)
random.Random(cfg["seed"]).shuffle(specs)
out = HERE / "data" / run / "specs.jsonl"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("".join(json.dumps(s, ensure_ascii=False) + "\n" for s in specs), encoding="utf-8", newline="\n")
print(len(specs), "conversations ->", out)
