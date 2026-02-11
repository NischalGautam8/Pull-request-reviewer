.PHONY: help build install run-service test clean

help:
	@echo "PR Bot - Available Commands:"
	@echo "  make build        - Build the Go CLI"
	@echo "  make install      - Install Python dependencies"
	@echo "  make run-service  - Start the Python FastAPI service"
	@echo "  make test         - Run tests"
	@echo "  make clean        - Clean build artifacts"
	@echo "  make setup        - Complete setup (install + build)"

build:
	@echo "Building Go CLI..."
	go build -o pr-bot cmd/pr-bot/main.go cmd/pr-bot/review.go
	@echo "Build complete: ./pr-bot"

build-windows:
	@echo "Building Go CLI for Windows..."
	go build -o pr-bot.exe cmd/pr-bot/main.go cmd/pr-bot/review.go
	@echo "Build complete: pr-bot.exe"

install:
	@echo "Setting up Python virtual environment..."
	cd python-service && python3 -m venv venv
	@echo "Installing Python dependencies..."
	cd python-service && . venv/bin/activate && pip install -r requirements.txt
	@echo "Python dependencies installed"

install-windows:
	@echo "Setting up Python virtual environment..."
	cd python-service && python -m venv venv
	@echo "Installing Python dependencies..."
	cd python-service && venv\Scripts\activate.bat && pip install -r requirements.txt
	@echo "Python dependencies installed"

run-service:
	@echo "Starting Python FastAPI service..."
	cd python-service && . venv/bin/activate && python main.py

run-service-windows:
	@echo "Starting Python FastAPI service..."
	cd python-service && venv\Scripts\activate.bat && python main.py

setup: install build
	@echo ""
	@echo "Setup complete!"
	@echo ""
	@echo "Next steps:"
	@echo "1. Copy configs/config.example.yaml to ~/.pr-bot/config.yaml"
	@echo "2. Edit ~/.pr-bot/config.yaml with your credentials"
	@echo "3. Run 'make run-service' to start the Python service"
	@echo "4. Run './pr-bot review <PR_URL>' to review a PR"

setup-windows: install-windows build-windows
	@echo ""
	@echo "Setup complete!"
	@echo ""
	@echo "Next steps:"
	@echo "1. Copy configs\config.example.yaml to %USERPROFILE%\.pr-bot\config.yaml"
	@echo "2. Edit the config file with your credentials"
	@echo "3. Run 'make run-service-windows' to start the Python service"
	@echo "4. Run 'pr-bot.exe review <PR_URL>' to review a PR"

test:
	@echo "Running Go tests..."
	go test -v ./...
	@echo "Running Python tests..."
	cd python-service && . venv/bin/activate && pytest

clean:
	@echo "Cleaning build artifacts..."
	rm -f pr-bot pr-bot.exe
	rm -f pr-*-review.md
	rm -rf python-service/__pycache__
	rm -rf python-service/providers/__pycache__
	@echo "Clean complete"

deps:
	@echo "Installing Go dependencies..."
	go mod tidy
	go mod download
	@echo "Go dependencies installed"
