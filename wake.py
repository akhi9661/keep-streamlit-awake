import os
import sys
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

APP_URL = os.environ.get("STREAMLIT_APP_URL", "https://underground-spaces.streamlit.app/")

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            print(f"Visiting {APP_URL}...")
            page.goto(APP_URL, wait_until="domcontentloaded", timeout=90000)
            page.wait_for_timeout(8000)
            print("Page title:", page.title())

            wake_button = page.get_by_role("button", name="Yes, get this app back up!")
            if wake_button.is_visible():
                print("App is sleeping. Clicking wake-up button...")
                wake_button.click()
            else:
                print("Wake button not visible immediately; waiting for app or boot...")

            page.wait_for_selector('div[data-testid="stAppViewContainer"]', timeout=180000)
            print("App loaded successfully.")
        except PlaywrightTimeout:
            print("Timed out waiting for the app container to load.")
            print("Current URL:", page.url)
            body_text = page.inner_text("body") if page.locator("body").count() > 0 else ""
            print("Visible text snippet:", body_text[:500].replace("\n", " "))
            sys.exit(1)
        finally:
            browser.close()

if __name__ == "__main__":
    main()
