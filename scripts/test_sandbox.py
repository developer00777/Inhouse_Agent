#!/usr/bin/env python3
"""
Sandbox test script for Champions Club AI Agent.
Run this to test all endpoints locally.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import httpx

BASE_URL = "http://localhost:8000"
API_KEY = "test-sandbox-key"


def print_header(title: str):
    print(f"\n{'='*50}")
    print(f"  {title}")
    print(f"{'='*50}\n")


def print_result(name: str, success: bool, response: dict | str):
    status = "✓ PASS" if success else "✗ FAIL"
    print(f"{status}: {name}")
    if isinstance(response, dict):
        import json
        print(json.dumps(response, indent=2))
    else:
        print(response)
    print()


async def test_health():
    """Test health endpoint."""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/health")
        return response.status_code == 200, response.json()


async def test_intent(message: str):
    """Test intent classification."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/api/v1/intent",
            headers={"X-API-Key": API_KEY, "Content-Type": "application/json"},
            json={"message": message},
        )
        return response.status_code == 200, response.json()


async def test_keywords(description: str):
    """Test keyword suggestions."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/api/v1/keywords",
            headers={"X-API-Key": API_KEY, "Content-Type": "application/json"},
            json={"description": description, "limit": 5},
        )
        return response.status_code == 200, response.json()


async def test_chat(message: str, conversation_id: str = None):
    """Test chat endpoint."""
    async with httpx.AsyncClient(timeout=60.0) as client:
        payload = {"message": message}
        if conversation_id:
            payload["conversation_id"] = conversation_id

        response = await client.post(
            f"{BASE_URL}/api/v1/chat",
            headers={"X-API-Key": API_KEY, "Content-Type": "application/json"},
            json=payload,
        )
        return response.status_code == 200, response.json()


async def test_escalation():
    """Test escalation creation."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/api/v1/escalate",
            headers={"X-API-Key": API_KEY, "Content-Type": "application/json"},
            json={
                "conversation_id": "test-conv-sandbox",
                "reason": "sandbox test escalation",
            },
        )
        return response.status_code == 200, response.json()


async def test_admin_stats():
    """Test admin stats endpoint."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/api/v1/admin/stats",
            headers={"X-API-Key": API_KEY},
        )
        return response.status_code == 200, response.json()


async def run_all_tests():
    """Run all sandbox tests."""
    print_header("Champions Club AI Agent - Sandbox Tests")

    results = []

    # Test 1: Health Check
    print("Running health check...")
    success, response = await test_health()
    print_result("Health Check", success, response)
    results.append(("Health Check", success))

    # Test 2: Intent Classification
    print("Testing intent classification...")
    success, response = await test_intent("I want to cancel my membership")
    print_result("Intent: Cancel Membership", success, response)
    results.append(("Intent Classification", success))

    # Test 3: Another Intent
    success, response = await test_intent("What classes do you have?")
    print_result("Intent: Class Inquiry", success, response)
    results.append(("Intent Classification 2", success))

    # Test 4: Keyword Suggestions
    print("Testing keyword suggestions...")
    success, response = await test_keywords("customer wants to know about pricing")
    print_result("Keywords: Pricing", success, response)
    results.append(("Keyword Suggestions", success))

    # Test 5: Chat - Greeting
    print("Testing chat (greeting)...")
    success, response = await test_chat("Hello!")
    print_result("Chat: Greeting", success, response)
    results.append(("Chat Greeting", success))
    conv_id = response.get("conversation_id") if success else None

    # Test 6: Chat - Follow-up
    if conv_id:
        print("Testing chat (follow-up with context)...")
        success, response = await test_chat("What are your hours?", conv_id)
        print_result("Chat: Follow-up", success, response)
        results.append(("Chat Follow-up", success))

    # Test 7: Chat - Membership Inquiry
    print("Testing chat (membership inquiry)...")
    success, response = await test_chat("Tell me about your premium membership")
    print_result("Chat: Membership", success, response)
    results.append(("Chat Membership", success))

    # Test 8: Escalation
    print("Testing escalation creation...")
    success, response = await test_escalation()
    print_result("Create Escalation", success, response)
    results.append(("Escalation", success))

    # Test 9: Admin Stats
    print("Testing admin stats...")
    success, response = await test_admin_stats()
    print_result("Admin Stats", success, response)
    results.append(("Admin Stats", success))

    # Summary
    print_header("Test Summary")
    passed = sum(1 for _, s in results if s)
    total = len(results)

    for name, success in results:
        status = "✓" if success else "✗"
        print(f"  {status} {name}")

    print(f"\nResults: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} tests failed")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(run_all_tests())
    sys.exit(exit_code)
