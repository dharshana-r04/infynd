import os
import uuid

import chromadb

from backend.config import CHROMA_PATH


os.makedirs(CHROMA_PATH, exist_ok=True)
_CLIENT = chromadb.PersistentClient(path=CHROMA_PATH)


def _collection_name(agent_id: str) -> str:
    return f"agent_{agent_id.replace('-', '_')}"


def _get_collection(agent_id: str):
    return _CLIENT.get_or_create_collection(name=_collection_name(agent_id))


def add_documents(agent_id: str, chunks: list[str], embeddings: list[list[float]], metadatas: list[dict]) -> int:
    if not chunks:
        return 0
    if not (len(chunks) == len(embeddings) == len(metadatas)):
        raise ValueError("chunks, embeddings, and metadatas must have equal length")

    collection = _get_collection(agent_id)
    ids = [str(uuid.uuid4()) for _ in chunks]
    collection.add(ids=ids, documents=chunks, embeddings=embeddings, metadatas=metadatas)
    return len(chunks)


def query(agent_id: str, query_embedding: list[float], n_results: int = 5) -> list[str]:
    collection = _get_collection(agent_id)
    results = collection.query(query_embeddings=[query_embedding], n_results=n_results)
    documents = results.get("documents", [])
    if not documents:
        return []
    return [str(doc) for doc in documents[0] if doc]


def delete_collection(agent_id: str) -> None:
    _CLIENT.delete_collection(name=_collection_name(agent_id))
