import shutil
import os

src = r"C:\Users\biswa\.gemini\antigravity\brain\e0ce1b01-149b-4a36-8ded-e2e2328688d5\system_architecture_diagram_1779238321658.png"
dst = r"assets\images\system_architecture_diagram.png"

try:
    shutil.copy(src, dst)
    print("SUCCESS: Copied system architecture diagram.")
except Exception as e:
    print(f"ERROR: {e}")
