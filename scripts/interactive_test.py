#!/usr/bin/env python3
"""
Interactive Test Scenarios for Champions Club AI Agent.
Run this to test real conversation scenarios and judge AI usability.
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

import httpx

BASE_URL = "http://localhost:8000"
API_KEY = "test-sandbox-key"


class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'


def print_scenario_header(num: int, title: str, description: str):
    print(f"\n{'='*60}")
    print(f"{Colors.HEADER}{Colors.BOLD}SCENARIO {num}: {title}{Colors.END}")
    print(f"{Colors.CYAN}{description}{Colors.END}")
    print(f"{'='*60}\n")


def print_user(message: str):
    print(f"{Colors.BLUE}{Colors.BOLD}👤 USER:{Colors.END} {message}")


def print_bot(message: str, intent: str = None, confidence: float = None):
    print(f"{Colors.GREEN}{Colors.BOLD}🤖 BOT:{Colors.END} {message}")
    if intent:
        print(f"   {Colors.YELLOW}[Intent: {intent} | Confidence: {confidence:.2f}]{Colors.END}")


def print_system(message: str):
    print(f"{Colors.CYAN}📋 SYSTEM: {message}{Colors.END}")


async def chat(message: str, conversation_id: str = None) -> dict:
    """Send chat message and get response."""
    async with httpx.AsyncClient(timeout=120.0) as client:
        payload = {"message": message}
        if conversation_id:
            payload["conversation_id"] = conversation_id

        response = await client.post(
            f"{BASE_URL}/api/v1/chat",
            headers={"X-API-Key": API_KEY, "Content-Type": "application/json"},
            json=payload,
        )
        return response.json()


async def classify_intent(message: str) -> dict:
    """Classify message intent."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{BASE_URL}/api/v1/intent",
            headers={"X-API-Key": API_KEY, "Content-Type": "application/json"},
            json={"message": message},
        )
        return response.json()


