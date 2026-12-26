import subprocess
import sys
import os
import webbrowser
import time
import json

PORT = 8765
CONFIG_FILE = "parquet_viewer_config.json"


def get_base_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def load_config():
    base = get_base_dir()
    config_path = os.path.join(base, CONFIG_FILE)
    if os.path.isfile(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return {}


def save_config(config):
    base = get_base_dir()
    config_path = os.path.join(base, CONFIG_FILE)
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def ask_python_path():
    import tkinter as tk
    from tkinter import filedialog, messagebox

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    root.title("Parquet Viewer - Select Python")

    messagebox.showinfo(
        "Parquet Viewer",
        "Welcome!\n\n"
        "Please select your Python interpreter (python.exe)\n"
        "that has polars installed.\n\n"
        "If you don't have polars, install it first:\n"
        "  pip install polars"
    )

    python_path = filedialog.askopenfilename(
        title="Select Python Interpreter",
        filetypes=[
            ("Python executable", "python.exe pythonw.exe"),
            ("All files", "*.*")
        ],
        initialdir=os.path.expanduser("~")
    )

    root.destroy()
    return python_path


def validate_python(python_path):
    if not python_path or not os.path.isfile(python_path):
        return False, "Python executable not found"

    try:
        result = subprocess.run(
            [python_path, "-c", "import polars; print(polars.__version__)"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            return True, result.stdout.strip()
        else:
            stderr = result.stderr.strip()
            if "polars" in stderr.lower():
                return False, "polars not installed.\n\nRun: pip install polars"
            return False, stderr or "Unknown error"
    except subprocess.TimeoutExpired:
        return False, "Python command timed out"
    except Exception as e:
        return False, str(e)


def start_server(python_path):
    base = get_base_dir()
    server_script = os.path.join(base, "server.py")

    if not os.path.isfile(server_script):
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        messagebox.showerror(
            "Error",
            f"server.py not found!\n\nExpected at:\n{server_script}\n\n"
            "Please make sure server.py and index.html are in the same directory as this executable."
        )
        root.destroy()
        sys.exit(1)

    CREATE_NO_WINDOW = 0x08000000
    proc = subprocess.Popen(
        [python_path, server_script],
        creationflags=CREATE_NO_WINDOW,
        cwd=base,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    return proc


def main():
    base = get_base_dir()
    os.chdir(base)

    # Load saved config
    config = load_config()
    python_path = config.get("python_path")

    # Validate saved path
    if python_path:
        valid, message = validate_python(python_path)
        if not valid:
            python_path = None

    # Ask user if no valid path
    if not python_path:
        python_path = ask_python_path()
        if not python_path:
            sys.exit(0)

        valid, message = validate_python(python_path)
        if not valid:
            import tkinter as tk
            from tkinter import messagebox
            root = tk.Tk()
            root.withdraw()
            root.attributes("-topmost", True)
            messagebox.showerror("Invalid Python", f"Selected Python is not valid:\n\n{message}")
            root.destroy()
            sys.exit(1)

        # Save for next time
        config["python_path"] = python_path
        save_config(config)

    # Start server
    proc = start_server(python_path)

    # Wait for server
    time.sleep(2)

    # Open browser
    webbrowser.open(f"http://localhost:{PORT}")

    # Wait for process
    try:
        proc.wait()
    except KeyboardInterrupt:
        proc.terminate()
        sys.exit(0)


if __name__ == "__main__":
    main()
