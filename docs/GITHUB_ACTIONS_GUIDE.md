# GitHub Actions User Guide

## Champions Club AI Agent - CI/CD & Testing Workflows

This guide explains all GitHub Actions workflows in this project and how to use them effectively.

---

## Table of Contents

1. [Overview](#overview)
2. [Workflow Files](#workflow-files)
3. [CI/CD Pipeline (ci.yml)](#cicd-pipeline-ciyml)
4. [Sandbox Test Environment (sandbox-test.yml)](#sandbox-test-environment-sandbox-testyml)
5. [How to Use](#how-to-use)
6. [Viewing Results](#viewing-results)
7. [Troubleshooting](#troubleshooting)

---

## Overview

This project has **2 GitHub Actions workflow files**:

| File | Purpose | When It Runs |
|------|---------|--------------|
| `ci.yml` | CI/CD Pipeline (lint, test, build, deploy) | Push to main/develop, PRs |
| `sandbox-test.yml` | Full integration testing with Ollama LLM | Push to any branch, PRs, manual |

### Workflow Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     GitHub Actions                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ci.yml (CI/CD Pipeline)                                        │
│  ┌──────┐    ┌──────┐    ┌───────┐    ┌────────┐               │
│  │ Lint │───▶│ Test │───▶│ Build │───▶│ Deploy │               │
│  └──────┘    └──────┘    └───────┘    └────────┘               │
│                                                                  │
│  sandbox-test.yml (Integration Tests)                           │
│  ┌────────┐    ┌───────┐    ┌─────────┐    ┌───────────┐       │
│  │ Ollama │───▶│ Setup │───▶│ API     │───▶│ Scenarios │       │
│  │ Service│    │ & Pull│    │ Tests   │    │ Tests     │       │
│  └────────┘    └───────┘    └─────────┘    └───────────┘       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Workflow Files

### File Locations

```
.github/
└── workflows/
    ├── ci.yml              # CI/CD Pipeline
    └── sandbox-test.yml    # Sandbox Integration Tests
```

---

## CI/CD Pipeline (ci.yml)

**Location:** `.github/workflows/ci.yml`

### Purpose
Standard CI/CD pipeline for code quality, testing, building Docker images, and deployment.

### Trigger Events

```yaml
on:
  push:
    branches: [main, develop]      # Runs on push to main or develop
  pull_request:
    branches: [main]               # Runs on PRs targeting main
```

### Jobs Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        ci.yml                                │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  JOB 1: lint                                                │
│  ├── Runs: Always                                           │
│  ├── Purpose: Code quality checks                           │
│  └── Actions:                                               │
│      ├── Ruff linter (Python linting)                       │
│      └── Ruff formatter (code style check)                  │
│                           │                                  │
│                           ▼                                  │
│  JOB 2: test (needs: lint)                                  │
│  ├── Runs: After lint passes                                │
│  ├── Purpose: Run pytest tests                              │
│  └── Actions:                                               │
│      ├── Install dependencies                               │
│      ├── Run pytest with coverage                           │
│      └── Upload coverage to Codecov                         │
│                           │                                  │
│                           ▼                                  │
│  JOB 3: build (needs: test)                                 │
│  ├── Runs: Only on push (not PRs)                          │
│  ├── Purpose: Build & push Docker image                     │
│  └── Actions:                                               │
│      ├── Login to GitHub Container Registry                 │
│      ├── Build Docker image                                 │
│      └── Push to ghcr.io                                    │
│                           │                                  │
│                           ▼                                  │
│  JOB 4: deploy (needs: build)                               │
│  ├── Runs: Only on push to main                            │
│  ├── Purpose: Deploy to production                          │
│  └── Actions:                                               │
│      └── Trigger deployment (customizable)                  │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Detailed Job Breakdown

#### Job 1: Lint & Format Check
```yaml
lint:
  name: Lint & Format Check
  runs-on: ubuntu-latest
```

**What it does:**
- Installs `ruff` (fast Python linter)
- Checks code for errors, style issues, imports
- Verifies code formatting matches standards

**Tools used:**
- `ruff check` - Finds bugs and style issues
- `ruff format --check` - Verifies code formatting

#### Job 2: Run Tests
```yaml
test:
  name: Run Tests
  needs: lint          # Waits for lint to pass
  runs-on: ubuntu-latest
```

**What it does:**
- Installs all project dependencies
- Runs pytest on `tests/` directory
- Generates code coverage report
- Uploads coverage to Codecov

**Environment variables:**
```yaml
env:
  API_KEY: test-api-key
  LLM_BASE_URL: http://localhost:8001/v1
```

#### Job 3: Build Docker Image
```yaml
build:
  name: Build Docker Image
  needs: test
  if: github.event_name == 'push'   # Only on push, not PRs
```

**What it does:**
- Builds Docker image from `Dockerfile`
- Pushes to GitHub Container Registry (ghcr.io)
- Creates tags: branch name, commit SHA, "latest"

**Docker tags created:**
- `ghcr.io/username/repo:main`
- `ghcr.io/username/repo:abc1234` (commit SHA)
- `ghcr.io/username/repo:latest` (on main branch)

#### Job 4: Deploy to Production
```yaml
deploy:
  name: Deploy to Production
  needs: build
  if: github.ref == 'refs/heads/main' && github.event_name == 'push'
  environment: production
```

**What it does:**
- Only runs on push to `main` branch
- Requires `production` environment approval (if configured)
- Placeholder for your deployment commands

**Customize deployment:**
```yaml
- name: Deploy notification
  run: |
    # Add your deployment commands here:
    # ssh user@server "docker-compose pull && docker-compose up -d"
    # or: kubectl apply -f k8s/
    # or: aws ecs update-service ...
```

---

## Sandbox Test Environment (sandbox-test.yml)

**Location:** `.github/workflows/sandbox-test.yml`

### Purpose
Full integration testing with a real Ollama LLM service. Tests the complete system end-to-end.

### Trigger Events

```yaml
on:
  push:
    branches: [main, develop, feature/*]   # All main branches + feature branches
  pull_request:
    branches: [main]
  workflow_dispatch:                        # Manual trigger button
```

### What Makes It Special

This workflow spins up an **actual Ollama LLM service** using Docker, pulls a real model, and tests the AI responses!

```
┌─────────────────────────────────────────────────────────────┐
│                   sandbox-test.yml                           │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  SERVICES (Docker containers)                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  ollama:                                             │   │
│  │    image: ollama/ollama:latest                      │   │
│  │    ports: 11434:11434                               │   │
│  │    healthcheck: curl http://localhost:11434/api/tags│   │
│  └─────────────────────────────────────────────────────┘   │
│                                                              │
│  STEPS (Sequential)                                         │
│                                                              │
│  1. Checkout code                                           │
│  2. Setup Python 3.11                                       │
│  3. Cache pip packages                                      │
│  4. Install dependencies                                    │
│  5. Wait for Ollama service                                 │
│  6. Pull llama3.2:1b model                                  │
│  7. Create .env file                                        │
│  8. Index knowledge base                                    │
│  9. Run unit tests                                          │
│  10. Start API server                                       │
│  11. Test all endpoints                                     │
│  12. Run conversation scenarios                             │
│  13. Test intent classification                             │
│  14. Print summary                                          │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Detailed Step Breakdown

#### Step 1-4: Environment Setup
```yaml
- name: Checkout code
- name: Set up Python
- name: Cache pip packages      # Speeds up builds
- name: Install dependencies
```

#### Step 5: Wait for Ollama
```yaml
- name: Wait for Ollama to be ready
  run: |
    for i in {1..30}; do
      if curl -s http://localhost:11434/api/tags > /dev/null; then
        echo "Ollama is ready!"
        break
      fi
      sleep 2
    done
```

Polls Ollama service every 2 seconds until ready (max 60 seconds).

#### Step 6: Pull LLM Model
```yaml
- name: Pull Llama 3.2 1B model
  run: |
    curl -X POST http://localhost:11434/api/pull \
      -d '{"name": "llama3.2:1b"}' \
      --max-time 600    # 10 minute timeout
```

Downloads the 1B parameter Llama model (~1.3GB).

#### Step 7: Create Test Environment
```yaml
- name: Create test environment file
  run: |
    cat > .env << EOF
    API_KEY=test-sandbox-key
    LLM_PROVIDER=ollama
    LLM_BASE_URL=http://localhost:11434
    LLM_MODEL=llama3.2:1b
    EOF
```

#### Step 8: Index Knowledge Base
```yaml
- name: Index knowledge base
  run: python scripts/index_knowledge.py --clear
```

Loads all JSON files from `knowledge_base/` into ChromaDB.

#### Step 9-10: Start Services
```yaml
- name: Run unit tests
  run: pytest tests/unit/ -v --tb=short

- name: Start API server in background
  run: |
    uvicorn src.main:app --host 0.0.0.0 --port 8000 &
    sleep 10
```

#### Step 11: Test All Endpoints
Tests each API endpoint:

| Endpoint | Test |
|----------|------|
| `GET /health` | Service health check |
| `POST /api/v1/intent` | Intent classification |
| `POST /api/v1/keywords` | Keyword suggestions |
| `POST /api/v1/chat` | Chat with LLM |
| `POST /api/v1/escalate` | Escalation creation |
| `GET /api/v1/admin/stats` | Admin statistics |

#### Step 12: Conversation Scenarios
Tests real conversation flows:

```yaml
# Scenario 1: New Member Inquiry
echo "User: Hi, I want to join your gym"
# Bot responds with membership info

# Scenario 2: Class Booking
echo "User: What fitness classes do you offer?"
# Bot responds with class schedule

# Scenario 3: Escalation Test
echo "User: I was charged twice! This is terrible service!"
# Should trigger escalation
```

#### Step 13: Intent Classification Accuracy
```yaml
test_intent "Hello" "greeting"
test_intent "I want to join" "membership_inquiry"
test_intent "Cancel my membership" "membership_cancellation"
test_intent "What classes do you have?" "class_inquiry"
test_intent "Talk to a human" "human_agent"
```

---

## How to Use

### Automatic Triggers

| Action | ci.yml | sandbox-test.yml |
|--------|--------|------------------|
| Push to `main` | ✅ Runs | ✅ Runs |
| Push to `develop` | ✅ Runs | ✅ Runs |
| Push to `feature/*` | ❌ | ✅ Runs |
| Pull Request to `main` | ✅ Runs | ✅ Runs |
| Manual trigger | ❌ | ✅ Available |

### Manual Trigger (sandbox-test.yml only)

1. Go to your GitHub repository
2. Click **Actions** tab
3. Select **Sandbox Test Environment**
4. Click **Run workflow** button
5. Select branch and click **Run workflow**

```
┌─────────────────────────────────────────────┐
│  Actions > Sandbox Test Environment         │
├─────────────────────────────────────────────┤
│                                             │
│  [Run workflow ▼]                           │
│  ┌─────────────────────────────────────┐   │
│  │ Use workflow from: [main ▼]         │   │
│  │                                      │   │
│  │ [Run workflow]                       │   │
│  └─────────────────────────────────────┘   │
│                                             │
└─────────────────────────────────────────────┘
```

### First-Time Setup

1. **Push your code to GitHub:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
   git push -u origin main
   ```

2. **Enable GitHub Actions:**
   - Go to repository → Settings → Actions → General
   - Select "Allow all actions and reusable workflows"
   - Click Save

3. **View running workflows:**
   - Go to repository → Actions tab
   - Click on the running workflow to see logs

---

## Viewing Results

### Accessing Workflow Runs

1. Go to your repository on GitHub
2. Click the **Actions** tab
3. You'll see a list of all workflow runs

```
┌─────────────────────────────────────────────────────────────┐
│  Actions                                                     │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  All workflows                                               │
│                                                              │
│  ✅ CI/CD Pipeline - main - 2m ago                          │
│  ✅ Sandbox Test Environment - main - 5m ago                │
│  ❌ CI/CD Pipeline - feature/new - 10m ago                  │
│  🔄 Sandbox Test Environment - develop - running            │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Understanding Status Icons

| Icon | Meaning |
|------|---------|
| ✅ | Workflow passed |
| ❌ | Workflow failed |
| 🔄 | Workflow running |
| ⏸️ | Workflow waiting (for approval or dependencies) |
| ⚪ | Workflow skipped |

### Reading Logs

1. Click on a workflow run
2. Click on a job (e.g., "Run Sandbox Tests")
3. Expand individual steps to see detailed logs

```
┌─────────────────────────────────────────────────────────────┐
│  Sandbox Test Environment #42                                │
│  ✅ Completed                                                │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Jobs:                                                       │
│  ✅ Run Sandbox Tests (15m 23s)                             │
│     ├── ✅ Checkout code                                    │
│     ├── ✅ Set up Python                                    │
│     ├── ✅ Wait for Ollama                                  │
│     ├── ✅ Pull Llama 3.2 1B model (8m 12s)                │
│     ├── ✅ Index knowledge base                             │
│     ├── ✅ Run unit tests                                   │
│     ├── ✅ Test Health Endpoint                             │
│     ├── ✅ Test Chat Endpoint                               │
│     └── ✅ Run Conversation Scenarios                       │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Sample Output (Conversation Scenarios)

```
=== Scenario 1: New Member Inquiry ===
User: Hi, I want to join your gym
Bot: Hello! Welcome to Champions Club. I'd be happy to help you learn about...

User: What membership plans do you have?
Bot: We offer three membership tiers: Basic ($29.99), Premium ($59.99)...

=== Scenario 3: Escalation Test ===
User: I was charged twice! This is terrible service!
Bot: I sincerely apologize for this billing issue...
Escalation Triggered: True

=== Scenario 4: Intent Classification ===
✓ 'Hello' -> greeting (expected: greeting)
✓ 'I want to join' -> membership_inquiry (expected: membership_inquiry)
✓ 'Cancel my membership' -> membership_cancellation (expected: membership_cancellation)
```

---

## Troubleshooting

### Common Issues

#### 1. Workflow not triggering

**Problem:** Pushed code but workflow didn't run.

**Solutions:**
- Check branch name matches trigger (`main`, `develop`, `feature/*`)
- Verify `.github/workflows/*.yml` files are committed
- Go to Settings → Actions → Ensure actions are enabled

#### 2. Ollama model pull timeout

**Problem:** "Pull Llama 3.2 1B model" step times out.

**Solutions:**
- The step has a 10-minute timeout
- Model is ~1.3GB, may take time
- Check if GitHub's network is slow
- Consider using a smaller model for testing

#### 3. API server not starting

**Problem:** Tests fail because server isn't ready.

**Solutions:**
- Check for Python syntax errors
- Verify all dependencies are in `requirements.txt`
- Look for port conflicts

#### 4. Tests failing

**Problem:** pytest tests fail.

**Solutions:**
- Read the error message in logs
- Run tests locally: `pytest tests/ -v`
- Check if environment variables are set

### Debugging Tips

1. **Add debug output:**
   ```yaml
   - name: Debug step
     run: |
       echo "Current directory: $(pwd)"
       echo "Python version: $(python --version)"
       echo "Environment variables:"
       env | grep -E "(API|LLM|CHROMA)" || true
   ```

2. **Check service health:**
   ```yaml
   - name: Check Ollama
     run: |
       curl -v http://localhost:11434/api/tags
   ```

3. **Keep artifacts:**
   ```yaml
   - name: Upload logs
     if: failure()
     uses: actions/upload-artifact@v4
     with:
       name: logs
       path: |
         *.log
         test_data/
   ```

---

## Quick Reference

### Workflow Comparison

| Feature | ci.yml | sandbox-test.yml |
|---------|--------|------------------|
| Linting | ✅ | ❌ |
| Unit Tests | ✅ | ✅ |
| Integration Tests | ❌ | ✅ |
| Ollama LLM | ❌ | ✅ |
| Docker Build | ✅ | ❌ |
| Deployment | ✅ | ❌ |
| Manual Trigger | ❌ | ✅ |
| Feature Branches | ❌ | ✅ |

### Required Secrets

For `ci.yml` Docker push to work:
- `GITHUB_TOKEN` - Automatically provided by GitHub

For deployment (customize in `ci.yml`):
- Add your own secrets in Settings → Secrets and variables → Actions

### Estimated Run Times

| Workflow | Approximate Time |
|----------|------------------|
| ci.yml (lint) | ~1 minute |
| ci.yml (test) | ~2 minutes |
| ci.yml (build) | ~3 minutes |
| sandbox-test.yml | ~15-20 minutes |

---

## Summary

You have two powerful GitHub Actions workflows:

1. **ci.yml** - Your standard CI/CD pipeline
   - Lint → Test → Build → Deploy
   - Fast feedback on code quality
   - Automatic Docker builds

2. **sandbox-test.yml** - Full integration testing
   - Spins up real Ollama LLM
   - Tests all API endpoints
   - Runs conversation scenarios
   - Validates AI responses

Together, they ensure your Champions Club AI Agent works correctly before deployment!
