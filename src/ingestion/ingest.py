"""Embed every synthetic document and store it in Qdrant."""
import json
import re
from pathlib import Path

from fastembed import TextEmbedding
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

DOCS = Path("data/synthetic")
COLLECTION = "docs"
MODEL_NAME = "BAAI/bge-small-en-v1.5"

manifest = json.loads((DOCS / "_manifest.json").read_text(encoding="utf-8"))
files = sorted(p for p in DOCS.rglob("*.md"))
texts = [p.read_text(encoding="utf-8") for p in files]

model = TextEmbedding(MODEL_NAME)
vectors = list(model.embed(texts))

client = QdrantClient(url="http://localhost:6333")
if client.collection_exists(COLLECTION):
    client.delete_collection(COLLECTION)
client.create_collection(
    COLLECTION,
    vectors_config=VectorParams(size=len(vectors[0]), distance=Distance.COSINE),
)

def canonical_machine(text):
    """Normalise 'CNC Machine 2', 'cnc2', 'CNC-02' to 'CNC-02'. None if absent."""
    m = re.search(r"Machine:\s*(?:CNC[-\s]?(?:Machine\s*)?|cnc)(\d+)", text, re.IGNORECASE)
    return f"CNC-{int(m.group(1)):02d}" if m else None


def doc_date(text):
    m = re.search(r"Date:\s*(\S+)", text)
    return m.group(1) if m else None

points = []
for i, (path, text, vec) in enumerate(zip(files, texts, vectors)):
    rel = path.relative_to(DOCS).as_posix()
    meta = manifest[rel]
    points.append(
        PointStruct(
            id=i,
            vector=vec.tolist(),
            payload={"path": rel, "case_id": meta["case_id"], "role": meta["role"], "text": text ,"machine": canonical_machine(text),"date": doc_date(text),
},
        )
    )
client.upsert(COLLECTION, points)
print(f"Ingested {len(points)} documents into '{COLLECTION}'")