"""Create a Qdrant client: a real server if QDRANT_URL is set, otherwise local files."""
import os

from qdrant_client import QdrantClient


def get_client() -> QdrantClient:
    url = os.getenv("QDRANT_URL")
    if url:
        return QdrantClient(url=url)
    return QdrantClient(path="data/qdrant_local")