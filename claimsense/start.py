#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════╗
║           ClaimSense AI — One-Click Launcher                 ║
║      AI-Powered Insurance Claims Automation MVP              ║
║                                                              ║
║   Usage:  python start.py                                    ║
║   Stop:   Ctrl+C                                             ║
╚══════════════════════════════════════════════════════════════╝
"""

import os
import sys
import subprocess
import platform
import time
import shutil
import threading
import webbrowser
from pathlib import Path

# ── Terminal colors ───────────────────────────────────────────────────────────
class C:
    NAVY   = "\033[38;5;17m"
    TEAL   = "\033[38;5;38m"
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    RED    = "\033[91m"
    BOLD   = "\033[1m"
    DIM    = "\033[2m"
    RESET  = "\033[0m"

def p(msg, color=C.RESET, end="\n"):
    print(f"{color}{msg}{C.RESET}", end=end)

def banner():
    print()
    p("╔══════════════════════════════════════════════════════════════╗", C.TEAL)
    p("║                                                              ║", C.TEAL)
    p("║   ██████╗██╗      █████╗ ██╗███╗   ███╗                    ║", C.TEAL)
    p("║  ██╔════╝██║     ██╔══██╗██║████╗ ████║                    ║", C.TEAL)
    p("║  ██║     ██║     ███████║██║██╔████╔██║                    ║", C.TEAL)
    p("║  ██║     ██║     ██╔══██║██║██║╚██╔╝██║                    ║", C.TEAL)
    p("║  ╚██████╗███████╗██║  ██║██║██║ ╚═╝ ██║                    ║", C.TEAL)
    p("║   ╚═════╝╚══════╝╚═╝  ╚═╝╚═╝╚═╝     ╚═╝  SENSE  AI        ║", C.TEAL)
    p("║                                                              ║", C.TEAL)
    p("║      AI-Powered Insurance Claims Automation MVP             ║", C.TEAL)
    p("║      Cognizant Technoverse Hackathon 2026                   ║", C.TEAL)
    p("║                                                              ║", C.TEAL)
    p("╚══════════════════════════════════════════════════════════════╝", C.TEAL)
    print()

def step(n, total, msg):
    p(f"  [{n}/{total}] {msg}", C.BOLD)

def ok(msg):
    p(f"        ✅ {msg}", C.GREEN)

def warn(msg):
    p(f"        ⚠️  {msg}", C.YELLOW)

def err(msg):
    p(f"        ❌ {msg}", C.RED)

def info(msg):
    p(f"        ℹ  {msg}", C.DIM)

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT      = Path(__file__).parent.resolve()
BACKEND   = ROOT / "backend"
FRONTEND  = ROOT / "frontend"
VENV      = BACKEND / "venv"
IS_WIN    = platform.system() == "Windows"
PY_VENV   = VENV / ("Scripts/python.exe" if IS_WIN else "bin/python")
PIP_VENV  = VENV / ("Scripts/pip.exe"    if IS_WIN else "bin/pip")
UV_VENV   = VENV / ("Scripts/uvicorn.exe" if IS_WIN else "bin/uvicorn")

BACKEND_URL  = "http://localhost:8000"
FRONTEND_URL = "http://localhost:3000"

# ── Helpers ───────────────────────────────────────────────────────────────────
def run(cmd, cwd=None, capture=True):
    result = subprocess.run(
        cmd, cwd=cwd,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
        text=True
    )
    return result

def check_tool(name):
    return shutil.which(name) is not None

def spinner(msg, done_event):
    chars = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
    i = 0
    while not done_event.is_set():
        print(f"\r        {chars[i % len(chars)]}  {msg}", end="", flush=True)
        time.sleep(0.1)
        i += 1
    print(f"\r        ✅ {msg} — done!          ")

# ── Checks ────────────────────────────────────────────────────────────────────
def check_prerequisites():
    step(1, 6, "Checking prerequisites...")
    issues = []

    # Python version
    major, minor = sys.version_info[:2]
    if major < 3 or (major == 3 and minor < 10):
        issues.append(f"Python 3.10+ required (you have {major}.{minor})")
    else:
        ok(f"Python {major}.{minor} detected")

    # Node
    if check_tool("node"):
        node_ver = run(["node", "--version"]).stdout.strip()
        ok(f"Node.js {node_ver} detected")
    else:
        issues.append("Node.js not found — install from https://nodejs.org")

    # npm
    if check_tool("npm"):
        ok("npm detected")
    else:
        issues.append("npm not found")

    if issues:
        print()
        err("Missing requirements:")
        for i in issues:
            p(f"          • {i}", C.RED)
        print()
        sys.exit(1)

# ── Backend setup ─────────────────────────────────────────────────────────────
def setup_backend():
    step(2, 6, "Setting up Python backend...")

    # Create venv if missing
    if not VENV.exists():
        info("Creating virtual environment...")
        done = threading.Event()
        t = threading.Thread(target=spinner, args=("Creating venv", done))
        t.start()
        run([sys.executable, "-m", "venv", str(VENV)])
        done.set(); t.join()
    else:
        ok("Virtual environment exists")

    # Install dependencies
    reqs = BACKEND / "requirements.txt"
    info("Installing Python packages (first run may take ~2 min)...")
    done = threading.Event()
    t = threading.Thread(target=spinner, args=("Installing packages", done))
    t.start()
    result = run([str(PIP_VENV), "install", "-r", str(reqs), "-q"])
    done.set(); t.join()

    if result.returncode != 0:
        err("pip install failed:")
        print(result.stderr[-500:])
        sys.exit(1)
    ok("All Python packages installed")

    # Copy .env if missing
    env_file   = BACKEND / ".env"
    env_example = BACKEND / ".env.example"
    if not env_file.exists() and env_example.exists():
        shutil.copy(env_example, env_file)
        ok(".env created from .env.example")

# ── Frontend setup ────────────────────────────────────────────────────────────
def setup_frontend():
    step(3, 6, "Setting up React frontend...")

    nm = FRONTEND / "node_modules"
    if not nm.exists():
        info("Installing npm packages (first run may take ~2 min)...")
        done = threading.Event()
        t = threading.Thread(target=spinner, args=("npm install", done))
        t.start()
        npm_cmd = "npm.cmd" if IS_WIN else "npm"
        result = run([npm_cmd, "install", "--legacy-peer-deps"], cwd=str(FRONTEND))
        done.set(); t.join()
        if result.returncode != 0:
            err("npm install failed")
            print(result.stderr[-500:])
            sys.exit(1)
    else:
        ok("node_modules already installed")

# ── Start services ────────────────────────────────────────────────────────────
procs = []

def start_backend():
    step(4, 6, "Starting FastAPI backend on :8000 ...")
    env = os.environ.copy()
    env_file = BACKEND / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, _, v = line.partition("=")
                if v.strip():
                    env[k.strip()] = v.strip()

    proc = subprocess.Popen(
        [str(PY_VENV), "-m", "uvicorn", "main:app",
         "--reload", "--port", "8000", "--host", "0.0.0.0"],
        cwd=str(BACKEND),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    procs.append(proc)

    # Wait until backend is up
    import urllib.request, urllib.error
    for _ in range(40):
        time.sleep(0.75)
        try:
            urllib.request.urlopen(f"{BACKEND_URL}/health", timeout=2)
            ok(f"Backend running at {BACKEND_URL}")
            ok(f"API docs at       {BACKEND_URL}/docs")
            return proc
        except Exception:
            pass
    warn("Backend may still be starting — check logs if frontend shows errors")
    return proc

def start_frontend():
    step(5, 6, "Starting React frontend on :3000 ...")
    env = os.environ.copy()
    env["BROWSER"] = "none"  # prevent auto-open (we control it)
    env["PORT"] = "3000"

    npm_cmd = "npm.cmd" if IS_WIN else "npm"
    proc = subprocess.Popen(
        [npm_cmd, "start"],
        cwd=str(FRONTEND),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    procs.append(proc)

    # Wait until React dev server is ready
    import urllib.request, urllib.error
    for _ in range(60):
        time.sleep(1)
        try:
            urllib.request.urlopen(FRONTEND_URL, timeout=2)
            ok(f"Frontend running at {FRONTEND_URL}")
            return proc
        except Exception:
            pass
    warn("Frontend may still be compiling — it usually takes 30-60s on first run")
    return proc

def open_browser():
    step(6, 6, "Opening ClaimSense AI in your browser...")
    time.sleep(2)
    webbrowser.open(FRONTEND_URL)
    ok(f"Opened {FRONTEND_URL}")

def print_summary():
    print()
    p("═" * 64, C.TEAL)
    p("  🚀  ClaimSense AI is LIVE!", C.BOLD + C.GREEN)
    p("═" * 64, C.TEAL)
    print()
    p(f"  🏠  Claimant Portal   →  {FRONTEND_URL}",           C.TEAL)
    p(f"  📊  Adjuster Dashboard →  {FRONTEND_URL}/dashboard", C.TEAL)
    p(f"  🔍  Track Claim        →  {FRONTEND_URL}/track",     C.TEAL)
    p(f"  📖  API Docs           →  {BACKEND_URL}/docs",       C.DIM)
    print()
    p("  Press  Ctrl+C  to stop all services", C.YELLOW)
    p("═" * 64, C.TEAL)
    print()

def tail_logs(proc, label):
    """Stream process output to terminal."""
    try:
        for line in proc.stdout:
            line = line.rstrip()
            if line:
                p(f"  [{label}] {line}", C.DIM)
    except Exception:
        pass

def cleanup():
    print()
    p("\n  Shutting down ClaimSense AI...", C.YELLOW)
    for proc in procs:
        try:
            proc.terminate()
        except Exception:
            pass
    p("  Goodbye! 👋\n", C.TEAL)

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    banner()

    try:
        check_prerequisites()
        setup_backend()
        setup_frontend()

        backend_proc  = start_backend()
        frontend_proc = start_frontend()

        print_summary()
        open_browser()

        # Stream logs from both processes
        bt = threading.Thread(target=tail_logs, args=(backend_proc,  "API"), daemon=True)
        ft = threading.Thread(target=tail_logs, args=(frontend_proc, "UI"),  daemon=True)
        bt.start(); ft.start()

        # Keep alive until Ctrl+C
        while True:
            if backend_proc.poll() is not None:
                err("Backend process died unexpectedly")
                break
            if frontend_proc.poll() is not None:
                err("Frontend process died unexpectedly")
                break
            time.sleep(1)

    except KeyboardInterrupt:
        pass
    finally:
        cleanup()

if __name__ == "__main__":
    main()
