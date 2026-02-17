# Conversation Memory

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional
import json


@dataclass
class Interaction:
    """Single conversation interaction."""
    timestamp: str
    question: str
    answer: str
    task_id: Optional[str] = None


class ConversationMemory:
    """Persistent conversation history."""
    
    def __init__(self, storage_path: str = ".ai-task/memory.json"):
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._interactions: list[Interaction] = self._load()
    
    def add_interaction(self, question: str, answer: str, task_id: Optional[str] = None) -> None:
        """Add a new interaction."""
        interaction = Interaction(
            timestamp=datetime.now().isoformat(),
            question=question,
            answer=answer,
            task_id=task_id
        )
        self._interactions.append(interaction)
        self._save()
    
    def get_history(self, limit: int = 20) -> list[dict]:
        """Get recent conversation history."""
        recent = self._interactions[-limit:]
        return [
            {
                "timestamp": i.timestamp,
                "question": i.question,
                "answer": i.answer,
                "task_id": i.task_id
            }
            for i in recent
        ]
    
    def clear(self) -> None:
        """Clear all memory."""
        self._interactions = []
        self._save()
    
    def _load(self) -> list[Interaction]:
        """Load from disk."""
        if not self.storage_path.exists():
            return []
        
        try:
            data = json.loads(self.storage_path.read_text())
            return [Interaction(**d) for d in data]
        except Exception:
            return []
    
    def _save(self) -> None:
        """Save to disk."""
        data = [
            {
                "timestamp": i.timestamp,
                "question": i.question,
                "answer": i.answer,
                "task_id": i.task_id
            }
            for i in self._interactions
        ]
        self.storage_path.write_text(json.dumps(data, indent=2))
