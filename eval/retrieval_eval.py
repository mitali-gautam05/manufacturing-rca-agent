"""Baseline retrieval evaluation: vector-only search against ground truth cases."""
import json
from pathlib import Path

import yaml
from fastembed import TextEmbedding
from qdrant_client import QdrantClient

K = 5
model = TextEmbedding("BAAI/bge-small-en-v1.5")
client = QdrantClient(url="http://localhost:6333")
manifest = json.loads(Path("data/synthetic/_manifest.json").read_text(encoding="utf-8"))
cases = [yaml.safe_load(p.read_text(encoding="utf-8")) for p in sorted(Path("eval/cases").glob("GT-*.yaml"))]


def relevant_paths(case):
    """Documents that carry evidence for this case."""
    paths = {p for p, m in manifest.items() if m["case_id"] == case["case_id"] and m["role"] != "manual"}
    paths.add(f"manuals/manual_{case['failure_mode']}.md")
    return paths


def build_query(case):
    s = case["sensor_signature"]
    return (
        f"Machine {case['machine_ids'][0]} failure alert: tool wear {s['tool_wear']} min, "
        f"torque {s['torque']} Nm, rpm {s['rpm']}. What is the root cause?"
    )


hits, recalls, multi_full = [], [], []
for case in cases:
    vec = next(iter(model.embed([build_query(case)]))).tolist()
    found = {r.payload["path"] for r in client.query_points("docs", query=vec, limit=K).points}
    rel = relevant_paths(case)
    got = found & rel
    hits.append(1 if got else 0)
    recalls.append(len(got) / len(rel))
    if case["difficulty"] == "multi-hop":
        multi_full.append(1 if rel <= found else 0)

n = len(cases)
print(f"Cases: {n}, K={K}")
print(f"Hit@{K} (at least one relevant doc): {sum(hits) / n:.2f}")
print(f"Mean recall@{K} of relevant docs:     {sum(recalls) / n:.2f}")
if multi_full:
    print(f"Multi-hop cases with ALL evidence retrieved: {sum(multi_full)}/{len(multi_full)}")