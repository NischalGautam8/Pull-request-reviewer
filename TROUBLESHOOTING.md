# Troubleshooting Guide

## Rate Limit Errors

### Error: "429 You exceeded your current quota"

**Cause:** You've hit Google Gemini's free tier rate limits.

**Gemini Free Tier Limits:**
- 15 requests per minute (RPM)
- 1 million tokens per minute (TPM)
- 1,500 requests per day (RPD)

**Solutions:**

1. **Wait and Retry** (Automatic)
   - The bot will automatically retry after the specified wait time
   - Usually 40-60 seconds for rate limits

2. **Switch to gemini-1.5-flash** (Faster model, higher limits)
   ```yaml
   # In ~/.pr-bot/config.yaml
   llm:
     provider: "gemini"
     api_key: "YOUR_KEY"
     model: "gemini-1.5-flash"  # Change from gemini-1.5-pro
   ```

3. **Use Ollama (Local, No Rate Limits)**
   ```bash
   # Install Ollama
   curl -fsSL https://ollama.com/install.sh | sh  # Linux/Mac
   # Or download from: https://ollama.com/download

   # Pull a model
   ollama serve
   ollama pull llama3
   ```

   ```yaml
   # Update config
   llm:
     provider: "ollama"
     model: "llama3"
     options:
       base_url: "http://localhost:11434"
   ```

4. **Upgrade to Paid Tier**
   - Visit: https://ai.google.dev/pricing
   - Paid tier has much higher limits

### Monitoring Your Usage

Check your current Gemini API usage:
- https://ai.dev/rate-limit

## Configuration Issues

### Error: "config file not found"

**Solution:**
```bash
# Create config directory
mkdir -p ~/.pr-bot

# Copy example config
cp configs/config.example.yaml ~/.pr-bot/config.yaml

# Edit with your credentials
nano ~/.pr-bot/config.yaml  # or use your preferred editor
```

### Error: "Google API key not provided"

**Solution:**
1. Get API key from: https://makersuite.google.com/app/apikey
2. Add to config:
   ```yaml
   llm:
     api_key: "YOUR_ACTUAL_API_KEY_HERE"
   ```

### Error: "unsupported LLM provider"

**Valid providers:** `gemini`, `ollama`, `grok`

**Solution:**
```yaml
llm:
  provider: "gemini"  # Must be exactly: gemini, ollama, or grok
```

## Python Service Issues

### Error: "failed to connect to Python service"

**Check if service is running:**
```bash
curl http://localhost:8000/health
```

**If not running, start it:**
```bash
cd python-service
source prbot-venv/bin/activate  # Windows: prbot-venv\Scripts\activate
python main.py
```

**Check if port 8000 is already in use:**
```bash
# Unix/Mac
lsof -ti:8000

# Windows
netstat -ano | findstr :8000
```

**Solution:** Kill the process or change port in config:
```yaml
python_service:
  url: "http://localhost:8001"  # Use different port
```

Then start service on new port:
```bash
uvicorn main:app --host 0.0.0.0 --port 8001
```

### Error: "Module not found" in Python

**Solution:**
```bash
cd python-service
source prbot-venv/bin/activate
pip install -r requirements.txt
```

## GitHub API Issues

### Error: "authentication failed"

**Causes:**
1. Missing GitHub token
2. Invalid token
3. Token doesn't have required permissions

**Solution:**
1. Generate new token: https://github.com/settings/tokens
2. Required scopes: `repo` (for private repos) or `public_repo` (for public only)
3. Add to config:
   ```yaml
   github:
     token: "ghp_YOUR_TOKEN_HERE"
   ```

### Error: "PR not found"

**Possible causes:**
1. PR doesn't exist
2. Private repo without proper token
3. Invalid URL format

**Valid URL format:**
```
https://github.com/owner/repo/pull/123
```

### Error: "rate limit exceeded"

**GitHub Rate Limits:**
- With token: 5,000 requests/hour
- Without token: 60 requests/hour

**Solution:**
1. Ensure GitHub token is configured
2. Wait for rate limit to reset (check headers)
3. Check rate limit status:
   ```bash
   curl -H "Authorization: token YOUR_TOKEN" \
     https://api.github.com/rate_limit
   ```

## Ollama Issues

### Error: "Could not connect to Ollama"

**Check if Ollama is running:**
```bash
curl http://localhost:11434/api/tags
```

**Start Ollama:**
```bash
ollama serve
```

