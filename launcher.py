import subprocess
import sys
import os
import webbrowser
import time

def main():
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    python = r"C:\Users\mingh\Python_env\polars_py312_venv\Scripts\pythonw.exe"
    server = os.path.join(base_dir, "server.py")
    url = "http://localhost:8765"

    # Start server in background silently
    CREATE_NO_WINDOW = 0x08000000
    subprocess.Popen(
        [python, server],
        creationflags=CREATE_NO_WINDOW,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    time.sleep(1)
    webbrowser.open(url)

if __name__ == "__main__":
    main()
