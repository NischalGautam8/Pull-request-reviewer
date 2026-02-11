# Testing Guide for PR Bot

## Manual Testing Checklist

### Prerequisites
- [ ] Go 1.21+ installed
- [ ] Python 3.9+ installed
- [ ] GitHub token generated
- [ ] At least one LLM provider configured (Gemini/Ollama/Grok)

### 1. Setup Testing

#### Test: Initial Setup
```bash
# Run setup script
./start.sh  # or start.bat on Windows

# Expected:
✅ Python venv created
✅ Dependencies installed
✅ Go binary built
✅ Config file created at ~/.pr-bot/config.yaml
```

#### Test: Config Validation
```bash
# Test with missing config
rm ~/.pr-bot/config.yaml
./pr-bot review https://github.com/test/test/pull/1

# Expected:
❌ Error: "config file not found"

# Test with invalid provider
# Edit config.yaml, set provider: "invalid"
./pr-bot review https://github.com/test/test/pull/1

# Expected:
❌ Error: "unsupported LLM provider: invalid"

# Test with missing API key
# Edit config.yaml, remove api_key for gemini
./pr-bot review https://github.com/test/test/pull/1

# Expected:
❌ Error: "Google Gemini API key is required"
```

### 2. Python Service Testing

#### Test: Service Startup
```bash
cd python-service
source venv/bin/activate  # or venv\Scripts\activate on Windows
python main.py

# Expected:
✅ Service starts on port 8000
✅ No startup errors
```

#### Test: Health Check
```bash
curl http://localhost:8000/health

# Expected:
{"status":"healthy","timestamp":1234567890.123}
```

#### Test: Root Endpoint
```bash
curl http://localhost:8000/

# Expected:
{"message":"PR Bot LLM Service","version":"1.0.0"}
```

### 3. LLM Provider Testing

#### Test: Google Gemini
```yaml
# config.yaml
llm:
  provider: "gemini"
  api_key: "YOUR_VALID_KEY"
  model: "gemini-1.5-pro"
```
```bash
./pr-bot review https://github.com/owner/repo/pull/123

# Expected:
✅ PR fetched successfully
✅ Analysis completes
✅ Markdown generated
```

#### Test: Ollama (Local)
```bash
# Start Ollama
ollama serve
ollama pull llama3
```
```yaml
# config.yaml
llm:
  provider: "ollama"
  model: "llama3"
  options:
    base_url: "http://localhost:11434"
```
```bash
./pr-bot review https://github.com/owner/repo/pull/123

# Expected:
✅ Connects to Ollama
✅ Review completes
```

#### Test: Grok
```yaml
# config.yaml
llm:
  provider: "grok"
  api_key: "YOUR_VALID_KEY"
  model: "grok-beta"
```
```bash
./pr-bot review https://github.com/owner/repo/pull/123

# Expected:
✅ Connects to Grok API
✅ Review completes
```

### 4. GitHub Integration Testing

#### Test: Valid PR URL
```bash
./pr-bot review https://github.com/torvalds/linux/pull/1

# Expected:
✅ PR fetched
✅ Diff retrieved
```

#### Test: Invalid PR URL
```bash
./pr-bot review https://invalid-url

# Expected:
❌ Error: "invalid GitHub PR URL format"
```

#### Test: Nonexistent PR
```bash
./pr-bot review https://github.com/owner/repo/pull/999999999

# Expected:
❌ Error: "PR not found"
```

#### Test: Private Repo Without Token
```bash
# Remove github.token from config
./pr-bot review https://github.com/private/repo/pull/1

# Expected:
❌ Error: "authentication failed" or "PR not found"
```

#### Test: Rate Limiting
```bash
# Make 60+ requests in quick succession without token
# Expected:
❌ Error: "rate limit exceeded"
```

### 5. Output Testing

#### Test: Markdown Generation
```bash
./pr-bot review https://github.com/owner/repo/pull/123

# Expected:
✅ Markdown printed to stdout
✅ File created: pr-123-review.md
✅ File contains all sections:
   - Summary
   - Key Changes
   - Quality Issues
   - Suggestions
```

#### Test: Custom Output Directory
```yaml
# config.yaml
output:
  directory: "/path/to/output"
```
```bash
./pr-bot review https://github.com/owner/repo/pull/123

# Expected:
✅ File created in specified directory
```

#### Test: Custom Instructions
```yaml
# config.yaml
review:
  custom_instructions: "Focus on security vulnerabilities"
```
```bash
./pr-bot review https://github.com/owner/repo/pull/123

# Expected:
✅ Review includes security focus
```

### 6. Error Handling Testing

#### Test: Python Service Down
```bash
# Stop Python service
pkill -f "python main.py"

# Try review
./pr-bot review https://github.com/owner/repo/pull/123

# Expected:
❌ Error: "failed to connect to Python service"
❌ Helpful message about starting service
```

