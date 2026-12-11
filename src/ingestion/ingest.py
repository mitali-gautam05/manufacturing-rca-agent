"""Embed every synthetic document and store it in Qdrant."""
import json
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

points = []
for i, (path, text, vec) in enumerate(zip(files, texts, vectors)):
    rel = path.relative_to(DOCS).as_posix()
    meta = manifest[rel]
    points.append(
        PointStruct(
            id=i,
            vector=vec.tolist(),
            payload={"path": rel, "case_id": meta["case_id"], "role": meta["role"], "text": text},
        )
    )
client.upsert(COLLECTION, points)
print(f"Ingested {len(points)} documents into '{COLLECTION}'")