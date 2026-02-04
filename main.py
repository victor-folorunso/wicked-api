"""
General-Purpose CAPTCHA Solver using AI Vision
Supports any website with reCAPTCHA v2 image challenges
Allows custom selectors and form interactions
"""

import os
import time
import shutil
import json
import base64
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from urllib.parse import urlparse, parse_qs
from openai import OpenAI

# === FastAPI Setup ===
app = FastAPI(title="AI CAPTCHA Solver", version="2.0")

# Serve tile images
os.makedirs("tiles", exist_ok=True)
app.mount("/tiles", StaticFiles(directory="tiles"), name="tiles")

# === Global Browser ===
driver = None
wait = None

# === Request Models ===
class CaptchaRequest(BaseModel):
    url: str
    captcha_selector: Optional[str] = ".g-recaptcha"  # CSS selector for CAPTCHA div
    trigger_selector: Optional[str] = None  # Selector for element to click to show CAPTCHA
    trigger_type: Optional[str] = "css"  # "css" or "xpath"
    form_fields: Optional[Dict[str, Any]] = None  # Form fields to fill: {selector: value}
    field_selector_type: Optional[str] = "css"  # "css" or "xpath" or "name" or "id"
    wait_before_captcha: Optional[int] = 2  # Seconds to wait before interacting with CAPTCHA
    wait_after_form: Optional[int] = 1  # Seconds to wait after filling form


def init_browser():
    """Initialize headless Chrome browser"""
    global driver, wait
    if driver is None:
        print("🚀 Initializing browser...")
        options = webdriver.ChromeOptions()
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()), 
            options=options
        )
        wait = WebDriverWait(driver, 15)
        print("✅ Browser initialized")


def find_element_by_selector(selector: str, selector_type: str = "css"):
    """
    Find element using different selector strategies
    """
    global driver, wait
    
    try:
        if selector_type == "css":
            return wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
        elif selector_type == "xpath":
            return wait.until(EC.presence_of_element_located((By.XPATH, selector)))
        elif selector_type == "name":
            return wait.until(EC.presence_of_element_located((By.NAME, selector)))
        elif selector_type == "id":
            return wait.until(EC.presence_of_element_located((By.ID, selector)))
        else:
            raise ValueError(f"Unknown selector type: {selector_type}")
    except Exception as e:
        print(f"⚠️  Could not find element with {selector_type} selector '{selector}': {e}")
        return None


def fill_form_fields(form_fields: Dict[str, Any], selector_type: str = "css"):
    """
    Fill form fields before triggering CAPTCHA
    form_fields format: {"selector": "value", ...}
    """
    global driver
    
    if not form_fields:
        return
    
    print(f"📝 Filling {len(form_fields)} form fields...")
    
    for selector, value in form_fields.items():
        try:
            element = find_element_by_selector(selector, selector_type)
            if element:
                element.clear()
                element.send_keys(str(value))
                print(f"  ✅ Filled '{selector}' with '{value}'")
        except Exception as e:
            print(f"  ⚠️  Failed to fill '{selector}': {e}")


def trigger_captcha_display(trigger_selector: str, trigger_type: str = "css"):
    """
    Click element to trigger CAPTCHA display (optional)
    """
    global driver, wait
    
    if not trigger_selector:
        return True
    
    print(f"🎯 Clicking trigger element: {trigger_selector}")
    
    try:
        if trigger_type == "css":
            element = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, trigger_selector))
            )
        elif trigger_type == "xpath":
            element = wait.until(
                EC.element_to_be_clickable((By.XPATH, trigger_selector))
            )
        else:
            print(f"⚠️  Unknown trigger type: {trigger_type}")
            return False
        
        element.click()
        print("✅ Clicked trigger element")
        time.sleep(2)  # Wait for CAPTCHA to appear
        return True
        
    except Exception as e:
        print(f"⚠️  Failed to click trigger: {e}")
        return False


def extract_recaptcha_metadata() -> Dict:
    """Extract reCAPTCHA site key and version"""
    global driver, wait
    
    try:
        recaptcha_div = wait.until(
            EC.presence_of_element_located((By.CLASS_NAME, "g-recaptcha"))
        )
        site_key = recaptcha_div.get_attribute("data-sitekey")
        page_url = driver.current_url
        
        iframe = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//iframe[contains(@src, 'recaptcha')]")
            )
        )
        iframe_src = iframe.get_attribute("src")
        iframe_params = parse_qs(urlparse(iframe_src).query)
        version = iframe_params.get("v", ["unknown"])[0]
        
        return {
            "site_key": site_key,
            "page_url": page_url,
            "version": version
        }
    except Exception as e:
        print(f"⚠️  Could not extract reCAPTCHA metadata: {e}")
        return {}


