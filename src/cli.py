# Main CLI Entry Point

from __future__ import annotations
import asyncio

import typer
from rich import print

from .agent import AIAgent, Task, TaskStatus
from .config import Config
from .rag import RAGSystem
from .memory import ConversationMemory


app = typer.Typer(
    name="ai-task",
    help="🧠 AI Task Automator - Execute tasks from natural language"
)


@app.command()
def main(
    task: str = typer.Argument(..., help="Task description in natural language"),
    context: str = typer.Option(None, "--context", "-c", help="Directory with context files"),
    model: str = typer.Option("gpt-4o", "--model", "-m", help="LLM model to use"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show debug output"),
) -> None:
    """Execute a task described in natural language."""
    asyncio.run(_execute_task(task, context, model, verbose))


async def _execute_task(task: str, context_dir: Optional[str], model: str, verbose: bool) -> None:
    """Run the task execution pipeline."""
    # Load config
    config = Config.load()
    config.model = model
    
    if verbose:
        print(f"[cyan]Model:[/] {config.model}")
        print(f"[cyan]Task:[/] {task}")
    
    # Initialize systems
    rag = RAGSystem()
    memory = ConversationMemory()
    agent = AIAgent(config, rag, memory)
    
    # Add context if provided
    if context_dir:
        if verbose:
            print(f"[cyan]Indexing context from:[/] {context_dir}")
        count = await rag.add_directory(context_dir)
        print(f"📚 Indexed {count} files")
    
    # Execute task
    task_obj = Task(
        id=f"task-{len(memory.get_history()) + 1}",
        description=task
    )
    
    print(f"[yellow]🤔 Thinking...[/]")
    result = await agent.execute(task_obj)
    
    if result.status == TaskStatus.COMPLETED:
        print(f"\n[green]✅ Done![/]\n")
        print(result.result)
    else:
        print(f"\n[red]❌ Failed:[/] {result.error}")


@app.command()
def context(
    add: str = typer.Argument(..., help="File or directory to add to context"),
    reset: bool = typer.Option(False, "--reset", help="Clear existing context first")
) -> None:
    """Manage local context for AI."""
    async def _add() -> None:
        rag = RAGSystem()
        
        if reset:
            rag.clear()
            print("🗑️ Cleared existing context")
        
        path = Path(add)
        if path.is_file():
            await rag.add_file(str(path), path.read_text())
            print(f"📄 Added: {path.name}")
        elif path.is_dir():
            count = await rag.add_directory(str(path))
            print(f"📚 Added {count} files from {path.name}/")
        
        print("✅ Context updated")
    
    asyncio.run(_add())


@app.command()
def history(
    clear: bool = typer.Option(False, "--clear", help="Clear conversation history")
) -> None:
    """Show or clear conversation history."""
    memory = ConversationMemory()
    
    if clear:
        memory.clear()
        print("🗑️ History cleared")
        return
    
    history = memory.get_history()
    if not history:
        print("No conversation history yet.")
        return
    
    print(f"[bold]Recent conversations ({len(history}):[/]")
    for i, item in enumerate(history[-5:], 1):
        print(f"\n{i}. [cyan]Q:[/] {item['question'][:60]}...")
        print(f"   [green]A:[/] {item['answer'][:80]}...")


if __name__ == "__main__":
    app()
