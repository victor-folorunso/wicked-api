#!/usr/bin/env python3
"""
Example script demonstrating different ways to use the CAPTCHA solver
"""

import requests
import time
import json


def test_web_api():
    """Test the web API endpoint"""
    print("="*60)
    print("Testing Web API")
    print("="*60)
    
    # Make sure server is running at localhost:8000
    api_url = "http://localhost:8000"
    
    # Health check
    print("\n1. Health Check...")
    response = requests.get(f"{api_url}/health")
    print(f"   Response: {response.json()}")
    
    # Solve CAPTCHA (replace with actual URL)
    print("\n2. Solving CAPTCHA...")
    test_url = "https://www.google.com/recaptcha/api2/demo"  # Google's demo page
    
    response = requests.post(
        f"{api_url}/solve",
        json={"url": test_url},
        timeout=120
    )
    
    result = response.json()
    print(f"\n   Status: {result.get('status')}")
    print(f"   Prompt: {result.get('prompt')}")
    print(f"   Tiles Selected: {result.get('tiles_selected')}")
    print(f"   Indices: {result.get('selected_indices')}")
    
    # Save result to file
    with open("test_result.json", "w") as f:
        json.dump(result, f, indent=2)
    print("\n   Full result saved to: test_result.json")


def demo_usage_patterns():
    """Show different usage patterns"""
    print("\n" + "="*60)
    print("Usage Pattern Examples")
    print("="*60)
    
    patterns = [
        {
            "name": "Basic Solve",
            "request": {
                "url": "https://example.com"
            }
        },
        {
            "name": "Custom Selector",
            "request": {
                "url": "https://example.com",
                "captcha_selector": "#custom-captcha"
            }
        },
        {
            "name": "With Trigger",
            "request": {
                "url": "https://example.com",
                "trigger_action": "click_button"
            }
        }
    ]
    
    for pattern in patterns:
        print(f"\n{pattern['name']}:")
        print(f"  Request: {json.dumps(pattern['request'], indent=4)}")


def estimate_costs():
    """Estimate API costs for different scenarios"""
    print("\n" + "="*60)
    print("Cost Estimation")
    print("="*60)
    
    cost_per_tile = 0.001  # GPT-4 Vision low detail
    
    scenarios = [
        ("Single 3x3 CAPTCHA", 9),
        ("10 CAPTCHAs", 90),
        ("100 CAPTCHAs", 900),
        ("1000 CAPTCHAs", 9000)
    ]
    
    print("\nGPT-4 Vision Costs (low detail):")
    for name, tiles in scenarios:
        cost = tiles * cost_per_tile
        print(f"  {name:25s} → ${cost:6.2f}")
    
    print("\nComparison with 2Captcha:")
    print(f"  2Captcha: $2.99 per 1000 solves")
    print(f"  GPT-4V:   ${9000 * cost_per_tile:.2f} per 1000 solves")


def main():
    print("🤖 AI CAPTCHA Solver - Test Suite")
    print("="*60)
    
    choice = input("""
Choose test:
1. Test Web API (requires server running)
2. Show usage patterns
3. Estimate costs
4. All of the above

Enter choice (1-4): """).strip()
    
    if choice == "1":
        test_web_api()
    elif choice == "2":
        demo_usage_patterns()
    elif choice == "3":
        estimate_costs()
    elif choice == "4":
        try:
            test_web_api()
        except Exception as e:
            print(f"\n⚠️  Web API test failed: {e}")
            print("   Make sure server is running: python captcha_solver.py")
        demo_usage_patterns()
        estimate_costs()
    else:
        print("Invalid choice")


if __name__ == "__main__":
    main()