**Pull a model if not available:**
```bash
ollama pull llama3
# or
ollama pull codellama
ollama pull mistral
```

**List available models:**
```bash
ollama list
```

## Build Issues

### Go Build Errors

**Error: "cannot find module"**
```bash
go mod tidy
go mod download
```

**Error: "package not found"**
```bash
go get github.com/spf13/cobra@latest
go get github.com/google/go-github/v58@latest
go get golang.org/x/oauth2@latest
go get gopkg.in/yaml.v3@latest
```

### Python Dependency Issues

**Error: "No module named 'fastapi'"**
```bash
cd python-service
python -m venv prbot-venv
source prbot-venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## Performance Issues

### Reviews Taking Too Long

**Normal timeframes:**
- Small PR (< 10 files): 5-15 seconds
- Medium PR (10-50 files): 15-30 seconds
- Large PR (50+ files): 30-60 seconds

**If taking longer:**

1. **Check diff size:**
   ```bash
   # Large diffs take longer
   # Consider reviewing smaller PRs or splitting large ones
   ```

2. **Use faster model:**
   ```yaml
   llm:
     model: "gemini-1.5-flash"  # Faster than gemini-1.5-pro
   ```

3. **Check network connection:**
   ```bash
   ping api.google.com
   ```

## Output Issues

### Error: "failed to write markdown file"

**Causes:**
1. No write permission in directory
2. Invalid output directory path

**Solution:**
```yaml
output:
  directory: ""  # Leave empty for current directory
  # or
  directory: "/path/to/writable/directory"
```

### Markdown Not Displaying Properly

**Ensure you're viewing with a markdown renderer:**
- VS Code: Preview with Ctrl+Shift+V
- GitHub: Just view the .md file
- Terminal: Use `glow` or `mdless`

```bash
# Install glow for terminal markdown viewing
brew install glow  # Mac
# or
go install github.com/charmbracelet/glow@latest

# View markdown
glow pr-123-review.md
```

## Common Error Messages

### "Gemini API error: 400 Invalid argument"

**Cause:** Invalid model name or configuration

**Solution:**
```yaml
llm:
  model: "gemini-1.5-pro"  # Not "gemini-2.5-pro"
```

Valid models:
- `gemini-1.5-pro`
- `gemini-1.5-flash`
- `gemini-2.0-flash-exp` (experimental)

### "Error parsing JSON response"

**Cause:** LLM didn't return valid JSON

**This is rare but can happen with:**
1. Very small diffs (not enough context)
2. Unusual file formats
3. LLM hallucination

**Solution:**
- Retry the request
- Try a different model
- Check if the PR has actual code changes

## Debug Mode

### Enable Verbose Logging

**Python Service:**
```python
# Edit python-service/main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

**Check Logs:**
```bash
# Python service logs
tail -f python-service/app.log

# System logs (if configured)
journalctl -u pr-bot -f
```

## Getting Help

If none of these solutions work:

1. **Check existing issues:** https://github.com/yourusername/pr-bot/issues
2. **Create a new issue with:**
   - Error message (full output)
   - Your config (redact API keys!)
   - OS and version info
   - Steps to reproduce

3. **Provide diagnostic info:**
   ```bash
   # Go version
   go version

   # Python version
   python --version

   # Check service health
   curl http://localhost:8000/health

   # Check config
   cat ~/.pr-bot/config.yaml | grep -v "api_key\|token"
   ```

## Quick Fixes Checklist

- [ ] Python service is running (`curl http://localhost:8000/health`)
- [ ] Config file exists (`~/.pr-bot/config.yaml`)
- [ ] GitHub token is valid and has correct scopes
- [ ] LLM API key is correct (for Gemini/Grok)
- [ ] Model name is correct (`gemini-1.5-pro` not `gemini-2.5-pro`)
- [ ] Not hitting rate limits (wait 60 seconds and retry)
- [ ] Dependencies are installed (`pip install -r requirements.txt`)
- [ ] Using correct PR URL format

## Model Recommendations

| Use Case | Recommended Model | Why |
|----------|------------------|-----|
| Free tier, best quality | `gemini-1.5-pro` | Most capable, but slower |
| Free tier, speed | `gemini-1.5-flash` | Faster, higher rate limits |
| No API limits | `ollama` + `llama3` | Local, unlimited, free |
| Large PRs | `gemini-1.5-pro` | Better for complex analysis |
| Quick checks | `gemini-1.5-flash` | Faster turnaround |
