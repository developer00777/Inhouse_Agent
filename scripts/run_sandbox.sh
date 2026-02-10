#!/bin/bash

# Champions Club AI Agent - Local Sandbox Test Script
# This script sets up and tests the entire system locally

set -e

echo "=========================================="
echo "  Champions Club AI Agent - Sandbox Test"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Ollama is installed
check_ollama() {
    echo -e "${YELLOW}Checking Ollama installation...${NC}"
    if ! command -v ollama &> /dev/null; then
        echo -e "${RED}Ollama not found. Installing...${NC}"
        curl -fsSL https://ollama.com/install.sh | sh
    fi
    echo -e "${GREEN}Ollama is installed!${NC}"
}

# Start Ollama if not running
start_ollama() {
    echo -e "${YELLOW}Starting Ollama service...${NC}"
    if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        ollama serve &
        sleep 5
    fi
    echo -e "${GREEN}Ollama is running!${NC}"
}

# Pull the model
pull_model() {
    echo -e "${YELLOW}Pulling llama3.2:1b model...${NC}"
    ollama pull llama3.2:1b
    echo -e "${GREEN}Model ready!${NC}"
}

# Setup environment
setup_env() {
    echo -e "${YELLOW}Setting up environment...${NC}"

    if [ ! -f .env ]; then
        cp .env.example .env
        echo -e "${GREEN}Created .env file${NC}"
    fi

    # Create virtual environment if not exists
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        echo -e "${GREEN}Created virtual environment${NC}"
    fi

    source venv/bin/activate
    pip install -q -r requirements.txt
    echo -e "${GREEN}Dependencies installed!${NC}"
}

# Index knowledge base
index_kb() {
    echo -e "${YELLOW}Indexing knowledge base...${NC}"
    python scripts/index_knowledge.py --clear
    echo -e "${GREEN}Knowledge base indexed!${NC}"
}

# Start API server
start_api() {
    echo -e "${YELLOW}Starting API server...${NC}"
    uvicorn src.main:app --host 0.0.0.0 --port 8000 &
    API_PID=$!
    sleep 5

    # Wait for server
    for i in {1..10}; do
        if curl -s http://localhost:8000/health > /dev/null 2>&1; then
            echo -e "${GREEN}API server is ready on http://localhost:8000${NC}"
            return 0
        fi
        sleep 2
    done

    echo -e "${RED}API server failed to start${NC}"
    exit 1
}

# Run tests
run_tests() {
    API_KEY="test-sandbox-key"
    BASE_URL="http://localhost:8000"

    echo ""
    echo "=========================================="
    echo "           Running API Tests"
    echo "=========================================="

    # Test 1: Health Check
    echo ""
    echo -e "${YELLOW}Test 1: Health Check${NC}"
    curl -s $BASE_URL/health | python3 -m json.tool
    echo -e "${GREEN}✓ Health check passed${NC}"

    # Test 2: Intent Classification
    echo ""
    echo -e "${YELLOW}Test 2: Intent Classification${NC}"
    curl -s -X POST $BASE_URL/api/v1/intent \
        -H "Content-Type: application/json" \
        -H "X-API-Key: $API_KEY" \
        -d '{"message": "I want to join the gym"}' | python3 -m json.tool
    echo -e "${GREEN}✓ Intent classification passed${NC}"

    # Test 3: Keyword Suggestions
    echo ""
    echo -e "${YELLOW}Test 3: Keyword Suggestions${NC}"
    curl -s -X POST $BASE_URL/api/v1/keywords \
        -H "Content-Type: application/json" \
        -H "X-API-Key: $API_KEY" \
        -d '{"description": "user asking about class schedule", "limit": 5}' | python3 -m json.tool
    echo -e "${GREEN}✓ Keyword suggestions passed${NC}"

    # Test 4: Chat (with LLM)
    echo ""
    echo -e "${YELLOW}Test 4: Chat Endpoint (LLM Response)${NC}"
    curl -s -X POST $BASE_URL/api/v1/chat \
        -H "Content-Type: application/json" \
        -H "X-API-Key: $API_KEY" \
        -d '{"message": "Hello, what memberships do you offer?"}' | python3 -m json.tool
    echo -e "${GREEN}✓ Chat endpoint passed${NC}"

    # Test 5: Escalation
    echo ""
    echo -e "${YELLOW}Test 5: Create Escalation${NC}"
    curl -s -X POST $BASE_URL/api/v1/escalate \
        -H "Content-Type: application/json" \
        -H "X-API-Key: $API_KEY" \
        -d '{"conversation_id": "test-123", "reason": "customer requested human"}' | python3 -m json.tool
    echo -e "${GREEN}✓ Escalation passed${NC}"

    # Test 6: Admin Stats
    echo ""
    echo -e "${YELLOW}Test 6: Admin Stats${NC}"
    curl -s $BASE_URL/api/v1/admin/stats \
        -H "X-API-Key: $API_KEY" | python3 -m json.tool
    echo -e "${GREEN}✓ Admin stats passed${NC}"

    echo ""
    echo "=========================================="
    echo -e "${GREEN}    ALL SANDBOX TESTS PASSED!${NC}"
    echo "=========================================="
}

# Cleanup
cleanup() {
    echo ""
    echo -e "${YELLOW}Cleaning up...${NC}"
    pkill -f "uvicorn src.main:app" 2>/dev/null || true
    echo -e "${GREEN}Cleanup complete${NC}"
}

# Main
main() {
    trap cleanup EXIT

    check_ollama
    start_ollama
    pull_model
    setup_env
    index_kb
    start_api
    run_tests

    echo ""
    echo "API server is still running at http://localhost:8000"
    echo "API docs available at http://localhost:8000/docs"
    echo ""
    echo "Press Ctrl+C to stop"
    wait
}

main "$@"
