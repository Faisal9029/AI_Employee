# archive_old_items.py - Company_Handbook.md says Done/ and Plans/ should
# be archived weekly/monthly, but nothing actually did it, so both folders
# only ever grew. Moves anything older than ARCHIVE_AFTER_DAYS into
# Archive/<folder>/<YYYY-MM>/, keeping the original filename.
#
# Run manually, or schedule weekly (Windows Task Scheduler / cron).
import shutil
import logging
from datetime import datetime, timedelta
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

VAULT = Path(__file__).resolve().parent.parent
ARCHIVE_AFTER_DAYS = 30
FOLDERS_TO_ARCHIVE = ["Done", "Plans"]


def archive_folder(folder_name: str) -> int:
    source = VAULT / folder_name
    if not source.exists():
        return 0

    cutoff = datetime.now() - timedelta(days=ARCHIVE_AFTER_DAYS)
    archived = 0

    for file in source.glob("*.md"):
        mtime = datetime.fromtimestamp(file.stat().st_mtime)
        if mtime >= cutoff:
            continue

        month_dir = VAULT / "Archive" / folder_name / mtime.strftime("%Y-%m")
        month_dir.mkdir(parents=True, exist_ok=True)

        target = month_dir / file.name
        if target.exists():
            target = month_dir / f"{file.stem}_{int(file.stat().st_mtime)}{file.suffix}"

        shutil.move(str(file), str(target))
        archived += 1

    return archived


def main():
    logger.info(f"Archiving items older than {ARCHIVE_AFTER_DAYS} days from: {', '.join(FOLDERS_TO_ARCHIVE)}")
    total = 0
    for folder in FOLDERS_TO_ARCHIVE:
        count = archive_folder(folder)
        total += count
        logger.info(f"{folder}: {count} file(s) archived")
    logger.info(f"Done. {total} file(s) archived in total.")


if __name__ == "__main__":
    main()
