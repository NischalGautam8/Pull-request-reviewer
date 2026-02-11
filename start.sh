#!/bin/bash

# Startup script for PR Bot

echo "PR Bot Startup Script"
echo "===================="
echo ""

# Check if Python virtual environment exists
if [ ! -d "python-service/venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv python-service/venv
    echo ""
fi

# Activate virtual environment and install dependencies
echo "Installing Python dependencies..."
source python-service/venv/bin/activate
pip install -r python-service/requirements.txt
echo ""

# Check if config exists
if [ ! -f "$HOME/.pr-bot/config.yaml" ]; then
    echo "Config file not found!"
    echo "Creating config directory and copying example config..."
    mkdir -p ~/.pr-bot
    cp configs/config.example.yaml ~/.pr-bot/config.yaml
    echo ""
    echo "Please edit ~/.pr-bot/config.yaml with your credentials:"
    echo "  - GitHub token"
    echo "  - LLM provider API key"
    echo ""
    echo "Then run this script again."
    exit 1
fi

# Build Go CLI
echo "Building Go CLI..."
go build -o pr-bot cmd/pr-bot/main.go cmd/pr-bot/review.go
echo ""

# Start Python service in background
echo "Starting Python FastAPI service..."
cd python-service
python main.py &
PYTHON_PID=$!
cd ..
echo "Python service started (PID: $PYTHON_PID)"
echo ""

# Wait for service to be ready
echo "Waiting for Python service to be ready..."
for i in {1..10}; do
    if curl -s http://localhost:8000/health > /dev/null; then
        echo "Python service is ready!"
        echo ""
        break
    fi
    sleep 1
done

echo "===================="
echo "PR Bot is ready!"
echo ""
echo "Usage:"
echo "  ./pr-bot review https://github.com/owner/repo/pull/123"
echo ""
echo "To stop the Python service:"
echo "  kill $PYTHON_PID"
echo ""