#### Test: LLM API Failure
```yaml
# Use invalid API key
llm:
  api_key: "invalid_key"
```
```bash
./pr-bot review https://github.com/owner/repo/pull/123

# Expected:
❌ Error from LLM provider
🔄 Retry attempts shown
```

#### Test: Large PR
```bash
# Find a PR with 100+ changed files
./pr-bot review https://github.com/owner/repo/pull/large-pr

# Expected:
⚠️  May take longer
✅ Completes or times out gracefully
```

### 7. End-to-End Testing

#### Test: Complete Workflow
```bash
# 1. Start fresh
rm -rf ~/.pr-bot
make clean

# 2. Setup
make setup

# 3. Configure
cp configs/config.example.yaml ~/.pr-bot/config.yaml
# Edit with valid credentials

# 4. Start service
make run-service &

# 5. Wait for service
sleep 5

# 6. Review a real PR
./pr-bot review https://github.com/spf13/cobra/pull/1

# Expected:
✅ Complete workflow succeeds
✅ Review generated
✅ File saved
```

## Automated Testing (Future)

### Unit Tests to Add

#### Go Tests
```bash
# Test config parsing
go test ./internal/config -v

# Test GitHub client
go test ./internal/github -v

# Test HTTP client
go test ./internal/client -v

# Test markdown formatter
go test ./internal/markdown -v
```

#### Python Tests
```bash
# Test providers
pytest python-service/tests/test_providers.py -v

# Test API endpoints
pytest python-service/tests/test_api.py -v
```

### Integration Tests
```bash
# Test full workflow with mock LLM
pytest python-service/tests/test_integration.py -v
```

## Performance Testing

### Response Time Testing
```bash
time ./pr-bot review https://github.com/owner/repo/pull/123

# Expected:
✅ < 30 seconds for typical PR
```

### Load Testing
```bash
# Use multiple processes
for i in {1..10}; do
  ./pr-bot review https://github.com/owner/repo/pull/$i &
done
wait

# Expected:
✅ All complete successfully
✅ No service crashes
```

## Debugging

### Enable Verbose Logging

#### Python Service
```python
# In python-service/main.py
logging.basicConfig(level=logging.DEBUG)
```

#### Go CLI
```bash
# Add debug flag in future version
./pr-bot review --debug https://github.com/owner/repo/pull/123
```

### Common Issues

**Issue: "Module not found" in Python**
```bash
# Solution:
cd python-service
pip install -r requirements.txt
```

**Issue: "Cannot find module" in Go**
```bash
# Solution:
go mod tidy
go mod download
```

**Issue: Port 8000 already in use**
```bash
# Solution:
lsof -ti:8000 | xargs kill  # Unix
netstat -ano | findstr :8000  # Windows, then kill PID
```

## Test Data

### Sample PRs for Testing
1. **Small PR**: https://github.com/spf13/cobra/pull/1 (< 10 files)
2. **Medium PR**: Any PR with 10-50 files
3. **Large PR**: Any PR with 100+ files
4. **Different Languages**: Test with Go, Python, JavaScript, etc.

### Expected Review Output Structure
```markdown
# Pull Request Review: #123
**Repository:** owner/repo
**Title:** PR title
**Generated:** timestamp
**Overall Rating:** APPROVED/APPROVED_WITH_COMMENTS/NEEDS_CHANGES

---

## Summary
[2-3 sentence overview]

## Key Changes
- Change 1
- Change 2
- Change 3

## Code Quality Issues
### High Priority
🐛 **Bug** - `file.go:123`
[Description]

### Medium Priority
⚡ **Performance** - `file.go:456`
[Description]

## Suggested Improvements
### 1. Title
[Description]
**File:** `path/to/file`

---
*Review completed in X.XX seconds*
*Generated by PR Bot*
```

## Acceptance Criteria

All tests pass when:
- ✅ Setup completes without errors
- ✅ All 3 LLM providers work
- ✅ GitHub API integration works
- ✅ Error handling is graceful
- ✅ Output is well-formatted
- ✅ Performance is acceptable (< 30s)

## Test Report Template

```markdown
# PR Bot Test Report

**Date:** YYYY-MM-DD
**Tester:** [Name]
**Version:** [Git commit hash]

## Environment
- OS: [Windows/macOS/Linux]
- Go Version: [version]
- Python Version: [version]

## Test Results
| Test Category | Pass | Fail | Notes |
|---------------|------|------|-------|
| Setup         | ✅   |      |       |
| Config        | ✅   |      |       |
| Python Service| ✅   |      |       |
| Gemini        | ✅   |      |       |
| Ollama        | ✅   |      |       |
| Grok          | ✅   |      |       |
| GitHub API    | ✅   |      |       |
| Output        | ✅   |      |       |
| Error Handling| ✅   |      |       |

## Issues Found
1. [Issue description]
2. [Issue description]

## Recommendations
1. [Recommendation]
2. [Recommendation]
```
