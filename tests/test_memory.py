"""Tests for memory module."""

import pytest
from pathlib import Path
import tempfile
import json

from src.memory import ConversationMemory, Interaction


def test_add_and_retrieve():
    """Test basic add and retrieve."""
    with tempfile.TemporaryDirectory() as tmpdir:
        memory = ConversationMemory(f"{tmpdir}/memory.json")
        
        memory.add_interaction("Hello", "Hi there!")
        history = memory.get_history()
        
        assert len(history) == 1
        assert history[0]["question"] == "Hello"
        assert history[0]["answer"] == "Hi there!"


def test_history_limit():
    """Test history limit."""
    with tempfile.TemporaryDirectory() as tmpdir:
        memory = ConversationMemory(f"{tmpdir}/memory.json")
        
        # Add 25 interactions
        for i in range(25):
            memory.add_interaction(f"Q{i}", f"A{i}")
        
        # Should only return last 20
        history = memory.get_history(limit=20)
        assert len(history) == 20
        assert history[0]["question"] == "Q5"  # First should be Q5


def test_clear():
    """Test clear functionality."""
    with tempfile.TemporaryDirectory() as tmpdir:
        memory = ConversationMemory(f"{tmpdir}/memory.json")
        
        memory.add_interaction("Test", "Result")
        memory.clear()
        
        assert len(memory.get_history()) == 0


def test_persistence():
    """Test that data survives restart."""
    path = Path(tempfile.mktemp(suffix=".json"))
        try:
            # First instance
            memory1 = ConversationMemory(str(path))
            memory1.add_interaction("Persistent", "Data")
            
            # Second instance
            memory2 = ConversationMemory(str(path))
            history = memory2.get_history()
            
            assert len(history) == 1
            assert history[0]["question"] == "Persistent"
        finally:
            path.unlink(missing_ok=True)
