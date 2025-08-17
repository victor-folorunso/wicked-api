import os
import sys
import time
import json
import shutil
from urllib.parse import urlparse, parse_qs

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# 2Captcha
from twocaptcha import TwoCaptcha

# === FastAPI Setup ===
app = FastAPI()

# === Global Selenium driver ===
driver = None
wait = None


def init_browser():
    """Initialize the global browser driver and wait if not already initialized."""
    global driver, wait
    if driver is None:
        print("🚀 Initializing browser...")
        options = webdriver.ChromeOptions()
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--window-size=1920,1080")
        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()), options=options
        )
        wait = WebDriverWait(driver, 15)


def extract_recaptcha_payload():
    """Extract sitekey and version details for the reCAPTCHA challenge."""
    global driver, wait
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
    recaptcha_version = iframe_params.get("v", ["unknown"])[0]

    return {
        "googlekey": site_key,
        "pageurl": page_url,
        "version": recaptcha_version,
    }


@app.get("/")
async def home(request: Request):
    return {"status": "ok"}


@app.get("/captchainit")
async def init_captcha():
    global driver, wait
    init_browser()

    plate_number = "ABC1234"

    try:
        # Step 1: Load NYCServ and go to Towed Vehicle page
        driver.get("https://nycserv.nyc.gov/NYCServWeb/NYCSERVMain")

        towed_link = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, '//img[@alt="Locate Towed Vehicle"]/parent::a')
            )
        )
        towed_link.click()

        # Step 2: Input Plate Number
        search_input = wait.until(
            EC.presence_of_element_located((By.NAME, "searchplate"))
        )
        search_input.clear()
        search_input.send_keys(plate_number)

        # Step 3: Extract sitekey & URL
        payload = extract_recaptcha_payload()

        # Step 4: Solve reCAPTCHA using 2Captcha
        api_key = os.getenv("APIKEY_2CAPTCHA", "YOUR_API_KEY")  # Set via .env or system env
        solver = TwoCaptcha(api_key)

        print(f"🧠 Solving captcha with sitekey: {payload['googlekey']}")

        result = solver.recaptcha(
            sitekey=payload["googlekey"],
            url=payload["pageurl"],
        )

        print("✅ Captcha Solved:", result)

        return {
            "captcha": "solved",
            "response": result["code"]
        }

    except Exception as e:
        print(f"❌ Error: {e}")
        return JSONResponse(status_code=500, content={"error": str(e)})
