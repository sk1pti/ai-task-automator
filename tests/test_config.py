"""Tests for config module."""

import pytest
import os
from pathlib import Path
import tempfile

from src.config import Config, BudgetConfig


def test_default_config():
    """Test default configuration values."""
    config = Config()
    
    assert config.model == "gpt-4o"
    assert config.budget.daily_limit == 1.0
    assert config.budget.monthly_limit == 25.0
    assert config.mcp_servers == []


def test_budget_config():
    """Test budget configuration."""
    budget = BudgetConfig(daily_limit=5.0, monthly_limit=100.0)
    
    assert budget.daily_limit == 5.0
    assert budget.monthly_limit == 100.0


def test_load_from_yaml():
    """Test loading config from YAML file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.yaml"
        config_path.write_text("""
model: gpt-4-turbo
budget:
  daily_limit: 2.0
  monthly_limit: 50.0
mcp_servers:
  - filesystem
  - github
""")
        
        config = Config.load(str(config_path))
        
        assert config.model == "gpt-4-turbo"
        assert config.budget.daily_limit == 2.0
        assert "filesystem" in config.mcp_servers


def test_env_override():
    """Test environment variable override."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.yaml"
        config_path.write_text("""
model: gpt-4
api_key: file-key
budget:
  daily_limit: 1.0
""")
        
        os.environ["OPENAI_API_KEY"] = "env-key"
        try:
            config = Config.load(str(config_path))
            assert config.api_key == "env-key"
        finally:
            del os.environ["OPENAI_API_KEY"]
