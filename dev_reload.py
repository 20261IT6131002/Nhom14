import subprocess
import sys
import time
from pathlib import Path

IGNORED_DIRS = {".git", "__pycache__", "venv", ".venv"}


def get_snapshot(root: Path) -> dict:
    snapshot = {}
    for path in root.rglob("*.py"):
        if any(part in IGNORED_DIRS for part in path.parts):
            continue
        if path.name == "dev_reload.py":
            continue
        try:
            snapshot[str(path)] = path.stat().st_mtime_ns
        except OSError:
            continue
    return snapshot


def stop_process(proc: subprocess.Popen):
    if proc is None or proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=2)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def start_app(root: Path) -> subprocess.Popen:
    return subprocess.Popen([sys.executable, str(root / "main.py")], cwd=str(root))


def main():
    root = Path(__file__).resolve().parent
    last_snapshot = get_snapshot(root)
    proc = start_app(root)
    print("[dev_reload] Đang theo dõi các file .py. Nhấn Ctrl+C để dừng.")

    try:
        while True:
            time.sleep(0.5)
            current_snapshot = get_snapshot(root)
            if current_snapshot != last_snapshot:
                last_snapshot = current_snapshot
                print("[dev_reload] Đang tải lại main.py...")
                stop_process(proc)
                proc = start_app(root)
    except KeyboardInterrupt:
        stop_process(proc)
        print("[dev_reload] Đã dừng.")


if __name__ == "__main__":
    main()
