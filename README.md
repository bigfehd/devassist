<!-- markdownlint-disable MD033 -->

# DevAssist

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![CI Status](https://github.com/yourusername/devassist/actions/workflows/ci.yml/badge.svg)](https://github.com/yourusername/devassist/actions)

> Production-grade AI-powered CLI developer tool powered by Claude API

DevAssist is a command-line interface that brings the power of Claude AI directly to your terminal. Ask questions, review code, generate git commits, analyze logs, and have interactive conversations—all without leaving your terminal.

## Features

- **Ask questions**: Get instant answers to any coding question
- **Code review**: Get specific, actionable feedback on your code
- **Commit messages**: Auto-generate conventional commit messages from git diffs
- **File summaries**: Get plain English explanations of any file or error log
- **Interactive chat**: Have multi-turn conversations with full history persistence
- **Rate limiting**: Safe API usage with max 10 calls per minute
- **Token tracking**: See exactly how many tokens each request uses
- **Response streaming**: Get answers word-by-word, not all at once
- **Multiple models**: Switch between Claude models with `--model` flag
- **Config management**: Save your preferred model to `~/.devassist/config.json`

## Installation

### Prerequisites

- Python 3.12 or higher
- An Anthropic API key (get one at [console.anthropic.com](https://console.anthropic.com))

### Install from source

```bash
git clone https://github.com/yourusername/devassist
cd devassist
pip install -e .
```

### Set your API key

```bash
export ANTHROPIC_API_KEY='your-api-key-here'
```

Or add it to your shell profile for persistence:

```bash
echo "export ANTHROPIC_API_KEY='your-api-key-here'" >> ~/.bashrc
source ~/.bashrc
```

## Commands

### ask: Answer Coding Questions

Ask any coding question and get an instant answer.

```bash
devassist ask "How do I reverse a list in Python?"
```

Output:
```
Question: How do I reverse a list in Python?

You can reverse a list in Python using several methods:

1. **Using slice notation (recommended):**
   ```python
   my_list = [1, 2, 3, 4, 5]
   reversed_list = my_list[::-1]
   ```

2. **Using the reverse() method:**
   ```python
   my_list = [1, 2, 3, 4, 5]
   my_list.reverse()  # modifies original list
   ```

3. **Using the reversed() function:**
   ```python
   my_list = [1, 2, 3, 4, 5]
   reversed_list = list(reversed(my_list))
   ```

Tokens used: 142
```

### review: Code Review

Get detailed feedback on a code file.

```bash
devassist review src/main.py
```

Output:
```
Reviewing: src/main.py

## Code Review Feedback

### 1. **Missing error handling**
The `process_data()` function doesn't handle potential exceptions. Add try-except blocks.

### 2. **Performance improvement**
You're iterating through the list twice. Consider using a list comprehension instead.

### 3. **Type hints**
Add type hints for better code clarity:
```python
def process_data(items: list[str]) -> dict[str, int]:
```

### 4. **Docstring**
Add a docstring explaining what the function does and its parameters.

Tokens used: 287
```

### commit: Generate Commit Messages

Auto-generate conventional commit messages from your staged changes.

```bash
git add src/main.py
devassist commit
```

Output:
```
feat(core): add rate limiting to API calls

- Implement token-based rate limiting
- Max 10 API calls per minute
- Show helpful message when rate limited
- Clear error messaging for users

Tokens used: 95
```

### summarise: Explain Files and Logs

Get plain English explanations of files, error logs, or documentation.

```bash
devassist summarise error.log
```

Output:
```
Summarising: error.log

## Summary

This log shows a **database connection timeout** that occurred at 14:23:45 UTC.

### Key Issues:
1. PostgreSQL connection failed after 30 seconds
2. Database pool was exhausted (50/50 connections in use)
3. Retry attempts all failed

### Recommendations:
1. Increase the connection pool size
2. Add connection timeout handling
3. Implement exponential backoff for retries
4. Monitor database connection usage more closely

Tokens used: 156
```

### chat: Interactive Conversation Mode

Have multi-turn conversations with Claude, with full history saved to SQLite.

```bash
devassist chat
```

```
╭─────────────────────────╮
│   DevAssist Chat Mode   │
│ Type 'exit' to quit     │
│ Type 'history' to show  │
│ Type 'clear' to reset   │
╰─────────────────────────╯

You: What's the best way to structure a Python project?

DevAssist: A well-structured Python project typically follows this layout:
```
project/
├── src/
│   └── myproject/
│       ├── __init__.py
│       ├── core.py
│       └── utils.py
├── tests/
│   ├── __init__.py
│   └── test_core.py
├── pyproject.toml
├── README.md
└── .gitignore
```
The `src/` layout is preferred because it prevents accidental imports of the
local package instead of the installed one.

Tokens used: 112

You: history

Message 1:
User: What's the best way to structure a Python project?
AI: A well-structured Python project typically follows this layout...
Tokens: 112

You: exit

Conversation ended.
```

## Advanced Usage

### Switch Claude Models

Use any available Claude model with the `--model` flag:

```bash
devassist ask "Explain quantum computing" --model claude-opus-4-1-20250805
```

### Set Default Model

Save your preferred model:

```bash
devassist config --model claude-opus-4-1-20250805
```

Then use it for all commands:

```bash
devassist ask "Any coding question"  # uses your default model
```

### Resume Chat Sessions

Start a new chat with a specific session ID to resume conversations:

```bash
devassist chat --session my-project-questions
```

Later, resume the same conversation:

```bash
devassist chat --session my-project-questions
```

## Design Decisions

### Why Click over argparse?

**Click** provides a more elegant, decorator-based syntax for CLI commands. It handles argument parsing, help text generation, and command grouping with less boilerplate than argparse. Click also has better integration with rich for colored output.

### Why Streaming Responses?

**Response streaming** makes the tool feel more interactive. Users see answers appear word-by-word rather than waiting for the entire response to compute. This improves perceived response time and provides better UX for longer responses.

### Why SQLite for History?

**SQLite** offers:
- Zero configuration (file-based database in `~/.devassist/`)
- No external dependencies (built into Python)
- Perfect for local, single-user data storage
- SQL queries for filtering and analyzing conversation history
- Easy to backup and migrate

## Configuration

DevAssist stores configuration in `~/.devassist/config.json`:

```json
{
  "model": "claude-sonnet-4-20250514"
}
```

Conversation history is stored in `~/.devassist/history.db`.

## Testing

Run the test suite:

```bash
pytest tests/ -v
```

With coverage:

```bash
pytest tests/ -v --cov=src/devassist
```

## Development

Install with dev dependencies:

```bash
pip install -e ".[dev]"
```

Run linting:

```bash
flake8 src tests --max-line-length=100
```

## Environment Variables

- `ANTHROPIC_API_KEY`: Your Anthropic API key (required)

## Rate Limiting

DevAssist implements a rate limit of **10 API calls per minute**. If you exceed this, you'll see:

```
Rate limit exceeded. Please wait 23.4 seconds before the next request.
```

This protects against accidental overuse of your API quota.

## Token Usage

Each command shows token usage at the end:

```
Tokens used: 142
```

This helps you track API costs. See [Anthropic pricing](https://www.anthropic.com/pricing) for current token costs.

## Troubleshooting

### "ANTHROPIC_API_KEY environment variable not set"

Set your API key:

```bash
export ANTHROPIC_API_KEY='your-key'
```

### "Not a git repository"

The `commit` command requires a git repository. Initialize one:

```bash
git init
git add .
devassist commit
```

### "File not found"

Make sure the file path is correct and the file exists:

```bash
devassist review ./src/file.py  # use correct path
```

## License

MIT License — see [LICENSE](LICENSE) file for details.

## Contributing

Contributions welcome! Please open an issue or pull request.

## Support

For issues, questions, or suggestions:

1. Check the [troubleshooting section](#troubleshooting)
2. Open a GitHub issue with details about your problem
3. Include the output of `devassist --version` if reporting a bug

## Acknowledgments

- Built with [Claude API](https://www.anthropic.com/api) for AI capabilities
- CLI powered by [Click](https://click.palletsprojects.com/)
- Terminal output by [Rich](https://rich.readthedocs.io/)
