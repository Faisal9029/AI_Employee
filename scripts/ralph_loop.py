# ralph_loop.py - Simple Ralph Wiggum loop for Qwen
import subprocess
import time

MAX_ITERATIONS = 50  # safety cap - stop instead of looping forever if Qwen never says TASK COMPLETE
CALL_TIMEOUT_SECONDS = 120  # safety cap - don't hang forever on one Qwen call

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
        # Qwen ko prompt bhejo (tumhara Qwen command change kar lo agar alag hai)
        result = subprocess.run(
            ["qwen", task_prompt],
            capture_output=True, text=True,
            timeout=CALL_TIMEOUT_SECONDS,
        )
        output = result.stdout.strip()
    except subprocess.TimeoutExpired:
        print(f"Qwen call {CALL_TIMEOUT_SECONDS}s ke baad bhi respond nahi hua - is iteration ko skip karo.")
        continue

    print("\nQwen jawab:")
    print(output)

    if "TASK COMPLETE" in output.upper():
        print("\nTASK COMPLETE! Loop khatam.")
        break

    # Next iteration ke liye previous output add karo
    task_prompt = f"Previous output: {output}\nAb next step karo. Continue loop."

    time.sleep(5)  # thoda wait taake rate limit na lage
else:
    print(f"\n{MAX_ITERATIONS} iterations poori ho gayin bina TASK COMPLETE ke - loop ruk gaya, check karo kya atak gaya hai.")