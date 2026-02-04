#!/usr/bin/env python3
"""
Example script demonstrating programmatic usage of the CAPTCHA solver API
"""

import requests
import json
import time


def solve_generic_captcha(url: str):
    """
    Solve CAPTCHA on a generic website
    """
    print(f"🎯 Solving CAPTCHA on: {url}")
    
    response = requests.post(
        "http://localhost:8000/solve",
        json={"url": url},
        timeout=120
    )
    
    result = response.json()
    print(f"✅ Status: {result['status']}")
    return result


def solve_with_form_fields(url: str, fields: dict):
    """
    Solve CAPTCHA after filling form fields
    """
    print(f"📝 Filling form and solving CAPTCHA on: {url}")
    
    response = requests.post(
        "http://localhost:8000/solve",
        json={
            "url": url,
            "form_fields": fields,
            "field_selector_type": "css"
        },
        timeout=120
    )
    
    result = response.json()
    print(f"✅ Status: {result['status']}")
    print(f"📊 Tiles selected: {result.get('tiles_selected', 0)}")
    return result


def solve_nyc_towed_vehicle(plate_number: str):
    """
    Solve CAPTCHA on NYC towed vehicle lookup
    (Example of complex selector usage)
    """
    print(f"🚗 Looking up towed vehicle: {plate_number}")
    
    response = requests.post(
        "http://localhost:8000/solve",
        json={
            "url": "https://nycserv.nyc.gov/NYCServWeb/NYCSERVMain",
            "trigger_selector": '//img[@alt="Locate Towed Vehicle"]/parent::a',
            "trigger_type": "xpath",
            "form_fields": {
                "searchplate": plate_number
            },
            "field_selector_type": "name",
            "wait_before_captcha": 2,
            "wait_after_form": 1
        },
        timeout=120
    )
    
    result = response.json()
    print(f"✅ Status: {result['status']}")
    
    if result['status'] == 'success':
        print(f"🎉 Successfully solved CAPTCHA for plate {plate_number}")
    
    return result


def solve_with_custom_timing(url: str):
    """
    Solve CAPTCHA with custom timing for slow websites
    """
    print(f"⏱️  Solving with extended timing on: {url}")
    
    response = requests.post(
        "http://localhost:8000/solve",
        json={
            "url": url,
            "wait_before_captcha": 5,  # Wait 5 seconds
            "wait_after_form": 3        # Wait 3 seconds after form
        },
        timeout=120
    )
    
    result = response.json()
    return result


def batch_solve_example():
    """
    Example: Solve CAPTCHAs on multiple URLs
    """
    urls = [
        "https://example1.com/form",
        "https://example2.com/contact",
        "https://example3.com/signup"
    ]
    
    results = []
    for url in urls:
        print(f"\n{'='*60}")
        print(f"Processing: {url}")
        print('='*60)
        
        try:
            result = solve_generic_captcha(url)
            results.append({
                "url": url,
                "status": result['status'],
                "success": result['status'] == 'success'
            })
        except Exception as e:
            print(f"❌ Error: {e}")
            results.append({
                "url": url,
                "status": "error",
                "success": False
            })
        
        time.sleep(2)  # Polite delay between requests
    
    # Summary
    print(f"\n{'='*60}")
    print("📊 BATCH RESULTS")
    print('='*60)
    success_count = sum(1 for r in results if r['success'])
    print(f"✅ Successful: {success_count}/{len(results)}")
    print(f"❌ Failed: {len(results) - success_count}/{len(results)}")
    
    return results


def check_server_health():
    """
    Check if the CAPTCHA solver server is running
    """
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ Server is healthy")
            return True
        else:
            print("⚠️  Server responded with error")
            return False
    except requests.exceptions.RequestException:
        print("❌ Server is not running")
        print("💡 Start it with: python captcha_solver.py")
        return False


def get_api_info():
    """
    Get API information and capabilities
    """
    try:
        response = requests.get("http://localhost:8000/api", timeout=5)
        info = response.json()
        
        print("\n📚 API INFORMATION")
        print("="*60)
        print(f"Service: {info.get('service')}")
        print(f"Version: {info.get('version')}")
        print("\nEndpoints:")
        for endpoint, desc in info.get('endpoints', {}).items():
            print(f"  {endpoint}: {desc}")
        print("\nFeatures:")
        for feature in info.get('features', []):
            print(f"  • {feature}")
        print("="*60)
        
        return info
    except requests.exceptions.RequestException as e:
        print(f"❌ Could not get API info: {e}")
        return None


# ==================== MAIN EXAMPLES ====================

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════╗
║         AI CAPTCHA Solver - Usage Examples              ║
╚══════════════════════════════════════════════════════════╝
""")
    
    # Check if server is running
    if not check_server_health():
        exit(1)
    
    # Get API info
    get_api_info()
    
    print("\n" + "="*60)
    print("Choose an example to run:")
    print("="*60)
    print("1. Solve generic CAPTCHA")
    print("2. Solve with form fields")
    print("3. Solve NYC towed vehicle lookup")
    print("4. Solve with custom timing")
    print("5. Batch solve multiple URLs")
    print("6. Exit")
    print("="*60)
    
    choice = input("\nEnter choice (1-6): ").strip()
    
    if choice == "1":
        url = input("Enter URL: ").strip()
        if url:
            solve_generic_captcha(url)
    
    elif choice == "2":
        url = input("Enter URL: ").strip()
        print("Enter form fields (format: selector=value, one per line)")
        print("Example: #email=test@test.com")
        print("Press Enter twice when done:")
        
        fields = {}
        while True:
            line = input().strip()
            if not line:
                break
            if "=" in line:
                selector, value = line.split("=", 1)
                fields[selector] = value
        
        if url and fields:
            solve_with_form_fields(url, fields)
    
    elif choice == "3":
        plate = input("Enter plate number (e.g., ABC1234): ").strip()
        if plate:
            solve_nyc_towed_vehicle(plate)
    
    elif choice == "4":
        url = input("Enter URL: ").strip()
        if url:
            solve_with_custom_timing(url)
    
    elif choice == "5":
        print("\n⚠️  Warning: This will attempt to solve CAPTCHAs on 3 example URLs")
        confirm = input("Continue? (y/n): ").strip().lower()
        if confirm == 'y':
            batch_solve_example()
    
    elif choice == "6":
        print("👋 Goodbye!")
    
    else:
        print("❌ Invalid choice")
    
    print("\n✅ Done!")