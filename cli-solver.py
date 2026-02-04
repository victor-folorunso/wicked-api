#!/usr/bin/env python3
"""
CLI tool for AI CAPTCHA Solver with Custom Selector Support
Usage: python cli_solver.py --url https://example.com [options]
"""

import argparse
import requests
import json
import sys
from typing import Optional, Dict


def solve_captcha(
    url: str, 
    api_base: str = "http://localhost:8000",
    trigger_selector: Optional[str] = None,
    trigger_type: str = "css",
    form_fields: Optional[Dict[str, str]] = None,
    field_selector_type: str = "css",
    captcha_selector: str = ".g-recaptcha",
    wait_before_captcha: int = 2,
    wait_after_form: int = 1
) -> dict:
    """
    Send solve request to the API server with custom selectors
    """
    print(f"🚀 Sending CAPTCHA solve request for: {url}")
    print(f"📡 API Server: {api_base}")
    
    payload = {
        "url": url,
        "captcha_selector": captcha_selector,
        "wait_before_captcha": wait_before_captcha,
        "wait_after_form": wait_after_form
    }
    
    if trigger_selector:
        payload["trigger_selector"] = trigger_selector
        payload["trigger_type"] = trigger_type
        print(f"🎯 Using trigger: {trigger_selector} ({trigger_type})")
    
    if form_fields:
        payload["form_fields"] = form_fields
        payload["field_selector_type"] = field_selector_type
        print(f"📝 Filling {len(form_fields)} form fields")
    
    try:
        response = requests.post(
            f"{api_base}/solve",
            json=payload,
            timeout=120  # CAPTCHAs can take time
        )
        
        response.raise_for_status()
        return response.json()
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        sys.exit(1)


def print_result(result: dict):
    """Pretty print the solve result"""
    print("\n" + "="*60)
    print("📊 CAPTCHA SOLVE RESULT")
    print("="*60)
    
    status = result.get("status", "unknown")
    
    if status == "success":
        print("✅ Status: SUCCESS")
    elif status == "failed":
        print("⚠️  Status: FAILED")
    elif status == "no_challenge":
        print("ℹ️  Status: NO CHALLENGE (checkbox passed)")
    else:
        print(f"❓ Status: {status.upper()}")
    
    print(f"\n📝 Challenge Prompt: {result.get('prompt', 'N/A')}")
    print(f"🎯 Tiles Selected: {result.get('tiles_selected', 0)}")
    print(f"📍 Selected Indices: {result.get('selected_indices', [])}")
    
    metadata = result.get("metadata", {})
    custom_selectors = metadata.get("custom_selectors", {})
    
    if custom_selectors.get("form_fields"):
        print(f"📝 Form Fields Filled: {len(custom_selectors['form_fields'])}")
    
    if custom_selectors.get("trigger_selector"):
        print(f"🎯 Trigger Element: {custom_selectors['trigger_selector']}")
    
    if metadata:
        print(f"\n💾 Full metadata saved to: tiles/metadata.json")
    
    print("="*60 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="AI-powered CAPTCHA solver with custom selector support",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage
  python cli_solver.py --url https://example.com/form
  
  # With trigger element (XPath)
  python cli_solver.py --url https://example.com \\
    --trigger '//button[@id="show-captcha"]' --trigger-type xpath
  
  # With form fields (CSS selectors)
  python cli_solver.py --url https://example.com \\
    --form-fields '{"#email": "test@test.com", "#name": "John Doe"}'
  
  # NYC Towed Vehicle example
  python cli_solver.py \\
    --url https://nycserv.nyc.gov/NYCServWeb/NYCSERVMain \\
    --trigger '//img[@alt="Locate Towed Vehicle"]/parent::a' \\
    --trigger-type xpath \\
    --form-fields '{"searchplate": "ABC1234"}' \\
    --field-type name
  
Requirements:
  - Server must be running (python captcha_solver.py)
  - OPENAI_API_KEY environment variable must be set
        """
    )
    
    # Required arguments
    parser.add_argument(
        "--url",
        required=True,
        help="Target URL containing reCAPTCHA"
    )
    
    # API configuration
    parser.add_argument(
        "--api",
        default="http://localhost:8000",
        help="API server base URL (default: http://localhost:8000)"
    )
    
    # Custom selectors
    parser.add_argument(
        "--trigger",
        help="Selector for element to click to show CAPTCHA"
    )
    
    parser.add_argument(
        "--trigger-type",
        choices=["css", "xpath"],
        default="css",
        help="Type of trigger selector (default: css)"
    )
    
    parser.add_argument(
        "--form-fields",
        help='JSON object of form fields to fill, e.g. \'{"#email": "test@test.com"}\''
    )
    
    parser.add_argument(
        "--field-type",
        choices=["css", "xpath", "name", "id"],
        default="css",
        help="Type of form field selectors (default: css)"
    )
    
    parser.add_argument(
        "--captcha-selector",
        default=".g-recaptcha",
        help="CSS selector for reCAPTCHA container (default: .g-recaptcha)"
    )
    
    # Timing options
    parser.add_argument(
        "--wait-before",
        type=int,
        default=2,
        help="Seconds to wait before interacting with CAPTCHA (default: 2)"
    )
    
    parser.add_argument(
        "--wait-after",
        type=int,
        default=1,
        help="Seconds to wait after filling form (default: 1)"
    )
    
    # Output options
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output raw JSON instead of pretty print"
    )
    
    args = parser.parse_args()
    
    # Parse form fields if provided
    form_fields = None
    if args.form_fields:
        try:
            form_fields = json.loads(args.form_fields)
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON in --form-fields: {e}")
            sys.exit(1)
    
    # Solve CAPTCHA
    result = solve_captcha(
        url=args.url,
        api_base=args.api,
        trigger_selector=args.trigger,
        trigger_type=args.trigger_type,
        form_fields=form_fields,
        field_selector_type=args.field_type,
        captcha_selector=args.captcha_selector,
        wait_before_captcha=args.wait_before,
        wait_after_form=args.wait_after
    )
    
    # Output result
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print_result(result)
    
    # Exit code based on success
    if result.get("status") == "success":
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()