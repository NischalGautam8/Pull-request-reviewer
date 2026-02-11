package config

import (
	"fmt"
	"os"
	"path/filepath"

	"gopkg.in/yaml.v3"
)

// Config represents the application configuration
type Config struct {
	GitHub struct {
		Token string `yaml:"token"`
	} `yaml:"github"`

	LLM struct {
		Provider string            `yaml:"provider"` // gemini, ollama, grok
		APIKey   string            `yaml:"api_key"`
		Model    string            `yaml:"model"`
		Options  map[string]string `yaml:"options"`
	} `yaml:"llm"`

	PythonService struct {
		URL string `yaml:"url"`
	} `yaml:"python_service"`

	Review struct {
		CustomInstructions string `yaml:"custom_instructions"`
	} `yaml:"review"`

	Output struct {
		Directory string `yaml:"directory"`
	} `yaml:"output"`
}

// Load reads and parses the configuration file
func Load(cfgFile string) (*Config, error) {
	// Determine config file path
	if cfgFile == "" {
		home, err := os.UserHomeDir()
		if err != nil {
			return nil, fmt.Errorf("failed to get home directory: %w", err)
		}
		cfgFile = filepath.Join(home, ".pr-bot", "config.yaml")
	}

	// Read config file
	data, err := os.ReadFile(cfgFile)
	if err != nil {
		if os.IsNotExist(err) {
			return nil, fmt.Errorf("config file not found: %s\n\nPlease create a config file. See example at: configs/config.example.yaml", cfgFile)
		}
		return nil, fmt.Errorf("failed to read config file: %w", err)
	}

	// Parse YAML
	var cfg Config
	if err := yaml.Unmarshal(data, &cfg); err != nil {
		return nil, fmt.Errorf("failed to parse config file: %w", err)
	}

	// Set defaults
	if cfg.LLM.Provider == "" {
		cfg.LLM.Provider = "gemini"
	}

	if cfg.PythonService.URL == "" {
		cfg.PythonService.URL = "http://localhost:8000"
	}

	// Validate required fields based on provider
	switch cfg.LLM.Provider {
	case "gemini":
		if cfg.LLM.APIKey == "" {
			return nil, fmt.Errorf("Google Gemini API key is required. Please add 'api_key' under 'llm' in config")
		}
		if cfg.LLM.Model == "" {
			cfg.LLM.Model = "gemini-2.5-pro"
		}
	case "ollama":
		if cfg.LLM.Model == "" {
			cfg.LLM.Model = "llama3"
		}
		// Get Ollama URL from options or use default
		if cfg.LLM.Options == nil {
			cfg.LLM.Options = make(map[string]string)
		}
		if cfg.LLM.Options["base_url"] == "" {
			cfg.LLM.Options["base_url"] = "http://localhost:11434"
		}
	case "grok":
		if cfg.LLM.APIKey == "" {
			return nil, fmt.Errorf("Grok API key is required. Please add 'api_key' under 'llm' in config")
		}
		if cfg.LLM.Model == "" {
			cfg.LLM.Model = "grok-beta"
		}
	default:
		return nil, fmt.Errorf("unsupported LLM provider: %s (supported: gemini, ollama, grok)", cfg.LLM.Provider)
	}

	return &cfg, nil
}
