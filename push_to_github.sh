#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# push_to_github.sh
# Initializes the repo and pushes to GitHub using your token.
#
# Usage:
#   bash push_to_github.sh <github-token> <github-username> [repo-name] [private]
#
# Examples:
#   bash push_to_github.sh ghp_xxxx myusername
#   bash push_to_github.sh ghp_xxxx myusername react-agent true
#
# Or set env vars instead of args:
#   export GITHUB_TOKEN=ghp_xxxx
#   export GITHUB_USER=myusername
#   bash push_to_github.sh
# ─────────────────────────────────────────────────────────────

set -euo pipefail

# ── Resolve inputs ────────────────────────────────────────────
GH_TOKEN="${1:-${GITHUB_TOKEN:-}}"
GH_USER="${2:-${GITHUB_USER:-}}"
REPO_NAME="${3:-react-agent}"
PRIVATE="${4:-false}"
COMMIT_MSG="Initial commit: ReAct AI Agent — Claude + LangChain + FastAPI + Docker"

# ── Validate ──────────────────────────────────────────────────
if [[ -z "$GH_TOKEN" ]]; then
  echo "❌ GitHub token required."
  echo "   Usage: bash push_to_github.sh <token> <username>"
  echo "   Get a token at: https://github.com/settings/tokens (needs 'repo' scope)"
  exit 1
fi

if [[ -z "$GH_USER" ]]; then
  echo "❌ GitHub username required."
  echo "   Usage: bash push_to_github.sh <token> <username>"
  exit 1
fi

echo ""
echo "🤖 ReAct Agent — GitHub Push"
echo "─────────────────────────────"
echo "   User:    $GH_USER"
echo "   Repo:    $REPO_NAME"
echo "   Private: $PRIVATE"
echo ""

# ── Create GitHub repo ────────────────────────────────────────
echo "📦 Creating GitHub repository..."

HTTP_CODE=$(curl -s -o /tmp/gh_response.json -w "%{http_code}" \
  -X POST https://api.github.com/user/repos \
  -H "Authorization: token $GH_TOKEN" \
  -H "Accept: application/vnd.github+json" \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"$REPO_NAME\",
    \"description\": \"ReAct AI Agent — Anthropic Claude + LangChain + FastAPI + Docker\",
    \"private\": $PRIVATE,
    \"auto_init\": false
  }")

case "$HTTP_CODE" in
  201)
    echo "✅ Repository created!"
    ;;
  422)
    echo "⚠️  Repository already exists — pushing to existing repo."
    ;;
  401)
    echo "❌ Authentication failed. Check your token has 'repo' scope."
    exit 1
    ;;
  *)
    echo "❌ GitHub API error (HTTP $HTTP_CODE):"
    cat /tmp/gh_response.json
    exit 1
    ;;
esac

# ── Git setup ─────────────────────────────────────────────────
echo ""
echo "🔧 Setting up git..."

if [[ ! -d ".git" ]]; then
  git init
  echo "   Initialized new git repository."
fi

git config user.email "agent@react-agent.local" 2>/dev/null || true
git config user.name "$GH_USER" 2>/dev/null || true

git add .
git commit -m "$COMMIT_MSG" 2>/dev/null || echo "   (Nothing new to commit)"
git branch -M main

# ── Set remote ────────────────────────────────────────────────
REMOTE_URL="https://${GH_TOKEN}@github.com/${GH_USER}/${REPO_NAME}.git"
git remote remove origin 2>/dev/null || true
git remote add origin "$REMOTE_URL"

# ── Push ──────────────────────────────────────────────────────
echo "🚀 Pushing to GitHub..."
git push -u origin main --force

echo ""
echo "✅ Successfully pushed!"
echo ""
echo "   🔗 https://github.com/${GH_USER}/${REPO_NAME}"
echo ""
echo "─── Next Steps ──────────────────────────────────────────"
echo "  1. Add API keys:  cp .env.example .env && nano .env"
echo "  2. Run:           docker compose up --build"
echo "  3. API docs:      http://localhost:8000/docs"
echo "─────────────────────────────────────────────────────────"
