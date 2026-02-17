# AI Task Automator

Automate tasks using natural language with local LLM integration.

## Features

- 🗣️ **Natural Language → Tasks** - Describe what you need, AI executes
- 📁 **Local File RAG** - Context-aware automation using your files
- ⚡ **Fast CLI** - Built with Typer for modern Python CLI experience
- 🧠 **Memory** - Persistent conversation context
- 🔌 **MCP Integration** - Extend with Model Context Protocol servers
- 💰 **Budget Control** - Track and limit API costs

## Quick Start

```bash
pip install ai-task-automator
export OPENAI_API_KEY="your-key"
ai-task "Write a Python script that calculates fibonacci"

# With files context
ai-task --context "docs/" "Create a README based on these docs"
```

## Architecture

```
ai-task-automator/
├── src/
│   ├── cli.py           # Typer CLI definition
│   ├── agent.py         # Core AI agent logic
│   ├── rag.py           # Local file RAG system
│   ├── mcp.py           # MCP server integration
│   └── memory.py        # Persistent conversation store
├── tests/
├── pyproject.toml
└── README.md
```

## Configuration

```yaml
# ~/.ai-task/config.yaml
model: gpt-4
budget:
  daily_limit: 1.00  # USD
  monthly_limit: 25.00
mcp_servers:
  - filesystem
  - github
```

## License

MIT
