from playwright.sync_api import sync_playwright
import os

class BrowserController:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.page = None
        self.user_data_dir = os.path.abspath("browser_profile")

    def start(self):
        """Launches a persistent browser window to remember logins."""
        self.playwright = sync_playwright().start()
        
        # The 'args' parameter strips the automation flags so Google thinks you are a real human
        self.browser = self.playwright.chromium.launch_persistent_context(
            user_data_dir=self.user_data_dir,
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled'
            ]
        )
        
        self.page = self.browser.pages[0] if self.browser.pages else self.browser.new_page()
        
        return self.page

    def stop(self):
        """Closes the browser safely and saves the session to disk."""
        try:
            if self.browser:
                self.browser.close()
        except Exception:
            pass
            
        try:
            if self.playwright:
                self.playwright.stop()
        except Exception:
            pass