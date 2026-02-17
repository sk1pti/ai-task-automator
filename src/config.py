# Configuration Management

from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
import os


@dataclass
class BudgetConfig:
    """API budget limits."""
    daily_limit: float = 1.0  # USD per day
    monthly_limit: float = 25.0  # USD per month


@dataclass
class Config:
    """Application configuration."""
    model: str = "gpt-4o"
    api_key: Optional[str] = None
    budget: BudgetConfig = field(default_factory=BudgetConfig)
    mcp_servers: list[str] = field(default_factory=list)
    config_path: str = "~/.ai-task/config.yaml"
    
    @classmethod
    def load(cls, path: Optional[str] = None) -> "Config":
        """Load config from file or environment."""
        config_path = Path(path or cls().config_path).expanduser()
        
        if not config_path.exists():
            return cls()
        
        # Simple YAML parsing (replace with proper yaml lib in production)
        try:
            import yaml
            with open(config_path) as f:
                data = yaml.safe_load(f) or {}
        except ImportError:
            data = {}
        
        return cls(
            model=data.get("model", "gpt-4o"),
            api_key=os.getenv("OPENAI_API_KEY") or data.get("api_key"),
            budget=BudgetConfig(
                daily_limit=data.get("budget", {}).get("daily_limit", 1.0),
                monthly_limit=data.get("budget", {}).get("monthly_limit", 25.0)
            ),
            mcp_servers=data.get("mcp_servers", []),
            config_path=str(config_path)
        )
