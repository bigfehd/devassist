"""CLI interface for devassist."""

import sys
import uuid

import click
from rich.console import Console
from rich.panel import Panel

from devassist.config import get_default_model, set_default_model
from devassist.core import call_claude, read_file, get_git_diff
from devassist.db import save_conversation, get_session_history, clear_session_history

console = Console()


@click.group()
def main():
    """DevAssist - AI-powered CLI developer tool."""
    pass


@main.command()
@click.argument("question")
@click.option(
    "--model",
    default=None,
    help="Claude model to use (defaults to configured model)",
)
def ask(question: str, model: str) -> None:
    """Answer a coding question.

    Example: devassist ask "How do I reverse a list in Python?"
    """
    if model is None:
        model = get_default_model()

    console.print(f"[blue]Question:[/blue] {question}\n")

    try:
        response, tokens_used = call_claude(
            question,
            model=model,
            system_prompt="You are a helpful coding assistant.",
            stream=True,
        )
        console.print(f"\n[green]Tokens used: {tokens_used}[/green]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)


@main.command()
@click.argument("filepath")
@click.option(
    "--model",
    default=None,
    help="Claude model to use (defaults to configured model)",
)
def review(filepath: str, model: str) -> None:
    """Review a code file and return actionable feedback.

    Example: devassist review src/main.py
    """
    if model is None:
        model = get_default_model()

    file_content = read_file(filepath)

    prompt = f"""Review the following code file and provide specific,
actionable feedback:

File: {filepath}

```
{file_content}
```

Please focus on:
1. Code quality and readability
2. Potential bugs or issues
3. Performance improvements
4. Best practices
5. Suggestions for refactoring
"""

    console.print(f"[blue]Reviewing:[/blue] {filepath}\n")

    try:
        response, tokens_used = call_claude(
            prompt,
            model=model,
            system_prompt="You are an expert code reviewer.",
            stream=True,
        )
        console.print(f"\n[green]Tokens used: {tokens_used}[/green]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)


@main.command()
@click.option(
    "--model",
    default=None,
    help="Claude model to use (defaults to configured model)",
)
def commit(model: str) -> None:
    """Generate a conventional commit message from staged changes.

    Example: devassist commit

    First stage your changes: git add .
    Then run this command to generate a message.
    """
    if model is None:
        model = get_default_model()

    git_diff = get_git_diff()

    if not git_diff.strip():
        console.print(
            "[yellow]No staged changes found. Stage changes with: git add .[/yellow]"
        )
        sys.exit(0)

    prompt = f"""Based on the following git diff, generate a conventional
commit message that follows this format:

<type>(<scope>): <subject>

<body>

<footer>

Where:
- type: feat, fix, docs, style, refactor, perf, test, chore
- scope: (optional) what is affected
- subject: brief description in imperative mood
- body: detailed explanation (optional)
- footer: breaking changes or closes issues (optional)

Git diff:
```
{git_diff}
```

Generate ONLY the commit message, no additional text.
"""

    try:
        response, tokens_used = call_claude(
            prompt,
            model=model,
            system_prompt=(
                "You are an expert at writing clear, conventional commit messages."
            ),
            stream=True,
        )
        console.print(f"\n[green]Tokens used: {tokens_used}[/green]")
        console.print(
            "[yellow]Copy the message above to use it: git commit -m '...'[/yellow]"
        )
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)


@main.command()
@click.argument("filepath")
@click.option(
    "--model",
    default=None,
    help="Claude model to use (defaults to configured model)",
)
def summarise(filepath: str, model: str) -> None:
    """Explain any file or error log in plain English.

    Example: devassist summarise error.log
    """
    if model is None:
        model = get_default_model()

    file_content = read_file(filepath)

    prompt = f"""Explain the following file or log in plain English.
Be clear and accessible to a developer who may not be familiar with
the technology:

File: {filepath}

```
{file_content}
```

Provide:
1. A brief summary of what this is
2. Key issues or findings (if applicable)
3. Any actionable recommendations
"""

    console.print(f"[blue]Summarising:[/blue] {filepath}\n")

    try:
        response, tokens_used = call_claude(
            prompt,
            model=model,
            system_prompt="You are a helpful assistant explaining technical content.",
            stream=True,
        )
        console.print(f"\n[green]Tokens used: {tokens_used}[/green]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)


@main.command()
@click.option(
    "--model",
    default=None,
    help="Claude model to use (defaults to configured model)",
)
@click.option(
    "--session",
    default=None,
    help="Session ID for resuming conversation (default: new session)",
)
def chat(model: str, session: str) -> None:
    """Interactive conversation mode with full history saved in SQLite.

    Example: devassist chat

    Type 'exit' or 'quit' to end the conversation.
    Type 'clear' to clear the session history.
    Type 'history' to show the current session history.
    """
    if model is None:
        model = get_default_model()

    # Use provided session ID or create a new one
    session_id = session or str(uuid.uuid4())

    console.print(
        Panel(
            "[cyan]DevAssist Chat Mode[/cyan]\n"
            "Type 'exit' or 'quit' to end\n"
            "Type 'history' to see conversation history\n"
            "Type 'clear' to clear history",
            title="Chat",
        )
    )

    # Load existing conversation history if resuming a session
    if session:
        history = get_session_history(session_id)
        if history:
            console.print(f"\n[cyan]Loaded {len(history)} messages from history\n")

    system_prompt = (
        "You are a helpful coding assistant. "
        "Provide clear, concise answers to help developers."
    )

    while True:
        try:
            user_input = console.input("[blue]You:[/blue] ").strip()
        except EOFError:
            console.print("\n[yellow]Conversation ended.[/yellow]")
            break

        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit"]:
            console.print("[yellow]Conversation ended.[/yellow]")
            break

        if user_input.lower() == "clear":
            clear_session_history(session_id)
            console.print("[yellow]Session history cleared.[/yellow]")
            continue

        if user_input.lower() == "history":
            history = get_session_history(session_id)
            if not history:
                console.print("[yellow]No history in this session.[/yellow]")
            else:
                for i, msg in enumerate(history, 1):
                    console.print(f"\n[cyan]Message {i}:[/cyan]")
                    console.print(f"[blue]User:[/blue] {msg['user_message']}")
                    console.print(f"[blue]AI:[/blue] {msg['ai_response']}")
                    console.print(
                        f"[green]Tokens: {msg['tokens_used']}[/green]"
                    )
            continue

        try:
            console.print("[blue]DevAssist:[/blue] ", end="")
            response, tokens_used = call_claude(
                user_input,
                model=model,
                system_prompt=system_prompt,
                stream=True,
            )

            save_conversation(
                session_id,
                user_input,
                response,
                tokens_used,
                model,
            )

            console.print(f"\n[green]Tokens used: {tokens_used}[/green]")
        except KeyboardInterrupt:
            console.print("\n[yellow]Conversation interrupted.[/yellow]")
            break
        except Exception as e:
            console.print(f"\n[red]Error: {e}[/red]")
            continue


@main.command()
@click.option(
    "--model",
    required=True,
    help="Claude model to set as default",
)
def config(model: str) -> None:
    """Configure devassist settings.

    Example: devassist config --model claude-opus-4-1-20250805
    """
    set_default_model(model)
    console.print(
        f"[green]Default model set to: {model}[/green]"
    )


if __name__ == "__main__":
    main()
