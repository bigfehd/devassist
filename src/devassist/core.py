"""Core functionality for devassist."""

import os
import subprocess
import sys
from typing import Optional

import anthropic
from rich.console import Console

from devassist.config import get_default_model
from devassist.rate_limiter import is_rate_limited, record_call, get_wait_time

console = Console()


def get_api_key() -> str:
    """Get the Anthropic API key from environment.

    Returns:
        The API key.

    Raises:
        SystemExit: If the API key is not found.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        console.print(
            "[red]Error: ANTHROPIC_API_KEY environment variable not set.[/red]"
        )
        console.print(
            "[yellow]Please set your API key:[/yellow]"
        )
        console.print(
            "[cyan]export ANTHROPIC_API_KEY='your-key-here'[/cyan]"
        )
        console.print(
            "[yellow]Get your key at: "
            "[cyan]https://console.anthropic.com/[/cyan][/yellow]"
        )
        sys.exit(1)
    return api_key


def check_rate_limit() -> bool:
    """Check if rate limited and show message if so.

    Returns:
        True if rate limited, False otherwise.
    """
    if is_rate_limited():
        wait_time = get_wait_time()
        console.print(
            f"[red]Rate limit exceeded. Please wait {wait_time:.1f} seconds "
            f"before the next request.[/red]"
        )
        return True
    return False


def call_claude(
    prompt: str,
    model: Optional[str] = None,
    system_prompt: Optional[str] = None,
    stream: bool = True,
) -> tuple[str, int]:
    """Call the Claude API.

    Args:
        prompt: The user prompt.
        model: The model to use (defaults to configured model).
        system_prompt: The system prompt.
        stream: Whether to stream the response.

    Returns:
        Tuple of (response_text, tokens_used).
    """
    if check_rate_limit():
        sys.exit(1)

    if model is None:
        model = get_default_model()

    api_key = get_api_key()
    client = anthropic.Anthropic(api_key=api_key)

    record_call()

    if stream:
        full_response = ""
        with client.messages.stream(
            model=model,
            max_tokens=2048,
            system=system_prompt,
            messages=[{"role": "user", "content": prompt}],
        ) as stream:
            for text in stream.text_stream:
                console.print(text, end="", highlight=False)
                full_response += text

        console.print()  # New line after streaming

        # Get token usage from the final message
        tokens_used = stream.get_final_message().usage.output_tokens
        tokens_used += stream.get_final_message().usage.input_tokens

        return full_response, tokens_used

    else:
        message = client.messages.create(
            model=model,
            max_tokens=2048,
            system=system_prompt,
            messages=[{"role": "user", "content": prompt}],
        )

        return message.content[0].text, (
            message.usage.input_tokens + message.usage.output_tokens
        )


def read_file(filepath: str) -> str:
    """Read a file.

    Args:
        filepath: Path to the file.

    Returns:
        The file contents.

    Raises:
        SystemExit: If the file does not exist.
    """
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        console.print(f"[red]Error: File not found: {filepath}[/red]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error reading file: {e}[/red]")
        sys.exit(1)


def get_git_diff() -> str:
    """Get the staged git diff.

    Returns:
        The git diff output.

    Raises:
        SystemExit: If git command fails.
    """
    try:
        result = subprocess.run(
            ["git", "diff", "--cached"],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            console.print("[red]Error: Not a git repository or git not installed[/red]")
            sys.exit(1)
        return result.stdout
    except Exception as e:
        console.print(f"[red]Error running git command: {e}[/red]")
        sys.exit(1)
