def summarize_memories(memories: list[dict]) -> str:
    if not memories:
        return "No memory to summarize."
    highlights = [m.get("content", "")[:80] for m in memories[-5:]]
    return " | ".join(highlights)
