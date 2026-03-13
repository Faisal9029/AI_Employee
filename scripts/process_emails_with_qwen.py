import os
from pathlib import Path
import subprocess  # agar Qwen CLI call karna ho

VAULT = Path("/mnt/d/AI_Employee/AI_Employee")
NEEDS = VAULT / "Needs_Action"
PLANS = VAULT / "Plans"
DONE = VAULT / "Done"

# Ensure directories exist
PLANS.mkdir(exist_ok=True)
DONE.mkdir(exist_ok=True)

for file in NEEDS.glob("*.md"):
    content = file.read_text()
    prompt = f"Tum AI Employee ho. Yeh email: \n{content}\nPlan banao: Objective, Priority, Actions checkboxes, Suggested Reply."

    # Agar Qwen CLI simple command hai
    result = subprocess.run(["qwen", prompt], capture_output=True, text=True)
    plan_text = result.stdout

    plan_file = PLANS / f"PLAN_{file.name}"
    plan_file.write_text(plan_text, encoding='utf-8')

    # Move original to Done
    file.rename(DONE / file.name)
    print(f"Processed: {file.name}")