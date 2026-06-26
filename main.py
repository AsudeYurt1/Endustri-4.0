import subprocess
import sys
import time
import os

print("🚀 System starting...")

def run_cv():
    print("🎥 Starting camera AI system...")
    subprocess.Popen([sys.executable, "sonHali.py"])

def run_dashboard():
    print("📊 Starting Streamlit dashboard...")
    subprocess.Popen([
        "streamlit", "run", "dashboard.py"
    ])

if __name__ == "__main__":
    run_cv()

    # sleep for cam
    time.sleep(2)

    run_dashboard()

    print("✅ System running:")
    print(" - Camera AI: ACTIVE")
    print(" - Dashboard: http://localhost:8501")

    while True:
        time.sleep(10)