def click_recaptcha_checkbox() -> bool:
    """Click the initial reCAPTCHA checkbox"""
    global driver, wait
    
    try:
        # Find and switch to reCAPTCHA iframe
        iframe = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//iframe[contains(@src, 'recaptcha/api2/anchor')]")
            )
        )
        driver.switch_to.frame(iframe)
        
        # Click checkbox
        checkbox = wait.until(
            EC.element_to_be_clickable((By.CLASS_NAME, "recaptcha-checkbox-border"))
        )
        checkbox.click()
        print("✅ Clicked reCAPTCHA checkbox")
        
        driver.switch_to.default_content()
        time.sleep(2)  # Wait for challenge to appear
        return True
        
    except Exception as e:
        print(f"❌ Failed to click checkbox: {e}")
        driver.switch_to.default_content()
        return False


def extract_challenge_tiles() -> Dict:
    """Extract CAPTCHA challenge prompt and tile images"""
    global driver, wait
    
    try:
        # Switch to challenge iframe (bframe)
        challenge_iframe = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//iframe[contains(@src, 'bframe')]")
            )
        )
        driver.switch_to.frame(challenge_iframe)
        
        # Get challenge prompt
        try:
            prompt_element = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located(
                    (By.CLASS_NAME, "rc-imageselect-desc-no-canonical")
                )
            )
        except:
            prompt_element = wait.until(
                EC.presence_of_element_located((By.CLASS_NAME, "rc-imageselect-desc"))
            )
        
        prompt_text = prompt_element.text.strip()
        print(f"📝 Challenge prompt: {prompt_text}")
        
        # Wait for tiles to load
        tiles = wait.until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "rc-imageselect-tile"))
        )
        print(f"🧩 Found {len(tiles)} tiles")
        
        # Create tiles directory
        if os.path.exists("tiles"):
            shutil.rmtree("tiles")
        os.makedirs("tiles", exist_ok=True)
        
        # Screenshot each tile
        tile_data = []
        for i, tile in enumerate(tiles):
            tab_index = tile.get_attribute("tabindex")
            
            # Scroll into view
            driver.execute_script("arguments[0].scrollIntoView(true);", tile)
            time.sleep(0.3)
            
            # Screenshot
            filename = f"tiles/tile{i}.png"
            tile.screenshot(filename)
            
            tile_data.append({
                "index": i,
                "tab_index": tab_index,
                "filename": filename
            })
        
        driver.switch_to.default_content()
        
        return {
            "prompt": prompt_text,
            "tiles": tile_data,
            "tile_count": len(tiles)
        }
        
    except Exception as e:
        print(f"❌ Failed to extract challenge: {e}")
        driver.switch_to.default_content()
        raise


