"""Retrieval eval v1: each question has its own required evidence documents."""
import json
from pathlib import Path

import yaml
from fastembed import TextEmbedding

from src.common.qdrant import get_client

K = 5
model = TextEmbedding("BAAI/bge-small-en-v1.5")
client = get_client()
manifest = json.loads(Path("data/synthetic/_manifest.json").read_text(encoding="utf-8"))
cases = [
    yaml.safe_load(p.read_text(encoding="utf-8"))
    for p in sorted(Path("eval/cases").glob("GT-*.yaml"))
]


def supplier_note(case_id):
    return next(
        (p for p, m in manifest.items() if m["case_id"] == case_id and m["role"] == "supplier_note"),
        None,
    )


def questions(case):
    cid, m = case["case_id"], case["machine_ids"][0]
    wo = f"work_orders/WO_{cid}_{m}.md"
    manual = f"manuals/manual_{case['failure_mode']}.md"
    qs = [("cause", f"Machine {m} raised a failure alert. What is the root cause and the fix?", {wo, manual})]
    note = supplier_note(cid)
    if note:
        qs.append(("supplier", f"Which supplier provided the part that was replaced on {m}?", {wo, note}))
    if case["difficulty"] == "multi-hop":
        other = case["machine_ids"][1]
        qs.append((
            "multi-hop",
            f"Which other machine used the same part lot as {m}, and who is the supplier?",
            {wo, f"work_orders/WO_{cid}_{other}.md", note},
        ))
    return qs


stats = {}
for case in cases:
    for qtype, query, required in questions(case):
        vec = next(iter(model.embed([query]))).tolist()
        found = {r.payload["path"] for r in client.query_points("docs", query=vec, limit=K).points}
        s = stats.setdefault(qtype, {"n": 0, "full": 0, "recall": 0.0})
        s["n"] += 1
        s["full"] += int(required <= found)
        s["recall"] += len(required & found) / len(required)

print(f"K={K}")
for qtype, s in stats.items():
    print(f"{qtype:10s} n={s['n']:3d}  full-evidence={s['full'] / s['n']:.2f}  recall={s['recall'] / s['n']:.2f}")