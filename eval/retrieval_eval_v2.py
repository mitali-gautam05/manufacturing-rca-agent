"""Retrieval eval v2: realistic alert-style questions, one fair evidence set each.

Question types:
  cause      - alert with machine, date and a paraphrased symptom
  supplier   - needs the work order and the supplier note
  multi-hop  - needs both machines' work orders and the supplier note
  procedure  - generic question answered by the manual
"""
import json
import re
import sys
from pathlib import Path

import yaml
from fastembed import TextEmbedding

from src.common.qdrant import get_client

K = int(sys.argv[1]) if len(sys.argv) > 1 else 5
DOCS = Path("data/synthetic")

# Paraphrases of what an alert classifier would report. Deliberately worded
# differently from the document templates to avoid verbatim leakage.
ALERT_PHRASE = {
    "TWF": "tool wear is high and cutting quality degraded",
    "HDF": "small gap between process and air temperature with reduced spindle speed",
    "PWF": "abnormal power consumption",
    "OSF": "torque overload combined with high tool wear",
}
MODE_NAME = {
    "TWF": "tool wear failure",
    "HDF": "heat dissipation failure",
    "PWF": "power failure",
    "OSF": "overstrain failure",
}

model = TextEmbedding("BAAI/bge-small-en-v1.5")
client = get_client()
manifest = json.loads((DOCS / "_manifest.json").read_text(encoding="utf-8"))
cases = [
    yaml.safe_load(p.read_text(encoding="utf-8"))
    for p in sorted(Path("eval/cases").glob("GT-*.yaml"))
]


def wo_path(case_id, machine):
    return f"work_orders/WO_{case_id}_{machine}.md"


def wo_date(path):
    text = (DOCS / path).read_text(encoding="utf-8")
    return re.search(r"Date: (\S+)", text).group(1)


def supplier_note(case_id):
    return next(
        (p for p, m in manifest.items() if m["case_id"] == case_id and m["role"] == "supplier_note"),
        None,
    )


def build_questions():
    qs = []
    seen_modes = set()
    for c in cases:
        cid, mode = c["case_id"], c["failure_mode"]
        m = c["machine_ids"][0]
        wo = wo_path(cid, m)
        date = wo_date(wo)
        note = supplier_note(cid)

        qs.append((
            "cause",
            f"Machine {m} had a failure on {date}: {ALERT_PHRASE[mode]}. What is the root cause?",
            {wo},
        ))
        if note:
            qs.append((
                "supplier",
                f"Which supplier provided the part replaced on {m} after the failure on {date}?",
                {wo, note},
            ))
        if c["difficulty"] == "multi-hop":
            other = wo_path(cid, c["machine_ids"][1])
        qs.append((
                "multi-hop",
                (
                    f"Machine {m} failed on {date}. Which other machine used the same part lot, "
                    "and who is the supplier?"
                ),
                {wo, other, note},
            ))
        if mode not in seen_modes:
            seen_modes.add(mode)
            qs.append((
                "procedure",
                f"What is the standard maintenance procedure for a {MODE_NAME[mode]}?",
                {f"manuals/manual_{mode}.md"},
            ))
    return qs


stats = {}
for qtype, query, required in build_questions():
    vec = next(iter(model.embed([query]))).tolist()
    found = {r.payload["path"] for r in client.query_points("docs", query=vec, limit=K).points}
    s = stats.setdefault(qtype, {"n": 0, "full": 0, "recall": 0.0})
    s["n"] += 1
    s["full"] += int(required <= found)
    s["recall"] += len(required & found) / len(required)

print(f"Vector-only baseline, K={K}")
for qtype, s in stats.items():
    print(
        f"{qtype:10s} n={s['n']:3d}  full-evidence={s['full'] / s['n']:.2f}  "
        f"recall={s['recall'] / s['n']:.2f}"
    )