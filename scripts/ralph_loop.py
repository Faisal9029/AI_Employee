# ralph_loop.py - Simple Ralph Wiggum loop for Qwen
import subprocess
import time

task_prompt = """
Tum AI Employee ho. Ralph Wiggum loop mein kaam karo.
Task: Needs_Action folder process karo, Plans banao, Done mein move karo.
Jab Needs_Action empty ho jaye to output do: "TASK COMPLETE"
Shuru karo.
"""

print("Ralph Wiggum Loop shuru!")
print("Task: Process Needs_Action folder")

while True:
    # Qwen ko prompt bhejo (tumhara Qwen command change kar lo agar alag hai)
    result = subprocess.run(["qwen", task_prompt], capture_output=True, text=True)
    output = result.stdout.strip()

    print("\nQwen jawab:")
    print(output)

    if "TASK COMPLETE" in output.upper():
        print("\nTASK COMPLETE! Loop khatam.")
        break

    # Next iteration ke liye previous output add karo
    task_prompt = f"Previous output: {output}\nAb next step karo. Continue loop."

    time.sleep(5)  # thoda wait taake rate limit na lage