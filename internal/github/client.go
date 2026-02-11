package github

import (
	"context"
	"fmt"
	"net/http"
	"regexp"
	"strconv"
	"time"

	"github.com/google/go-github/v58/github"
	"golang.org/x/oauth2"
)

// PRInfo contains information about a pull request
type PRInfo struct {
	Owner  string
	Repo   string
	Number int
	Title  string
	Body   string
}

// Client wraps the GitHub API client
type Client struct {
	gh    *github.Client
	token string
}

// NewClient creates a new GitHub client
func NewClient(token string) *Client {
	var httpClient *http.Client
	if token != "" {
		ts := oauth2.StaticTokenSource(
			&oauth2.Token{AccessToken: token},
		)
		httpClient = oauth2.NewClient(context.Background(), ts)
	} else {
		httpClient = &http.Client{Timeout: 30 * time.Second}
	}

	return &Client{
		gh:    github.NewClient(httpClient),
		token: token,
	}
}

// ParsePRURL parses a GitHub PR URL and extracts owner, repo, and PR number
func (c *Client) ParsePRURL(url string) (*PRInfo, error) {
	// Match: https://github.com/owner/repo/pull/123
	re := regexp.MustCompile(`github\.com/([^/]+)/([^/]+)/pull/(\d+)`)
	matches := re.FindStringSubmatch(url)

	if len(matches) != 4 {
		return nil, fmt.Errorf("invalid GitHub PR URL format. Expected: https://github.com/owner/repo/pull/123")
	}

	number, err := strconv.Atoi(matches[3])
	if err != nil {
		return nil, fmt.Errorf("invalid PR number: %w", err)
	}

	ctx := context.Background()
	pr, resp, err := c.gh.PullRequests.Get(ctx, matches[1], matches[2], number)
	if err != nil {
		if resp != nil && resp.StatusCode == http.StatusNotFound {
			return nil, fmt.Errorf("PR not found. Please check the URL and your GitHub token permissions")
		}
		if resp != nil && resp.StatusCode == http.StatusUnauthorized {
			return nil, fmt.Errorf("authentication failed. Please check your GitHub token")
		}
		if resp != nil && resp.StatusCode == http.StatusForbidden {
			return nil, fmt.Errorf("rate limit exceeded or insufficient permissions. Please check your GitHub token")
		}
		return nil, fmt.Errorf("failed to fetch PR details: %w", err)
	}

	return &PRInfo{
		Owner:  matches[1],
		Repo:   matches[2],
		Number: number,
		Title:  pr.GetTitle(),
		Body:   pr.GetBody(),
	}, nil
}

// FetchPRDiff retrieves the diff for a pull request
func (c *Client) FetchPRDiff(prInfo *PRInfo) (string, error) {
	ctx := context.Background()

	// Get PR files with changes
	opts := &github.ListOptions{PerPage: 100}
	var allFiles []*github.CommitFile

	for {
		files, resp, err := c.gh.PullRequests.ListFiles(ctx, prInfo.Owner, prInfo.Repo, prInfo.Number, opts)
		if err != nil {
			if resp != nil && resp.StatusCode == http.StatusForbidden {
				return "", fmt.Errorf("rate limit exceeded. Please try again later or check your GitHub token")
			}
			return "", fmt.Errorf("failed to fetch PR files: %w", err)
		}

		allFiles = append(allFiles, files...)

		if resp.NextPage == 0 {
			break
		}
		opts.Page = resp.NextPage
	}

	// Build unified diff
	var diff string
	for _, file := range allFiles {
		if file.Patch != nil {
			diff += fmt.Sprintf("diff --git a/%s b/%s\n", file.GetFilename(), file.GetFilename())
			diff += fmt.Sprintf("--- a/%s\n", file.GetFilename())
			diff += fmt.Sprintf("+++ b/%s\n", file.GetFilename())
			diff += *file.Patch + "\n\n"
		}
	}

	if diff == "" {
		return "", fmt.Errorf("no diff found for PR #%d", prInfo.Number)
	}

	return diff, nil
}
