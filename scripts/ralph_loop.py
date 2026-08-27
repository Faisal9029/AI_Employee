# ralph_loop.py - Simple Ralph Wiggum loop for Claude Code CLI
import subprocess
import time

MAX_ITERATIONS = 50  # safety cap - stop instead of looping forever if Claude never says TASK COMPLETE
CALL_TIMEOUT_SECONDS = 120  # safety cap - don't hang forever on one Claude call

task_prompt = """
Tum AI Employee ho. Ralph Wiggum loop mein kaam karo.
Task: Needs_Action folder process karo, Plans banao, Done mein move karo.
Jab Needs_Action empty ho jaye to output do: "TASK COMPLETE"
Shuru karo.
"""

print("Ralph Wiggum Loop shuru!")
print("Task: Process Needs_Action folder")

for iteration in range(1, MAX_ITERATIONS + 1):
    print(f"\n--- Iteration {iteration}/{MAX_ITERATIONS} ---")
    try:
        # Claude Code CLI ko non-interactive mode (-p) mein prompt bhejo
        result = subprocess.run(
            ["claude", "-p", task_prompt],
            capture_output=True, text=True,
            timeout=CALL_TIMEOUT_SECONDS,
        )
        output = result.stdout.strip()
    except subprocess.TimeoutExpired:
        print(f"Claude call {CALL_TIMEOUT_SECONDS}s ke baad bhi respond nahi hua - is iteration ko skip karo.")
        continue

    print("\nClaude jawab:")
    print(output)

    if "TASK COMPLETE" in output.upper():
        print("\nTASK COMPLETE! Loop khatam.")
        break

    # Next iteration ke liye previous output add karo
    task_prompt = f"Previous output: {output}\nAb next step karo. Continue loop."

    time.sleep(5)  # thoda wait taake rate limit na lage
else:
    print(f"\n{MAX_ITERATIONS} iterations poori ho gayin bina TASK COMPLETE ke - loop ruk gaya, check karo kya atak gaya hai.")