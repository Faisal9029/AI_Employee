# process_emails_with_claude.py - Processing daemon for Needs_Action.
#
# Reads each item in Needs_Action, asks the Claude Code CLI for a plan, and
# files the result per Company_Handbook.md: confident plans go to Done,
# anything under the confidence threshold is escalated to Pending_Approval
# for a human to check instead of being auto-completed.
import re
import time
import logging
import subprocess
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

VAULT = Path(__file__).resolve().parent.parent
NEEDS_ACTION = VAULT / "Needs_Action"
PLANS = VAULT / "Plans"
DONE = VAULT / "Done"
PENDING_APPROVAL = VAULT / "Pending_Approval"

for d in (NEEDS_ACTION, PLANS, DONE, PENDING_APPROVAL):
    d.mkdir(exist_ok=True)

CHECK_INTERVAL = 300  # seconds between sweeps of Needs_Action
CLAUDE_TIMEOUT = 120  # seconds per Claude call
CONFIDENCE_THRESHOLD = 80  # per Company_Handbook.md

CONFIDENCE_RE = re.compile(r"CONFIDENCE:\s*(\d+)", re.IGNORECASE)


def process_file(file: Path):
    content = file.read_text(encoding='utf-8')
    prompt = (
        f"Tum AI Employee ho. Yeh item hai:\n{content}\n\n"
        "Plan banao: Objective, Priority, Actions checkboxes, Suggested Reply.\n"
        "End mein ye do lines zaroor do (exact format se):\n"
        "CONFIDENCE: <0-100, kitna confident ho ke ye plan bina human review ke theek hai>\n"
        "REASON: <ek line, especially agar confidence kam hai>"
    )

    result = subprocess.run(["claude", "-p", prompt], capture_output=True, text=True, timeout=CLAUDE_TIMEOUT)
    plan_text = result.stdout

    match = CONFIDENCE_RE.search(plan_text)
    # Missing/unparseable confidence is treated as low confidence, not
    # auto-approved - fail safe towards a human checking it.
    confidence = int(match.group(1)) if match else 0

    plan_file = PLANS / f"PLAN_{file.name}"
    plan_file.write_text(plan_text, encoding='utf-8')

    if confidence < CONFIDENCE_THRESHOLD:
        file.rename(PENDING_APPROVAL / file.name)
        logger.warning(f"{file.name}: confidence {confidence}% < {CONFIDENCE_THRESHOLD}% - escalated to Pending_Approval")
    else:
        file.rename(DONE / file.name)
        logger.info(f"{file.name}: confidence {confidence}% - moved to Done")


def run():
    logger.info(f"Processing daemon shuru. Vault: {VAULT}")
    while True:
        try:
            files = list(NEEDS_ACTION.glob("*.md"))
            if files:
                logger.info(f"{len(files)} items mile processing ke liye")
            for file in files:
                try:
                    process_file(file)
                except subprocess.TimeoutExpired:
                    logger.error(f"{file.name}: Claude call {CLAUDE_TIMEOUT}s ke baad bhi timeout - agli cycle mein retry hoga")
                except Exception as e:
                    logger.error(f"{file.name}: processing failed: {e}", exc_info=True)
        except Exception as e:
            logger.error(f"Sweep error: {e}", exc_info=True)
        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        logger.info("Processing daemon stopped by user (Ctrl+C)")
