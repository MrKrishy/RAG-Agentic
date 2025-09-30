"""Simple conversational memory store."""
from collections import deque
from typing import Deque, List, Tuple


class ConversationMemory:
    """Keeps track of recent chat messages."""

    def __init__(self, max_messages: int = 10) -> None:
        self._messages: Deque[Tuple[str, str]] = deque(maxlen=max_messages)

    def add(self, role: str, content: str) -> None:
        self._messages.append((role, content))

    def recent(self) -> List[Tuple[str, str]]:
        return list(self._messages)

    def clear(self) -> None:
        self._messages.clear()
