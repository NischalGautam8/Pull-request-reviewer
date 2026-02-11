# Quick Start Guide

## Setup (First Time Only)

### 1. Install Dependencies

**Go**: Download from https://go.dev/dl/
**Python 3.9+**: Download from https://python.org/downloads/

### 2. Run Setup Script

**Windows:**
```cmd
start.bat
```

**macOS/Linux:**
```bash
chmod +x start.sh
./start.sh
```

The script will:
- Create Python virtual environment
- Install Python dependencies
- Build the Go CLI
- Copy example config to `~/.pr-bot/config.yaml`
- Start the Python service

### 3. Configure Credentials

Edit `~/.pr-bot/config.yaml` with your credentials:

```yaml
github:
  token: "ghp_xxxxxxxxxxxx"  # Get from: https://github.com/settings/tokens

llm:
  provider: "gemini"
  api_key: "your_gemini_api_key"  # Get from: https://makersuite.google.com/app/apikey
  model: "gemini-1.5-pro"
```

## Usage

### Start the Service (if not already running)

**Windows:**
```cmd
cd python-service
venv\Scripts\activate
python main.py
```

**macOS/Linux:**
```bash
cd python-service
source venv/bin/activate
python main.py
```

### Review a PR

**Windows:**
```cmd
pr-bot.exe review https://github.com/owner/repo/pull/123
```

**macOS/Linux:**
```bash
./pr-bot review https://github.com/owner/repo/pull/123
```

The tool will:
1. Fetch the PR diff from GitHub
2. Send it to the Python service
3. Analyze with your chosen LLM
4. Generate a markdown review
5. Save to `pr-123-review.md` and print to console

## Examples

### Using Ollama (Local)

1. Install Ollama: https://ollama.ai
2. Start Ollama and pull a model:
   ```bash
   ollama serve
   ollama pull llama3
   ```
3. Update `~/.pr-bot/config.yaml`:
   ```yaml
   llm:
     provider: "ollama"
     model: "llama3"
     options:
       base_url: "http://localhost:11434"
   ```

### Custom Review Instructions

Edit `~/.pr-bot/config.yaml`:

```yaml
review:
  custom_instructions: |
    Focus on:
    - Security vulnerabilities
    - Performance issues
    - Test coverage
```

## Troubleshooting

**Python service not running:**
```
Error: failed to connect to Python service
```
Start the service manually:
```bash
cd python-service
python main.py
```

**Missing GitHub token:**
```
Error: authentication failed
```
Add your token to `~/.pr-bot/config.yaml`

**Missing LLM API key:**
```
Error: Google API key not provided
```
Add your API key to `~/.pr-bot/config.yaml`

## Next Steps

See [README.md](README.md) for:
- Detailed configuration options
- API documentation
- Contributing guidelines
- Future enhancement roadmap