def analyze_tile_with_ai(image_path: str, target_object: str) -> bool:
    """
    Use OpenAI GPT-4 Vision to determine if target object is in image
    Returns True if object is present, False otherwise
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable not set")
    
    client = OpenAI(api_key=api_key)
    
    # Read and encode image
    with open(image_path, "rb") as f:
        b64_image = base64.b64encode(f.read()).decode()
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": f"Does this image contain a {target_object}? Answer ONLY with 'YES' or 'NO', nothing else."
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{b64_image}",
                            "detail": "low"  # Faster, cheaper
                        }
                    }
                ]
            }],
            max_tokens=10,
            temperature=0
        )
        
        answer = response.choices[0].message.content.strip().upper()
        return "YES" in answer
        
    except Exception as e:
        print(f"⚠️  AI analysis failed for {image_path}: {e}")
        return False


def solve_challenge_with_ai(tiles: List[Dict], prompt: str) -> List[int]:
    """
    Analyze all tiles with AI vision and return indices to click
    """
    # Parse target object from prompt
    # Example: "Select all images with traffic lights" -> "traffic lights"
    target = prompt.lower()
    for keyword in ["select all images with", "select all squares with", "click on", "select all"]:
        if keyword in target:
            target = target.split(keyword)[-1].strip()
            break
    
    print(f"🎯 Target object: '{target}'")
    
    # Analyze each tile
    tiles_to_click = []
    for tile in tiles:
        print(f"🔍 Analyzing tile {tile['index']}...", end=" ")
        
        contains_object = analyze_tile_with_ai(tile['filename'], target)
        
        if contains_object:
            tiles_to_click.append(tile['index'])
            print("✅ MATCH")
        else:
            print("❌ No match")
    
    print(f"\n🎯 AI selected {len(tiles_to_click)} tiles: {tiles_to_click}")
    return tiles_to_click


def click_tiles_and_verify(tile_indices: List[int]) -> bool:
    """Click the selected tiles and submit"""
    global driver, wait
    
    try:
        # Switch back to challenge iframe
        challenge_iframe = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//iframe[contains(@src, 'bframe')]")
            )
        )
        driver.switch_to.frame(challenge_iframe)
        
        # Click each selected tile
        tiles = wait.until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "rc-imageselect-tile"))
        )
        
        for idx in tile_indices:
            if idx < len(tiles):
                tiles[idx].click()
                time.sleep(0.5)
        
        print(f"✅ Clicked {len(tile_indices)} tiles")
        
        # Click verify button
        verify_button = wait.until(
            EC.element_to_be_clickable((By.ID, "recaptcha-verify-button"))
        )
        verify_button.click()
        print("✅ Clicked verify button")
        
        driver.switch_to.default_content()
        time.sleep(3)  # Wait for verification
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to click tiles: {e}")
        driver.switch_to.default_content()
        return False


# === API ENDPOINTS ===

@app.get("/", response_class=FileResponse)
async def home():
    """Serve the web interface"""
    return FileResponse("index.html")


@app.get("/api")
async def api_info():
    """API information endpoint"""
    return {
        "service": "AI CAPTCHA Solver",
        "version": "2.0",
        "endpoints": {
            "GET /": "Web interface",
            "POST /solve": "Solve CAPTCHA on any URL with custom selectors",
            "GET /health": "Health check",
            "GET /api": "API information"
        },
        "features": [
            "Custom selector support",
            "Form field filling",
            "Trigger element clicking",
            "AI-powered image recognition",
            "Support for any website with reCAPTCHA v2"
        ]
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "browser": driver is not None}


@app.post("/solve")
async def solve_captcha(request: CaptchaRequest):
    """
    Main endpoint: Navigate to URL, detect CAPTCHA, solve with AI
    Supports custom selectors for different websites
    """
    global driver, wait
    
    init_browser()
    
    try:
        print(f"\n{'='*50}")
        print(f"🌐 Navigating to: {request.url}")
        print(f"{'='*50}\n")
        
        # Navigate to URL
        driver.get(request.url)
        time.sleep(request.wait_before_captcha)
        
        # Fill form fields if provided
        if request.form_fields:
            fill_form_fields(request.form_fields, request.field_selector_type)
            time.sleep(request.wait_after_form)
        
        # Trigger CAPTCHA if trigger selector provided
        if request.trigger_selector:
            trigger_captcha_display(request.trigger_selector, request.trigger_type)
        
        # Extract metadata
        metadata = extract_recaptcha_metadata()
        
        # Click checkbox to trigger challenge
        if not click_recaptcha_checkbox():
            return JSONResponse({
                "status": "no_challenge",
                "message": "Checkbox passed without image challenge"
            })
        
        # Check if challenge appeared
        try:
            challenge_iframe = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located(
                    (By.XPATH, "//iframe[contains(@src, 'bframe')]")
                )
            )
        except TimeoutException:
            return JSONResponse({
                "status": "no_challenge",
                "message": "No image challenge appeared. Checkbox likely passed automatically."
            })
        
        # Extract challenge tiles
        challenge_data = extract_challenge_tiles()
        
        # Solve with AI
        selected_tiles = solve_challenge_with_ai(
            challenge_data["tiles"],
            challenge_data["prompt"]
        )
        
        # Click tiles and verify
        success = click_tiles_and_verify(selected_tiles)
        
        # Save metadata
        result_metadata = {
            "url": request.url,
            "custom_selectors": {
                "captcha_selector": request.captcha_selector,
                "trigger_selector": request.trigger_selector,
                "trigger_type": request.trigger_type,
                "form_fields": request.form_fields
            },
            "recaptcha": metadata,
            "challenge": challenge_data,
            "ai_selection": selected_tiles,
            "success": success
        }
        
        with open("tiles/metadata.json", "w") as f:
            json.dump(result_metadata, f, indent=2)
        
        return JSONResponse({
            "status": "success" if success else "failed",
            "prompt": challenge_data["prompt"],
            "tiles_selected": len(selected_tiles),
            "selected_indices": selected_tiles,
            "metadata": result_metadata
        })
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "error": str(e),
                "url": request.url
            }
        )


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up browser on shutdown"""
    global driver
    if driver:
        driver.quit()
        print("🛑 Browser closed")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)