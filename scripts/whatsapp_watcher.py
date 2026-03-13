# whatsapp_watcher.py - Final version (no duplicates, reliable detection)
import time
import logging
from pathlib import Path
from playwright.sync_api import sync_playwright

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class WhatsAppWatcher:
    def __init__(self, vault_path: str, session_path: str = "whatsapp_session"):
        self.vault_path = Path(vault_path).resolve()
        self.needs_action = self.vault_path / 'Needs_Action'
        self.needs_action.mkdir(exist_ok=True)
        self.session_path = Path(session_path)
        self.session_path.mkdir(exist_ok=True)
        self.keywords = ['urgent', 'asap', 'invoice', 'payment', 'help', 'price', 'quote', 'bhej', 'karna', 'jaldi', 'payment', 'urgent', 'invoice']
        self.check_interval = 30
        self.processed_texts = set()  # Duplicate rokne ke liye (text hash)

    def run(self):
        logger.info(f"Starting WhatsApp Watcher in vault: {self.vault_path}")
        with sync_playwright() as p:
            browser = p.chromium.launch_persistent_context(
                user_data_dir=self.session_path,
                headless=False,  # False rakho taake browser dekh sako (QR ya chat list)
                args=['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage', '--start-maximized']
            )
            page = browser.new_page()
            page.goto('https://web.whatsapp.com')

            logger.info("WhatsApp Web opened. Login / chat list load hone ka wait...")

            try:
                # 10 min wait for chat list or dashboard
                page.wait_for_selector('[data-testid="chat-list"], div[role="list"], [data-testid="pane-side"]', timeout=600000)
                logger.info("Chat list ya dashboard load ho gaya! Monitoring shuru.")
                page.wait_for_load_state('networkidle', timeout=30000)
                time.sleep(5)
            except Exception as e:
                logger.warning(f"Load mein issue: {e}")
                page.screenshot(path="whatsapp_load_debug.png")
                logger.info("Screenshot saved: whatsapp_load_debug.png - check karo.")

            logger.info("Monitoring shuru! Naye urgent messages pe file banayega (duplicates skip)")
            while True:
                try:
                    # All possible chat/message elements
                    elements = page.query_selector_all(
                        '[data-testid="cell-frame-container"], [data-testid="chat-list-item"], [data-testid="msg-container"], [data-testid="message-incoming"], [data-testid="message-outgoing"], [aria-label*="unread"], div[role="listitem"], span, div'
                    )
                    for elem in elements:
                        text_elem = elem.query_selector('[data-testid="msg-preview"], [data-testid="message-content"], span, div')
                        text = text_elem.inner_text().lower().strip() if text_elem else elem.inner_text().lower().strip()
                        if text and any(kw in text for kw in self.keywords):
                            text_hash = hash(text)
                            if text_hash in self.processed_texts:
                                continue  # duplicate skip
                            self.processed_texts.add(text_hash)
                            logger.info(f"New urgent message mila: {text[:100]}...")
                            self.create_action_file(text, elem)
                except Exception as e:
                    logger.error(f"Loop error: {e}")
                time.sleep(self.check_interval)

            browser.close()

    def create_action_file(self, text: str, element):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        content = f"""---
type: whatsapp
from: Unknown (preview)
received: {timestamp}
priority: high
keywords: {', '.join(kw for kw in self.keywords if kw in text)}
status: pending
---
## Message Preview
{text[:1000]}...

## Suggested Actions
- [ ] WhatsApp kholo aur reply karo
- [ ] Payment/invoice hai to approval maango
- [ ] Chat archive kar do handling ke baad
"""

        filepath = self.needs_action / f"WHATSAPP_{int(time.time())}.md"
        filepath.write_text(content)
        logger.info(f"File bani: {filepath}")
        print(f"[SUCCESS] Urgent WhatsApp message file bani: {filepath}")

if __name__ == "__main__":
    try:
        watcher = WhatsAppWatcher(vault_path=".")
        watcher.run()
    except KeyboardInterrupt:
        logger.info("Watcher stopped by user (Ctrl+C)")
    except Exception as e:
        logger.critical(f"Fatal error: {e}")