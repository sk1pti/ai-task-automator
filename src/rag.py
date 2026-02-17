# RAG System for Local File Context

from __future__ import annotations
from pathlib import Path
from typing import AsyncIterator
import hashlib

import chromadb
from chromadb.api.types import Documents, Embeddings
from langchain_openai import OpenAIEmbeddings


class RAGSystem:
    """Retrieve relevant context from local files."""
    
    def __init__(self, persist_directory: str = ".ai-task/vector-db"):
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        
        self.client = chromadb.PersistentClient(str(self.persist_directory))
        self.collection = self.client.get_or_create_collection("context")
        
        # Use OpenAI embeddings (or local via sentence-transformers)
        self.embedder = OpenAIEmbeddings()
    
    async def add_file(self, file_path: str, content: str) -> None:
        """Add a file to the knowledge base."""
        file_hash = self._hash_content(content)
        
        self.collection.add(
            documents=[content],
            ids=[file_hash],
            metadatas=[{"source": file_path}]
        )
    
    async def add_directory(self, directory: str, extensions: tuple = (".py", ".md", ".txt", ".json")) -> int:
        """Add all files from a directory."""
        count = 0
        for ext in extensions:
            for path in Path(directory).rglob(f"*{ext}"):
                try:
                    content = path.read_text(encoding="utf-8")
                    await self.add_file(str(path), content)
                    count += 1
                except Exception:
                    continue
        return count
    
    async def query(self, question: str, n_results: int = 5) -> list[str]:
        """Find relevant context for a question."""
        results = self.collection.query(
            query_texts=[question],
            n_results=n_results
        )
        
        return results.get("documents", [[]])[0]
    
    def clear(self) -> None:
        """Clear all indexed context."""
        self.client.delete_collection("context")
        self.collection = self.client.get_or_create_collection("context")
    
    def _hash_content(self, content: str) -> str:
        """Generate short hash for content."""
        return hashlib.md5(content.encode()).hexdigest()[:16]
