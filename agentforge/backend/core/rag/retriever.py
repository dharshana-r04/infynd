from backend.core.rag.vector_store import query_chunks


def retrieve_context(agent_id: str, query: str, top_k: int = 5) -> list[str]:
    return query_chunks(agent_id, query, top_k=top_k)
