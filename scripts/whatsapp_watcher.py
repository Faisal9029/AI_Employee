# whatsapp_watcher.py - Final version (no duplicates, reliable detection)
import time
import json
import hashlib
import logging
from datetime import datetime
from pathlib import Path
from playwright.sync_api import sync_playwright

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class WhatsAppWatcher:
    # Keeps to the keyword list in Company_Handbook.md - generic words like
    # "help"/"price"/"quote" were flooding Needs_Action with false positives.
    KEYWORDS = ['urgent', 'asap', 'invoice', 'payment', 'bhej', 'jaldi']
    ERROR_ALERT_THRESHOLD = 5  # consecutive failures before raising an alert flag

    def __init__(self, vault_path: str, session_path: str = "whatsapp_session"):
        self.vault_path = Path(vault_path).resolve()
        self.needs_action = self.vault_path / 'Needs_Action'
        self.needs_action.mkdir(exist_ok=True)
        self.session_path = Path(session_path)
        self.session_path.mkdir(exist_ok=True)
        self.keywords = self.KEYWORDS
        self.check_interval = 30
        # Persisted to disk so a restart doesn't recreate duplicate files
        # for messages already turned into an action item.
        self.seen_path = self.vault_path / '.whatsapp_seen.json'
        self.processed_texts = self._load_seen()
        self.consecutive_errors = 0
        alert_dir = self.vault_path / 'logs'
        alert_dir.mkdir(exist_ok=True)
        self.alert_path = alert_dir / 'WhatsAppWatcher_alert.flag'

    def _load_seen(self) -> set:
        if self.seen_path.exists():
            try:
                return set(json.loads(self.seen_path.read_text()))
            except (json.JSONDecodeError, OSError):
                logger.warning("Could not read %s, starting fresh", self.seen_path)
        return set()

    def _save_seen(self):
        try:
            self.seen_path.write_text(json.dumps(list(self.processed_texts)))
        except OSError as e:
            logger.warning("Could not persist seen-messages file: %s", e)

    @staticmethod
    def _text_hash(text: str) -> str:
        # hashlib instead of hash() - Python's built-in hash() is salted per
        # process (PYTHONHASHSEED), so it can't be compared across restarts.
        return hashlib.sha256(text.encode('utf-8')).hexdigest()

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
                    # Only actual chat-list rows / message bubbles - the old
                    # catch-all "span, div" matched almost every element on
                    # the page and flooded Needs_Action with noise.
                    elements = page.query_selector_all(
                        '[data-testid="cell-frame-container"], [data-testid="chat-list-item"], '
                        '[data-testid="msg-container"], [data-testid="message-incoming"], '
                        '[data-testid="message-outgoing"], [aria-label*="unread"]'
                    )
                    for elem in elements:
                        text_elem = elem.query_selector('[data-testid="msg-preview"], [data-testid="message-content"]')
                        text = text_elem.inner_text().lower().strip() if text_elem else elem.inner_text().lower().strip()
                        if text and any(kw in text for kw in self.keywords):
                            text_hash = self._text_hash(text)
                            if text_hash in self.processed_texts:
                                continue  # duplicate skip
                            self.processed_texts.add(text_hash)
                            self._save_seen()
                            logger.info(f"New urgent message mila: {text[:100]}...")
                            self.create_action_file(text, elem)
                    self._on_success()
                except Exception as e:
                    logger.error(f"Loop error: {e}")
                    self._on_error(str(e))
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

    def _on_success(self):
        if self.consecutive_errors:
            logger.info("Recovered after errors - clearing alert flag")
        self.consecutive_errors = 0
        if self.alert_path.exists():
            self.alert_path.unlink()

    def _on_error(self, reason: str):
        self.consecutive_errors += 1
        if self.consecutive_errors >= self.ERROR_ALERT_THRESHOLD:
            logger.critical(f"{self.consecutive_errors} consecutive errors - writing alert flag")
            self.alert_path.write_text(
                f"{datetime.now().isoformat()} - {self.consecutive_errors} consecutive errors\nLast error: {reason}\n"
            )

if __name__ == "__main__":
    try:
        watcher = WhatsAppWatcher(vault_path=".")
        watcher.run()
    except KeyboardInterrupt:
        logger.info("Watcher stopped by user (Ctrl+C)")
    except Exception as e:
        logger.critical(f"Fatal error: {e}")