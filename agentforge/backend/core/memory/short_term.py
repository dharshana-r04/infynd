def build_short_term_window(messages: list[dict], max_messages: int = 12) -> list[dict]:
    return messages[-max_messages:]
