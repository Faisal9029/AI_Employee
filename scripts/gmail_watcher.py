# gmail_watcher.py - Updated version with error handling for 'payload' issue
import time
import logging
from pathlib import Path
from datetime import datetime
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import os.path

# Logging setup - terminal pe clear messages dikhenge
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BaseWatcher:
    ERROR_ALERT_THRESHOLD = 5  # consecutive failures before raising an alert flag

    def __init__(self, vault_path: str, check_interval: int = 60):
        self.vault_path = Path(vault_path).resolve()  # absolute path better
        self.needs_action = self.vault_path / 'Needs_Action'
        self.needs_action.mkdir(exist_ok=True)
        self.check_interval = check_interval
        self.consecutive_errors = 0
        alert_dir = self.vault_path / 'logs'
        alert_dir.mkdir(exist_ok=True)
        self.alert_path = alert_dir / f'{self.__class__.__name__}_alert.flag'

    def run(self):
        logger.info(f"Starting watcher in vault: {self.vault_path}")
        while True:
            try:
                items = self.check_for_updates()
                if items:
                    logger.info(f"Found {len(items)} new items to process")
                for item in items:
                    self.create_action_file(item)
                self._on_success()
            except Exception as e:
                logger.error(f"Watcher loop error: {e}", exc_info=True)
                self._on_error(str(e))
            time.sleep(self.check_interval)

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

    def check_for_updates(self) -> list:
        raise NotImplementedError

    def create_action_file(self, item) -> Path:
        raise NotImplementedError


class GmailWatcher(BaseWatcher):
    SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

    def __init__(self, vault_path: str):
        super().__init__(vault_path, check_interval=120)
        self.creds = None
        token_path = Path('token.json')

        if token_path.exists():
            self.creds = Credentials.from_authorized_user_file(token_path, self.SCOPES)

        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                logger.info("Refreshing expired token...")
                self.creds.refresh(Request())
            else:
                logger.info("No valid token, starting OAuth flow...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', self.SCOPES)
                self.creds = flow.run_local_server(port=0)
            with open(token_path, 'w') as token_file:
                token_file.write(self.creds.to_json())
            logger.info("Token saved successfully")

        self.service = build('gmail', 'v1', credentials=self.creds)
        self.processed_ids = set()

    def check_for_updates(self) -> list:
        try:
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread label:important'  # ya 'is:unread is:important' agar label nahi
            ).execute()
            messages = results.get('messages', [])
            new_messages = [m for m in messages if m['id'] not in self.processed_ids]
            return new_messages
        except Exception as e:
            logger.error(f"Error checking Gmail: {e}")
            return []

    def create_action_file(self, message) -> Path:
        msg_id = message['id']
        try:
            logger.info(f"Processing message ID: {msg_id}")

            # 'full' format use karo taake payload guaranteed mile
            msg = self.service.users().messages().get(
                userId='me',
                id=msg_id,
                format='full'
            ).execute()

            # Safe payload access
            payload = msg.get('payload', {})
            headers_list = payload.get('headers', [])

            headers = {}
            for header in headers_list:
                name = header.get('name')
                value = header.get('value')
                if name and value:
                    headers[name] = value

            snippet = msg.get('snippet', 'No content available')

            content = f"""---
type: email
from: {headers.get('From', 'Unknown')}
subject: {headers.get('Subject', 'No Subject')}
received: {datetime.now().isoformat()}
message_id: {msg_id}
priority: high
status: pending
---
## Email Content (snippet)
{snippet}

## Full headers (partial)
From: {headers.get('From', 'N/A')}
To: {headers.get('To', 'N/A')}
Date: {headers.get('Date', 'N/A')}

## Suggested Actions
- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing
"""

            filepath = self.needs_action / f"EMAIL_{msg_id}.md"
            filepath.write_text(content)
            self.processed_ids.add(msg_id)

            logger.info(f"Successfully created: {filepath}")
            print(f"[SUCCESS] Created file: {filepath}")  # terminal pe highlight

            return filepath

        except KeyError as ke:
            logger.warning(f"KeyError for message {msg_id}: {ke} - skipping")
            self.processed_ids.add(msg_id)
            return Path()

        except Exception as e:
            logger.error(f"Failed to process message {msg_id}: {e}", exc_info=True)
            self.processed_ids.add(msg_id)
            return Path()


if __name__ == "__main__":
    try:
        watcher = GmailWatcher(vault_path=".")
        watcher.run()
    except KeyboardInterrupt:
        logger.info("Watcher stopped by user (Ctrl+C)")
    except Exception as e:
        logger.critical(f"Fatal error: {e}")