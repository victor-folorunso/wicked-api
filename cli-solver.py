#!/usr/bin/env python3
"""
CLI tool for AI CAPTCHA Solver
Usage: python cli_solver.py --url https://example.com
"""

import argparse
import requests
import json
import sys
from typing import Optional


def solve_captcha(url: str, api_base: str = "http://localhost:8000") -> dict:
    """
    Send solve request to the API server
    """
    print(f"🚀 Sending CAPTCHA solve request for: {url}")
    print(f"📡 API Server: {api_base}")
    
    try:
        response = requests.post(
            f"{api_base}/solve",
            json={"url": url},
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
    else:
        print(f"❓ Status: {status.upper()}")
    
    print(f"\n📝 Challenge Prompt: {result.get('prompt', 'N/A')}")
    print(f"🎯 Tiles Selected: {result.get('tiles_selected', 0)}")
    print(f"📍 Selected Indices: {result.get('selected_indices', [])}")
    
    if result.get("metadata"):
        print(f"\n💾 Full metadata saved to: tiles/metadata.json")
    
    print("="*60 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="AI-powered CAPTCHA solver",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli_solver.py --url https://example.com/form
  python cli_solver.py --url https://example.com --api http://localhost:8000
  
Requirements:
  - Server must be running (python captcha_solver.py)
  - OPENAI_API_KEY environment variable must be set
        """
    )
    
    parser.add_argument(
        "--url",
        required=True,
        help="Target URL containing reCAPTCHA"
    )
    
    parser.add_argument(
        "--api",
        default="http://localhost:8000",
        help="API server base URL (default: http://localhost:8000)"
    )
    
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output raw JSON instead of pretty print"
    )
    
    args = parser.parse_args()
    
    # Solve CAPTCHA
    result = solve_captcha(args.url, args.api)
    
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