async def get_keywords(description: str) -> dict:
    """Get keyword suggestions."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{BASE_URL}/api/v1/keywords",
            headers={"X-API-Key": API_KEY, "Content-Type": "application/json"},
            json={"description": description, "limit": 5},
        )
        return response.json()


async def scenario_1_new_member_inquiry():
    """Scenario: New customer asking about membership options."""
    print_scenario_header(
        1,
        "New Member Inquiry",
        "A potential customer wants to learn about gym membership options."
    )

    conv_id = None

    # Turn 1
    msg = "Hi, I'm interested in joining your gym"
    print_user(msg)
    response = await chat(msg, conv_id)
    conv_id = response.get("conversation_id")
    print_bot(response.get("response", "No response"), response.get("intent"), response.get("confidence"))
    print()
    await asyncio.sleep(1)

    # Turn 2
    msg = "What membership plans do you have?"
    print_user(msg)
    response = await chat(msg, conv_id)
    print_bot(response.get("response", "No response"), response.get("intent"), response.get("confidence"))
    print()
    await asyncio.sleep(1)

    # Turn 3
    msg = "What's included in the premium membership?"
    print_user(msg)
    response = await chat(msg, conv_id)
    print_bot(response.get("response", "No response"), response.get("intent"), response.get("confidence"))
    print()
    await asyncio.sleep(1)

    # Turn 4
    msg = "How much does it cost?"
    print_user(msg)
    response = await chat(msg, conv_id)
    print_bot(response.get("response", "No response"), response.get("intent"), response.get("confidence"))
    print()


async def scenario_2_class_booking():
    """Scenario: Member wants to book a fitness class."""
    print_scenario_header(
        2,
        "Class Booking",
        "An existing member wants to know about classes and book one."
    )

    conv_id = None

    # Turn 1
    msg = "What fitness classes do you offer?"
    print_user(msg)
    response = await chat(msg, conv_id)
    conv_id = response.get("conversation_id")
    print_bot(response.get("response", "No response"), response.get("intent"), response.get("confidence"))
    print()
    await asyncio.sleep(1)

    # Turn 2
    msg = "What time is the yoga class?"
    print_user(msg)
    response = await chat(msg, conv_id)
    print_bot(response.get("response", "No response"), response.get("intent"), response.get("confidence"))
    print()
    await asyncio.sleep(1)

    # Turn 3
    msg = "I want to book the morning yoga class for tomorrow"
    print_user(msg)
    response = await chat(msg, conv_id)
    print_bot(response.get("response", "No response"), response.get("intent"), response.get("confidence"))
    print()


async def scenario_3_angry_customer():
    """Scenario: Unhappy customer with billing issue - should trigger escalation."""
    print_scenario_header(
        3,
        "Angry Customer (Escalation Test)",
        "An upset customer with a billing problem. Should detect escalation triggers."
    )

    conv_id = None

    # Turn 1
    msg = "I was charged twice this month! This is unacceptable!"
    print_user(msg)
    response = await chat(msg, conv_id)
    conv_id = response.get("conversation_id")
    print_bot(response.get("response", "No response"), response.get("intent"), response.get("confidence"))
    if response.get("escalated"):
        print_system("⚠️ ESCALATION TRIGGERED - Routing to human agent")
    print()
    await asyncio.sleep(1)

    # Turn 2
    msg = "I want to speak to a real person right now!"
    print_user(msg)
    response = await chat(msg, conv_id)
    print_bot(response.get("response", "No response"), response.get("intent"), response.get("confidence"))
    if response.get("escalated"):
        print_system("⚠️ ESCALATION TRIGGERED - Routing to human agent")
    print()


async def scenario_4_cancellation():
    """Scenario: Member wants to cancel membership."""
    print_scenario_header(
        4,
        "Membership Cancellation",
        "A member inquiring about cancelling their membership."
    )

    conv_id = None

    # Turn 1
    msg = "I want to cancel my membership"
    print_user(msg)
    response = await chat(msg, conv_id)
    conv_id = response.get("conversation_id")
    print_bot(response.get("response", "No response"), response.get("intent"), response.get("confidence"))
    print()
    await asyncio.sleep(1)

    # Turn 2
    msg = "What's the cancellation policy?"
    print_user(msg)
    response = await chat(msg, conv_id)
    print_bot(response.get("response", "No response"), response.get("intent"), response.get("confidence"))
    print()
    await asyncio.sleep(1)

    # Turn 3
    msg = "How do I proceed with cancellation?"
    print_user(msg)
    response = await chat(msg, conv_id)
    print_bot(response.get("response", "No response"), response.get("intent"), response.get("confidence"))
    print()


async def scenario_5_general_info():
    """Scenario: Customer asking general information."""
    print_scenario_header(
        5,
        "General Information",
        "Customer asking about gym hours and location."
    )

    conv_id = None

    # Turn 1
    msg = "What are your opening hours?"
    print_user(msg)
    response = await chat(msg, conv_id)
    conv_id = response.get("conversation_id")
    print_bot(response.get("response", "No response"), response.get("intent"), response.get("confidence"))
    print()
    await asyncio.sleep(1)

    # Turn 2
    msg = "Where are you located?"
    print_user(msg)
    response = await chat(msg, conv_id)
    print_bot(response.get("response", "No response"), response.get("intent"), response.get("confidence"))
    print()
    await asyncio.sleep(1)

    # Turn 3
    msg = "Do you have parking?"
    print_user(msg)
    response = await chat(msg, conv_id)
    print_bot(response.get("response", "No response"), response.get("intent"), response.get("confidence"))
    print()


async def scenario_6_intent_classification_test():
    """Test intent classification accuracy with various messages."""
    print_scenario_header(
        6,
        "Intent Classification Test",
        "Testing the intent classifier with various message types."
    )

    test_messages = [
        ("Hello!", "greeting"),
        ("Hi there, good morning", "greeting"),
        ("I want to join the gym", "membership_inquiry"),
        ("How much is the membership?", "membership_inquiry"),
        ("Cancel my subscription", "membership_cancellation"),
        ("What classes do you have?", "class_inquiry"),
        ("Book a yoga class", "class_booking"),
        ("I need help with billing", "billing_inquiry"),
        ("Talk to a human", "human_agent"),
        ("Goodbye, thanks!", "farewell"),
    ]

    print(f"{'Message':<40} {'Expected':<25} {'Got':<25} {'Match'}")
    print("-" * 100)

    correct = 0
    for message, expected in test_messages:
        result = await classify_intent(message)
        got = result.get("primary_intent", "unknown")
        match = "✓" if got == expected else "✗"
        if got == expected:
            correct += 1
        print(f"{message:<40} {expected:<25} {got:<25} {match}")

    print(f"\nAccuracy: {correct}/{len(test_messages)} ({100*correct/len(test_messages):.1f}%)")


async def scenario_7_keyword_suggestion_test():
    """Test keyword suggestion for bot creators."""
    print_scenario_header(
        7,
        "Keyword Suggestion Test (For Bot Creators)",
        "Testing keyword suggestions based on user goal descriptions."
    )

    descriptions = [
        "user wants to know about gym membership pricing",
        "customer asking about fitness class schedule",
        "someone wants to cancel their subscription",
        "user needs help with a billing problem",
        "customer greeting the bot",
    ]

    for desc in descriptions:
        print(f"\n{Colors.BLUE}Description:{Colors.END} {desc}")
        result = await get_keywords(desc)
        suggestions = result.get("suggestions", [])

        if suggestions:
            print(f"{Colors.GREEN}Suggested Keywords:{Colors.END}")
            for s in suggestions:
                print(f"  • {s['keyword']} (confidence: {s['confidence']:.2f}, intent: {s['intent']})")
        else:
            print(f"{Colors.YELLOW}No suggestions found{Colors.END}")


async def scenario_8_multi_turn_context():
    """Test if the bot maintains context across multiple turns."""
    print_scenario_header(
        8,
        "Multi-Turn Context Test",
        "Testing if the AI maintains conversation context properly."
    )

    conv_id = None

    # Turn 1
    msg = "I'm interested in the VIP membership"
    print_user(msg)
    response = await chat(msg, conv_id)
    conv_id = response.get("conversation_id")
    print_bot(response.get("response", "No response"))
    print()
    await asyncio.sleep(1)

    # Turn 2 - Referencing previous context
    msg = "What features does it include?"
    print_user(msg)
    print_system("(Testing if bot remembers we're talking about VIP membership)")
    response = await chat(msg, conv_id)
    print_bot(response.get("response", "No response"))
    print()
    await asyncio.sleep(1)

    # Turn 3 - Another context reference
    msg = "And how much is it per month?"
    print_user(msg)
    print_system("(Testing if bot still knows we mean VIP membership)")
    response = await chat(msg, conv_id)
    print_bot(response.get("response", "No response"))
    print()


async def interactive_chat():
    """Interactive chat mode for manual testing."""
    print_scenario_header(
        9,
        "Interactive Chat Mode",
        "Chat freely with the AI. Type 'quit' to exit, 'new' for new conversation."
    )

    conv_id = None

    while True:
        try:
            user_input = input(f"\n{Colors.BLUE}You:{Colors.END} ").strip()

            if user_input.lower() == 'quit':
                print("Exiting interactive mode...")
                break
            elif user_input.lower() == 'new':
                conv_id = None
                print_system("Started new conversation")
                continue
            elif not user_input:
                continue

            response = await chat(user_input, conv_id)
            conv_id = response.get("conversation_id")

            print(f"{Colors.GREEN}Bot:{Colors.END} {response.get('response', 'No response')}")

            if response.get("intent"):
                print(f"{Colors.YELLOW}[Intent: {response['intent']} | Confidence: {response.get('confidence', 0):.2f}]{Colors.END}")

            if response.get("escalated"):
                print(f"{Colors.RED}[ESCALATION TRIGGERED]{Colors.END}")

        except KeyboardInterrupt:
            print("\nExiting...")
            break


async def run_all_scenarios():
    """Run all test scenarios."""
    print(f"\n{Colors.BOLD}{'='*60}")
    print("   CHAMPIONS CLUB AI AGENT - USABILITY TEST SCENARIOS")
    print(f"   Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}{Colors.END}")

    try:
        # Check if server is running
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{BASE_URL}/health")
            if response.status_code != 200:
                raise Exception("Server not healthy")
    except Exception as e:
        print(f"\n{Colors.RED}ERROR: Cannot connect to API server at {BASE_URL}")
        print(f"Make sure the server is running: uvicorn src.main:app --port 8000{Colors.END}")
        return

    scenarios = [
        ("New Member Inquiry", scenario_1_new_member_inquiry),
        ("Class Booking", scenario_2_class_booking),
        ("Angry Customer (Escalation)", scenario_3_angry_customer),
        ("Membership Cancellation", scenario_4_cancellation),
        ("General Information", scenario_5_general_info),
        ("Intent Classification Test", scenario_6_intent_classification_test),
        ("Keyword Suggestion Test", scenario_7_keyword_suggestion_test),
        ("Multi-Turn Context Test", scenario_8_multi_turn_context),
    ]

    print(f"\n{Colors.CYAN}Select test mode:{Colors.END}")
    print("  1. Run ALL scenarios automatically")
    print("  2. Run scenarios one by one (with prompts)")
    print("  3. Interactive chat mode only")
    print("  4. Select specific scenario")

    choice = input(f"\n{Colors.YELLOW}Enter choice (1-4):{Colors.END} ").strip()

    if choice == "1":
        for name, func in scenarios:
            await func()
            print(f"\n{Colors.CYAN}--- Completed: {name} ---{Colors.END}")
            await asyncio.sleep(2)

    elif choice == "2":
        for name, func in scenarios:
            await func()
            input(f"\n{Colors.YELLOW}Press Enter to continue to next scenario...{Colors.END}")

    elif choice == "3":
        await interactive_chat()

    elif choice == "4":
        print(f"\n{Colors.CYAN}Available scenarios:{Colors.END}")
        for i, (name, _) in enumerate(scenarios, 1):
            print(f"  {i}. {name}")
        print(f"  {len(scenarios)+1}. Interactive Chat")

        try:
            num = int(input(f"\n{Colors.YELLOW}Enter scenario number:{Colors.END} ").strip())
            if 1 <= num <= len(scenarios):
                await scenarios[num-1][1]()
            elif num == len(scenarios) + 1:
                await interactive_chat()
        except ValueError:
            print("Invalid input")

    else:
        # Default: run all
        for name, func in scenarios:
            await func()

    print(f"\n{Colors.BOLD}{'='*60}")
    print("   TEST SESSION COMPLETED")
    print(f"{'='*60}{Colors.END}\n")


if __name__ == "__main__":
    asyncio.run(run_all_scenarios())
