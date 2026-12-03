import os
import sys
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

APP_URL = os.environ.get("STREAMLIT_APP_URL", "https://underground-spaces.streamlit.app/")

def check_loaded(page) -> bool:
    if page.locator('[data-testid="stAppViewContainer"]').count() > 0:
        return True
    iframe = page.frame_locator("iframe").first
    try:
        if iframe.locator('[data-testid="stAppViewContainer"]').count() > 0:
            return True
    except Exception:
        pass
    return False

def try_click_wake(page) -> bool:
    for target in [page, page.frame_locator("iframe").first]:
        try:
            btn = target.locator("button", has_text="get this app back up")
            if btn.count() > 0 and btn.first.is_visible():
                print("App is sleeping. Clicking wake-up button...")
                btn.first.click()
                return True
        except Exception:
            pass
    return False

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            )
        )
        page = context.new_page()
        try:
            print(f"Visiting {APP_URL}...")
            page.goto(APP_URL, wait_until="domcontentloaded", timeout=90000)

            for elapsed in range(0, 180, 5):
                if check_loaded(page):
                    print(f"App loaded successfully (after {elapsed}s).")
                    return
                try_click_wake(page)
                page.wait_for_timeout(5000)

            print("Timed out waiting for the app container to load.")
            print("Page title:", page.title())
            print("Iframes found:", page.locator("iframe").count())
            sys.exit(1)
        except PlaywrightTimeout:
            print("Navigation timed out.")
            sys.exit(1)
        finally:
            browser.close()

if __name__ == "__main__":
    main()
