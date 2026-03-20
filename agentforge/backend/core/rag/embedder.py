try:
    from langchain_ollama import OllamaEmbeddings
except ImportError:
    from langchain_community.embeddings import OllamaEmbeddings

from backend.config import OLLAMA_BASE_URL, OLLAMA_EMBED_MODEL


_EMBEDDER = OllamaEmbeddings(base_url=OLLAMA_BASE_URL, model=OLLAMA_EMBED_MODEL)


def embed_text(text: str) -> list[float]:
    return _EMBEDDER.embed_query(text)


def embed_batch(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    return _EMBEDDER.embed_documents(texts)
