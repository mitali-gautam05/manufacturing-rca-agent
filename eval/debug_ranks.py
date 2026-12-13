"""Show the rank of each expected document under three query variants."""
import re
import sys
from pathlib import Path

import yaml
from fastembed import TextEmbedding

from src.common.qdrant import get_client

DOCS = Path("data/synthetic")
model = TextEmbedding("BAAI/bge-small-en-v1.5")
client = get_client()


def ranking(query):
    vec = next(iter(model.embed([query]))).tolist()
    return [r.payload["path"] for r in client.query_points("docs", query=vec, limit=140).points]


def rank_of(path, ranked):
    return ranked.index(path) + 1 if path in ranked else None


for cid in sys.argv[1:] or ["GT-001", "GT-020"]:
    case = yaml.safe_load(Path(f"eval/cases/{cid}.yaml").read_text(encoding="utf-8"))
    m = case["machine_ids"][0]
    wo_rel = f"work_orders/WO_{cid}_{m}.md"
    manual_rel = f"manuals/manual_{case['failure_mode']}.md"
    wo_text = (DOCS / wo_rel).read_text(encoding="utf-8")
    symptom = re.search(r"Reported symptom: (.*)", wo_text).group(1)
    written_machine = re.search(r"Machine: (.*)", wo_text).group(1)

    variants = {
        "A current (machine only)": f"Machine {m} raised a failure alert. What is the root cause and the fix?",
        "B + symptom": f"Machine {m} failure alert. Symptom: {symptom}. What is the root cause and the fix?",
        "C + symptom + machine as written in doc": (
            f"Machine {written_machine} failure alert. Symptom: {symptom}. What is the root cause and the fix?"
        ),
    }
    print(f"\n{cid}  machine={m}  (written in doc as: {written_machine})")
    for name, query in variants.items():
        ranked = ranking(query)
        print(f"  {name:45s} work_order rank={rank_of(wo_rel, ranked)}  manual rank={rank_of(manual_rel, ranked)}")