#!/usr/bin/env python3
"""Stop only this ConsultTrack installation on a Linux/Synology NAS.

Matches processes by their run.py argument AND this project's directory.
Run as the same user who starts ConsultTrack. No external packages required.
"""

import os
from pathlib import Path
import signal
import sys

PROJECT_DIR = Path(__file__).resolve().parent
ENTRY_POINT = (PROJECT_DIR / "run.py").resolve()
PROC = Path("/proc")


def is_consulttrack_process(pid):
    """Return True only if PID executes this project's run.py."""
    if pid == os.getpid():
        return False
    proc_dir = PROC / str(pid)
    try:
        if proc_dir.stat().st_uid != os.getuid():
            return False
        args = (proc_dir / "cmdline").read_bytes().split(b"\0")
        args = [os.fsdecode(arg) for arg in args if arg]
        cwd = Path(os.readlink(proc_dir / "cwd"))
        for arg in args[1:]:
            if arg == "-c" or arg == "-m":
                break
            if not arg.endswith("run.py"):
                continue
            candidate = Path(arg)
            if not candidate.is_absolute():
                candidate = cwd / candidate
            if candidate.resolve() == ENTRY_POINT:
                return True
    except (OSError, ValueError):
        pass
    return False


def main():
    if not PROC.is_dir():
        print("ERROR: This script requires Linux /proc.")
        return 1
    matches = sorted(
        int(p.name) for p in PROC.iterdir()
        if p.name.isdigit() and is_consulttrack_process(int(p.name))
    )
    if not matches:
        print("No running ConsultTrack process found for:", ENTRY_POINT)
        return 0
    for pid in matches:
        # Recheck before signalling in case a process exited meanwhile.
        if not is_consulttrack_process(pid):
            continue
        try:
            os.kill(pid, signal.SIGTERM)
            print(f"Sent SIGTERM to ConsultTrack PID {pid}")
        except ProcessLookupError:
            print(f"PID {pid} already stopped")
        except PermissionError:
            print(f"Permission denied for PID {pid}; use the same account as the startup task.", file=sys.stderr)
            return 1
    print("Stop requested. Verify with: ps aux | grep '[r]un.py'")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
