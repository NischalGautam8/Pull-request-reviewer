# PR Bot - GitHub PR Reviewer CLI

An AI-powered CLI tool that analyzes GitHub pull requests and generates comprehensive code reviews using LLMs (Google Gemini, Ollama, or Grok).

## Features

- **Multiple LLM Providers**: Switch between Google Gemini, local Ollama, or Grok
- **Comprehensive Reviews**: Includes summary, key changes, quality issues, and improvement suggestions
- **Flexible Configuration**: YAML-based configuration with API key management
- **Markdown Output**: Generates formatted markdown reports saved to file and printed to stdout
- **GitHub Integration**: Fetches PR diffs directly from GitHub API
- **Error Handling**: Robust retry logic for API failures and rate limits
- **Custom Instructions**: Add your own review focus areas

## Architecture

- **Go CLI**: Main orchestrator that fetches PRs, communicates with Python service, and generates output
- **Python FastAPI Service**: Handles LLM interactions with pluggable provider architecture

## Prerequisites

- **Go** 1.21+ (for building the CLI)
- **Python** 3.9+ (for the AI service)
- **GitHub Token**: [Generate here](https://github.com/settings/tokens) with `repo` scope
- **LLM API Key**:
  - Google Gemini: [Get key](https://makersuite.google.com/app/apikey)
  - Ollama: [Install locally](https://ollama.ai)
  - Grok: Contact xAI for API access

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/pr-bot.git
cd pr-bot
```

### 2. Set Up Python Service

```bash
cd python-service
python -m venv prbot-venv

# On Windows:
prbot-venv\Scripts\activate
# On macOS/Linux:
source prbot-venv/bin/activate

pip install -r requirements.txt
```

### 3. Build Go CLI

```bash
cd ..
go mod tidy
go build -o pr-bot cmd/pr-bot/main.go cmd/pr-bot/review.go
```

### 4. Configure the Tool

```bash
# Create config directory
mkdir -p ~/.pr-bot

# Copy example config
cp configs/config.example.yaml ~/.pr-bot/config.yaml

# Edit with your credentials
# Windows: notepad ~/.pr-bot/config.yaml
# macOS/Linux: nano ~/.pr-bot/config.yaml
```

**Required Configuration:**

```yaml
github:
  token: "your_github_token_here"

llm:
  provider: "gemini"  # or "ollama" or "grok"
  api_key: "your_api_key_here"  # Not needed for Ollama
  model: "gemini-1.5-pro"
```

## Usage

### 1. Start the Python Service

```bash
cd python-service
python main.py
```

The service will start on `http://localhost:8000`

### 2. Run a PR Review

In a new terminal:

```bash
./pr-bot review https://github.com/owner/repo/pull/123
```

**Example Output:**

```
Fetching PR details...
Analyzing PR #123 from owner/repo...
Generating markdown report...

================================================================================
# Pull Request Review: #123
...
================================================================================

Review saved to: pr-123-review.md
```

## Configuration Options

### Switching LLM Providers

**Google Gemini (Default):**
```yaml
llm:
  provider: "gemini"
  api_key: "YOUR_GOOGLE_API_KEY"
  model: "gemini-1.5-pro"
```

**Ollama (Local):**
```yaml
llm:
  provider: "ollama"
  model: "llama3"  # or codellama, mistral, etc.
  options:
    base_url: "http://localhost:11434"
```

Make sure Ollama is running:
```bash
ollama serve
ollama pull llama3
```

**Grok:**
```yaml
llm:
  provider: "grok"
  api_key: "YOUR_XAI_API_KEY"
  model: "grok-beta"
```

### Custom Review Instructions

Add custom focus areas in your config:

```yaml
review:
  custom_instructions: |
    Please pay special attention to:
    - Security vulnerabilities in authentication
    - Performance of database queries
    - Proper error handling
```

## Project Structure

```
pr-bot/
├── cmd/pr-bot/              # Go CLI entry point
│   ├── main.go
│   └── review.go
├── internal/                # Go internal packages
│   ├── github/              # GitHub API client
│   │   └── client.go
│   ├── config/              # Config parser
│   │   └── config.go
│   ├── client/              # HTTP client to Python service
│   │   └── client.go
│   └── markdown/            # Markdown formatter
│       └── formatter.go
├── python-service/          # Python FastAPI service
│   ├── main.py              # FastAPI app
│   ├── providers/           # LLM provider implementations
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── gemini.py
│   │   ├── ollama.py
│   │   └── grok.py
│   └── requirements.txt
├── configs/
│   └── config.example.yaml
├── go.mod
└── README.md
```

## API Documentation

### Python Service Endpoints

**GET /** - Service info
```bash
curl http://localhost:8000/
```

**GET /health** - Health check
```bash
curl http://localhost:8000/health
```

**POST /review** - Request PR review
```bash
curl -X POST http://localhost:8000/review \
  -H "Content-Type: application/json" \
  -d '{
    "diff": "diff content...",
    "provider": "gemini",
    "pr_info": {
      "owner": "user",
      "repo": "repo",
      "number": 123,
      "title": "Fix bug"
    }
  }'
```

## Troubleshooting

### Python Service Not Reachable
```
Error: failed to connect to Python service at http://localhost:8000
```
**Solution:** Make sure the Python service is running:
```bash
cd python-service
python main.py
```

### GitHub API Rate Limit
```
Error: rate limit exceeded
```
**Solution:**
- Ensure you're using a valid GitHub token
- Authenticated requests have a higher rate limit (5000/hour vs 60/hour)
- Wait for rate limit to reset

### Ollama Connection Error
```
Error: Could not connect to Ollama at http://localhost:11434
```
**Solution:**
```bash
ollama serve  # Start Ollama server
ollama pull llama3  # Download model
```

### Invalid API Key
```
Error: authentication failed
```
**Solution:** Check your API key in `~/.pr-bot/config.yaml` and ensure it's valid

## Future Enhancements

- **GitHub App Integration**: Automatically review PRs when opened
- **Comment on GitHub**: Post reviews directly as PR comments
- **Diff Splitting**: Handle very large PRs by splitting diffs
- **Caching**: Cache reviews to avoid re-analyzing same PR
- **Web UI**: Optional web interface for reviewing PRs

## Contributing

Contributions are welcome! Please open an issue or submit a PR.

## License

MIT License - see LICENSE file for details

## Credits

Built with:
- [Cobra](https://github.com/spf13/cobra) - Go CLI framework
- [FastAPI](https://fastapi.tiangolo.com/) - Python web framework
- [Google Gemini](https://deepmind.google/technologies/gemini/) - AI model
- [Ollama](https://ollama.ai) - Local LLM runner
- [Grok](https://x.ai) - xAI's LLM
