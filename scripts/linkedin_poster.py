# linkedin_poster.py - Updated with longer timeout & better load handling
from playwright.sync_api import sync_playwright
import time

def post_to_linkedin(draft_text):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # False rakho pehli baar
        page = browser.new_page()
        page.goto('https://www.linkedin.com/feed/', wait_until='commit', timeout=120000)
        time.sleep(10)  # extra wait for full load

        print("LinkedIn login kar lo browser mein, phir Enter press karo yahan terminal mein")
        input("Enter press karo after login...")

        # Post box click
        try:
            page.click('div[aria-label="Start a post"]', timeout=30000)
            time.sleep(3)
        except:
            print("Post box click nahi hua – manual kar lo browser mein")
            input("Post box click kar ke Enter press karo...")

        # Text paste
        page.fill('div[contenteditable="true"]', draft_text)
        time.sleep(2)

        # Auto post uncomment kar do agar chaho
        # page.click('button:has-text("Post")')
        # print("Post kar diya! LinkedIn pe check karo")

        input("Test complete. Enter press karo to band karne ke liye...")
        browser.close()

if __name__ == "__main__":
    draft = """Bronze & Silver tier complete! AI Employee project mein Gmail + WhatsApp watchers live hain. Urgent messages pe plans generate ho rahe hain. Local-first privacy-focused agent bana raha hoon. Next: Odoo integration. Interested? Comment/DM! #AI #Automation #Hackathon"""

    post_to_linkedin(draft)