# supervisor.py - Keeps the watchers and processing daemon running.
#
# Previously these were launched manually (start_watchers.sh) with no
# restart on crash - if gmail_watcher.py died, nothing noticed until
# someone checked the dashboard. This launches each as a subprocess and
# restarts it on exit, with backoff and a cap on rapid crash loops.
import sys
import time
import logging
import subprocess
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = [
    "gmail_watcher.py",
    "whatsapp_watcher.py",
    "process_emails_with_claude.py",
]

RESTART_BACKOFF_SECONDS = 10
MAX_RESTARTS_PER_WINDOW = 5
WINDOW_SECONDS = 300  # if a script crashes this many times in this window, stop restarting it


def main():
    procs = {}  # name -> subprocess.Popen
    restart_times = {name: [] for name in SCRIPTS}
    given_up = set()

    def start(name):
        logger.info(f"Starting {name}")
        procs[name] = subprocess.Popen(
            [sys.executable, str(REPO_ROOT / "scripts" / name)],
            cwd=str(REPO_ROOT),
        )

    for name in SCRIPTS:
        start(name)

    try:
        while True:
            time.sleep(5)
            for name in list(procs.keys()):
                if name in given_up:
                    continue
                proc = procs[name]
                if proc.poll() is None:
                    continue  # still running

                logger.warning(f"{name} exited with code {proc.returncode}")
                now = time.time()
                restart_times[name] = [t for t in restart_times[name] if now - t < WINDOW_SECONDS]
                restart_times[name].append(now)

                if len(restart_times[name]) > MAX_RESTARTS_PER_WINDOW:
                    logger.critical(
                        f"{name} crashed {len(restart_times[name])} times in {WINDOW_SECONDS}s - "
                        "giving up, check logs before restarting supervisor.py"
                    )
                    given_up.add(name)
                    continue

                time.sleep(RESTART_BACKOFF_SECONDS)
                start(name)
    except KeyboardInterrupt:
        logger.info("Supervisor stopping - terminating child processes")
        for name, proc in procs.items():
            if proc.poll() is None:
                proc.terminate()


if __name__ == "__main__":
    main()
