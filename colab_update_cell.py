# Colab Update Script for ResumeFilter
# Copy-paste this cell into Google Colab (or run this script) to update your app

import os
import subprocess
import shutil
import time
from pathlib import Path

TARGET_DIR = "/content/resume_matcher_app"

print("This script updates ResumeFilter in Colab from GitHub or Google Drive.")

choice = input("Type 'g' for GitHub pull/clone, 'd' for Google Drive sync: ").strip().lower()

os.makedirs(TARGET_DIR, exist_ok=True)

def run(cmd, cwd=None):
    print(f"\n$ {cmd}")
    proc = subprocess.run(cmd, shell=True, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(proc.stdout)
    return proc.returncode == 0

if choice == 'g':
    repo = input("Git repo URL (leave blank for https://github.com/your-username/ResumeFilter.git): ").strip()
    if not repo:
        repo = "https://github.com/your-username/ResumeFilter.git"
    if os.path.exists(os.path.join(TARGET_DIR, '.git')):
        print("Repository already present — pulling latest changes...")
        run(f"git -C {TARGET_DIR} pull")
    else:
        if any(Path(TARGET_DIR).iterdir()):
            print("Cleaning existing target directory before clone...")
            shutil.rmtree(TARGET_DIR)
            os.makedirs(TARGET_DIR, exist_ok=True)
        print(f"Cloning {repo} → {TARGET_DIR} ...")
        run(f"git clone {repo} {TARGET_DIR}")

elif choice == 'd':
    try:
        from google.colab import drive
        drive.mount('/content/drive', force_remount=False)
    except Exception as e:
        print("Drive mount skipped or failed (if not running in Colab):", e)
    drive_path = input("Enter your Drive folder path (e.g. '/content/drive/My Drive/ResumeFilter'): ").strip()
    if not drive_path:
        drive_path = "/content/drive/My Drive/ResumeFilter"
    if not os.path.exists(drive_path):
        raise SystemExit(f"Drive path not found: {drive_path}")
    print(f"Syncing {drive_path} → {TARGET_DIR} (overwrite)...")
    if os.path.exists(TARGET_DIR):
        shutil.rmtree(TARGET_DIR)
    shutil.copytree(drive_path, TARGET_DIR, dirs_exist_ok=True)
    print("Drive sync complete.")

else:
    raise SystemExit("Invalid choice — run the script again with 'g' or 'd'.")

print("\nFiles in target directory:")
for p in sorted(Path(TARGET_DIR).glob("**/*"))[:40]:
    print(" -", p.relative_to(TARGET_DIR))

req = os.path.join(TARGET_DIR, 'requirements.txt')
if os.path.exists(req):
    install = input("requirements.txt found — install dependencies? (y/n): ").strip().lower()
    if install == 'y':
        print("Installing requirements (this may take a few minutes)...")
        run(f"pip install -r {req}")
        print("Dependencies installation finished.")

print("\nStopping any existing Streamlit processes (if present)...")
run("pkill -f streamlit || true")

start = input("Start Streamlit now in background? (y/n): ").strip().lower()
if start == 'y':
    print("Starting Streamlit in background (port 8501)...")
    proc = subprocess.Popen(
        ["streamlit", "run", "app.py", "--server.port", "8501"],
        cwd=TARGET_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )
    time.sleep(5)
    print("\nStreamlit startup output (first 2000 chars):\n")
    try:
        out = proc.stdout.read(2000)
        print(out)
    except Exception:
        print("(no output available)")
    print("\nIf Streamlit is running, create an ngrok tunnel in a separate cell:")
    print("from pyngrok import ngrok\nngrok.set_auth_token('YOUR_NGROK_TOKEN')\npublic_url = ngrok.connect(8501)\nprint(public_url)")
else:
    print("\nUpdate finished. To start the app later, run these commands:")
    print(f"%cd {TARGET_DIR}")
    print("!streamlit run app.py --server.port 8501 &")

print('\nDone.')
