# AI Task Automator Core Agent

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum
import json

from .rag import RAGSystem
from .memory import ConversationMemory
from .config import Config


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Task:
    """Represents an automated task."""
    id: str
    description: str
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[str] = None
    error: Optional[str] = None
    context: list[str] = field(default_factory=list)


class AIAgent:
    """Core AI agent for task automation."""
    
    def __init__(self, config: Config, rag: RAGSystem, memory: ConversationMemory):
        self.config = config
        self.rag = rag
        self.memory = memory
        self._client = None
    
    async def execute(self, task: Task) -> Task:
        """Execute a task using AI."""
        task.status = TaskStatus.RUNNING
        
        # Get relevant context from RAG
        context_docs = await self.rag.query(task.description)
        
        # Get conversation history
        history = self.memory.get_history()
        
        # Build prompt with context
        prompt = self._build_prompt(task, context_docs, history)
        
        try:
            # Call LLM (placeholder - implement with actual API)
            response = await self._call_llm(prompt)
            
            task.result = response
            task.status = TaskStatus.COMPLETED
            
            # Save to memory
            self.memory.add_interaction(task.description, response)
            
        except Exception as e:
            task.error = str(e)
            task.status = TaskStatus.FAILED
        
        return task
    
    def _build_prompt(self, task: Task, context_docs: list[str], history: list[dict]) -> str:
        """Build system prompt with context."""
        context = "\n\n".join(context_docs)
        history_text = self._format_history(history)
        
        return f"""You are an AI task automation assistant.

## Task
{task.description}

## Relevant Context
{context if context else "No local context available."}

## Conversation History
{history_text if history_text else "No previous conversation."}

## Instructions
1. Understand the user's intent
2. Break down into steps if needed
3. Execute or describe the solution
4. Be concise and practical

Respond with:
- **Plan** (if multi-step)
- **Result** (final output)
"""

    def _format_history(self, history: list[dict]) -> str:
        """Format conversation history."""
        return "\n".join(
            f"Q: {h.get('question', '')}\nA: {h.get('answer', '')}"
            for h in history[-10:]
        )
    
    async def _call_llm(self, prompt: str) -> str:
        """Call LLM API (implement with OpenAI/Anthropic)."""
        # Placeholder - will implement actual API call
        return "Task completed. (API integration pending)"
