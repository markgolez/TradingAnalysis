import os
import subprocess

# Script file name
filename = "self_modifying_script.py"
MAX_ITERATIONS = 5  # Maximum number of modifications

# Initialize script if running for the first time
if not os.path.exists(filename):
    with open(filename, "w") as f:
        f.write("""import os
import subprocess

filename = "self_modifying_script.py"
MAX_ITERATIONS = 5  # Maximum number of modifications

# Read the script itself
with open(filename, "r") as f:
    lines = f.readlines()

# Extract iteration count
iteration_count = 0
for line in lines:
    if line.startswith("iteration_count ="):
        iteration_count = int(line.split("=")[1].strip())

# Stop if max iterations reached
if iteration_count >= MAX_ITERATIONS:
    print("Max iterations reached. Stopping modifications.")
    exit()

# Increment iteration count
iteration_count += 1

# Update iteration count in the script
for i, line in enumerate(lines):
    if line.startswith("iteration_count ="):
        lines[i] = f"iteration_count = {iteration_count}\\n"

# Insert new code dynamically (before the last line)
insert_point = len(lines) - 2  # Adjust based on script structure
new_code = f'print("Iteration {iteration_count}: Code modified!")\\n'

lines.insert(insert_point, new_code)

# Write the updated script back
with open(filename, "w") as f:
    f.writelines(lines)

# Restart the script as a separate process
subprocess.run(["python", filename])""")

# Run the script for the first time
subprocess.run(["python", filename])
