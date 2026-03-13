import os
import shutil
import subprocess
from datetime import datetime


VAULT = r"/mnt/d/AI_Employee/AI_Employee"

NEEDS_ACTION = os.path.join(VAULT, "Needs_Action")
PLANS = os.path.join(VAULT, "Plans")
DONE = os.path.join(VAULT, "Done")
LOGS = os.path.join(VAULT, "Logs")


def log(message):
    log_file = os.path.join(LOGS, "activity.log")
    with open(log_file, "a") as f:
        f.write(f"{datetime.now()} - {message}\n")


def run_ccr(prompt):
    result = subprocess.run(
        ["ccr", "run", prompt],
        capture_output=True,
        text=True
    )
    return result.stdout


def process_file(filepath):
    filename = os.path.basename(filepath)

    with open(filepath, "r") as f:
        content = f.read()

    prompt = f"""
You are a professional AI Employee.

Task:
{content}

Create a clear step-by-step plan.
"""

    response = run_ccr(prompt)

    plan_path = os.path.join(PLANS, f"PLAN_{filename}")

    with open(plan_path, "w") as f:
        f.write(response)

    shutil.move(filepath, os.path.join(DONE, filename))

    log(f"Processed {filename}")


def main():
    files = os.listdir(NEEDS_ACTION)

    for file in files:
        filepath = os.path.join(NEEDS_ACTION, file)
        if os.path.isfile(filepath):
            process_file(filepath)


if __name__ == "__main__":
    main()