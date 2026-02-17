"""Tests for RAG module."""

import pytest
from pathlib import Path
import tempfile
import asyncio

from src.rag import RAGSystem


@pytest.fixture
async def rag():
    """Create a RAG system for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield RAGSystem(tmpdir)


@pytest.mark.asyncio
async def test_add_single_file(rag):
    """Test adding a single file."""
    await rag.add_file("/test/main.py", "def hello(): return 'world'")
    
    results = await rag.query("function hello")
    
    assert len(results) > 0
    assert "def hello" in results[0]


@pytest.mark.asyncio
async def test_query_relevant_docs(rag):
    """Test that queries return relevant documents."""
    await rag.add_file("/test/python.py", "print('hello python')")
    await rag.add_file("/test/rust.rs", "fn main() { println!('hello') }")
    
    results = await rag.query("python code")
    
    assert len(results) > 0
    assert "python" in results[0].lower()


@pytest.mark.asyncio
async def test_add_directory(rag, tmp_path):
    """Test adding all files from a directory."""
    # Create test files
    (tmp_path / "test.py").write_text("# Python file\ndef test(): pass")
    (tmp_path / "readme.md").write_text("# Project README")
    (tmp_path / "data.json").write_text('{"key": "value"}')
    
    count = await rag.add_directory(str(tmp_path))
    
    assert count == 3


@pytest.mark.asyncio
async def test_clear_context(rag):
    """Test clearing all context."""
    await rag.add_file("/test/1.txt", "content 1")
    await rag.add_file("/test/2.txt", "content 2")
    
    results_before = await rag.query("content")
    assert len(results_before) == 2
    
    rag.clear()
    
    results_after = await rag.query("content")
    assert len(results_after) == 0
