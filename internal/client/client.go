package client

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"time"
)

// LLMClient handles communication with the Python LLM service
type LLMClient struct {
	baseURL    string
	httpClient *http.Client
}

// NewLLMClient creates a new LLM client
func NewLLMClient(baseURL string) *LLMClient {
	return &LLMClient{
		baseURL: baseURL,
		httpClient: &http.Client{
			Timeout: 30 * time.Minute, // LLM calls can take time, especially local ones
		},
	}
}

// PRInfo contains PR metadata
type PRInfo struct {
	Owner  string `json:"owner"`
	Repo   string `json:"repo"`
	Number int    `json:"number"`
	Title  string `json:"title"`
}

// ReviewRequest represents the request payload for review
type ReviewRequest struct {
	Diff               string            `json:"diff"`
	Provider           string            `json:"provider"`
	CustomInstructions string            `json:"custom_instructions,omitempty"`
	PRInfo             PRInfo            `json:"pr_info"`
	LLMConfig          map[string]string `json:"llm_config,omitempty"`
}

// Review represents the response from the LLM service
type Review struct {
	Summary        string         `json:"summary"`
	KeyChanges     []string       `json:"key_changes"`
	QualityIssues  []QualityIssue `json:"quality_issues"`
	Suggestions    []Suggestion   `json:"suggestions"`
	OverallRating  string         `json:"overall_rating"`
	ProcessingTime float64        `json:"processing_time"`
	Error          string         `json:"error,omitempty"`
}

// QualityIssue represents a code quality concern
type QualityIssue struct {
	Category    string `json:"category"` // bug, security, performance, style
	Severity    string `json:"severity"` // high, medium, low
	Description string `json:"description"`
	File        string `json:"file,omitempty"`
	Line        string `json:"line,omitempty"`
}

// Suggestion represents an improvement suggestion
type Suggestion struct {
	Title       string `json:"title"`
	Description string `json:"description"`
	File        string `json:"file,omitempty"`
}

// RequestReview sends a review request to the Python service with retry logic
func (c *LLMClient) RequestReview(req *ReviewRequest) (*Review, error) {
	maxRetries := 3
	var lastErr error

	for attempt := 1; attempt <= maxRetries; attempt++ {
		review, err := c.doRequest(req)
		if err == nil {
			return review, nil
		}

		lastErr = err

		// Check if it's a retryable error
		if !isRetryable(err) {
			return nil, err
		}

		if attempt < maxRetries {
			backoff := time.Duration(attempt*attempt) * time.Second
			fmt.Printf("Request failed (attempt %d/%d), retrying in %v...\n", attempt, maxRetries, backoff)
			time.Sleep(backoff)
		}
	}

	return nil, fmt.Errorf("failed after %d attempts: %w", maxRetries, lastErr)
}

// doRequest performs the actual HTTP request
func (c *LLMClient) doRequest(req *ReviewRequest) (*Review, error) {
	payload, err := json.Marshal(req)
	if err != nil {
		return nil, fmt.Errorf("failed to marshal request: %w", err)
	}

	resp, err := c.httpClient.Post(
		fmt.Sprintf("%s/review", c.baseURL),
		"application/json",
		bytes.NewBuffer(payload),
	)
	if err != nil {
		return nil, fmt.Errorf("failed to connect to Python service at %s: %w\n\nPlease ensure the Python service is running", c.baseURL, err)
	}
	defer resp.Body.Close()

	body, err := io.ReadAll(resp.Body)
	if err != nil {
		return nil, fmt.Errorf("failed to read response: %w", err)
	}

	if resp.StatusCode != http.StatusOK {
		return nil, fmt.Errorf("Python service returned error (status %d): %s", resp.StatusCode, string(body))
	}

	var review Review
	if err := json.Unmarshal(body, &review); err != nil {
		return nil, fmt.Errorf("failed to parse response: %w", err)
	}

	if review.Error != "" {
		return nil, fmt.Errorf("LLM service error: %s", review.Error)
	}

	return &review, nil
}

// isRetryable determines if an error should trigger a retry
func isRetryable(err error) bool {
	if err == nil {
		return false
	}
	errMsg := err.Error()
	// Retry on network errors and rate limits
	return bytes.Contains([]byte(errMsg), []byte("connection")) ||
		bytes.Contains([]byte(errMsg), []byte("timeout")) ||
		bytes.Contains([]byte(errMsg), []byte("rate limit"))
}

// HealthCheck verifies the Python service is running
func (c *LLMClient) HealthCheck() error {
	resp, err := c.httpClient.Get(fmt.Sprintf("%s/health", c.baseURL))
	if err != nil {
		return fmt.Errorf("Python service is not reachable at %s: %w", c.baseURL, err)
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		return fmt.Errorf("Python service health check failed with status: %d", resp.StatusCode)
	}

	return nil
}
