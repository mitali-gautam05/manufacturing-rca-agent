"""Print what the retriever returns for one case, next to what the eval expects."""
import sys
from pathlib import Path

import yaml
from fastembed import TextEmbedding

from src.common.qdrant import get_client

cid = sys.argv[1] if len(sys.argv) > 1 else "GT-001"
case = yaml.safe_load(Path(f"eval/cases/{cid}.yaml").read_text(encoding="utf-8"))
m = case["machine_ids"][0]
query = f"Machine {m} raised a failure alert. What is the root cause and the fix?"

model = TextEmbedding("BAAI/bge-small-en-v1.5")
vec = next(iter(model.embed([query]))).tolist()
client = get_client()

print("QUERY:", query)
print("EXPECTED:", f"work_orders/WO_{cid}_{m}.md", f"manuals/manual_{case['failure_mode']}.md")
print("TOP 10:")
for r in client.query_points("docs", query=vec, limit=10).points:
    print(f"  {r.score:.3f}  {r.payload['path']}")