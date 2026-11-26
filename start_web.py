"""
DeepAgent Web application launcher.

Starts services in dependency order:
1. MCP Server (skipped if port 8000 already in use)
2. FastAPI backend (port 8090)
3. Vue frontend (Vite)

OpenSandbox service is external (configured in agent/config.py) and is NOT
started here. Agent/sandbox initialization happens inside the backend lifespan.
"""

import os
import signal
import socket
import subprocess
import sys
import threading
import time
import urllib.request


PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(PROJECT_ROOT, "src")
FRONTEND_DIR = os.path.join(PROJECT_ROOT, "frontend")

MCP_HOST = "127.0.0.1"
MCP_PORT = 8000
BACKEND_HOST = "0.0.0.0"
BACKEND_PORT = 8090


def build_python_env():
    env = os.environ.copy()
    env["PYTHONPATH"] = SRC_DIR + os.pathsep + env.get("PYTHONPATH", "")
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    return env


def stream_process_output(proc, prefix):
    try:
        for line in proc.stdout:
            if line:
                try:
                    text = line.decode("utf-8", errors="replace").rstrip()
                except Exception:
                    text = line.decode("gbk", errors="replace").rstrip()
                print(f"[{prefix}] {text}")
    except Exception:
        pass


def start_process(name, args, cwd, env=None, shell=False):
    proc = subprocess.Popen(
        args,
        cwd=cwd,
        env=env,
        shell=shell,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        bufsize=1,
    )
    threading.Thread(
        target=stream_process_output,
        args=(proc, name),
        daemon=True,
    ).start()
    return proc


def port_in_use(host, port, timeout=1.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def run_mcp_server():
    print("[MCP] Starting MCP service...")
    return start_process(
        "MCP",
        [sys.executable, "-m", "mcp_server.server_main"],
        cwd=PROJECT_ROOT,
        env=build_python_env(),
    )


def check_mcp_ready(proc, max_wait=60):
    print("[System] Waiting for MCP server to be ready...")
    start_time = time.time()
    while time.time() - start_time < max_wait:
        if proc is not None and proc.poll() is not None:
            print(f"[ERROR] MCP process exited early with code {proc.returncode}")
            return False
        if port_in_use(MCP_HOST, MCP_PORT, timeout=2):
            print("[System] MCP server is ready!")
            return True
        time.sleep(1)
        print(f"[System] Waiting for MCP... ({int(time.time() - start_time)}s / {max_wait}s)")
    return False


def run_backend():
    print("[Backend] Starting FastAPI service...")
    print(f"[Backend] Using uvicorn at http://localhost:{BACKEND_PORT}")
    return start_process(
        "Backend",
        [
            sys.executable,
            "-m",
            "uvicorn",
            "api_view.web_main:app",
            "--host",
            BACKEND_HOST,
            "--port",
            str(BACKEND_PORT),
        ],
        cwd=PROJECT_ROOT,
        env=build_python_env(),
    )


def check_backend_ready(proc, max_wait=300):
    print("[System] Waiting for backend to be ready (first start builds sandbox/MCP tools)...")
    start_time = time.time()
    while time.time() - start_time < max_wait:
        if proc.poll() is not None:
            print(f"[ERROR] Backend process exited early with code {proc.returncode}")
            return False
        try:
            req = urllib.request.Request(f"http://localhost:{BACKEND_PORT}/health")
            with urllib.request.urlopen(req, timeout=5) as response:
                if response.status == 200 and b"healthy" in response.read():
                    print("[System] Backend is ready!")
                    return True
        except Exception:
            pass
        time.sleep(2)
        print(f"[System] Waiting for backend... ({int(time.time() - start_time)}s / {max_wait}s)")
    return False


def run_frontend():
    if not os.path.exists(os.path.join(FRONTEND_DIR, "node_modules")):
        print("[Frontend] Installing dependencies...")
        result = subprocess.run(
            "npm install",
            cwd=FRONTEND_DIR,
            shell=True,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print("[Frontend] Dependency installation failed:")
            print(result.stderr)
            return None
        print("[Frontend] Dependencies installed")

    print("[Frontend] Starting Vue dev server...")
    return start_process(
        "Frontend",
        "npm run dev",
        cwd=FRONTEND_DIR,
        shell=True,
    )


def stop_process(name, proc):
    if not proc:
        return
    print(f"[System] Stopping {name}...")
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except Exception:
        proc.kill()


def main():
    print("=" * 60)
    print("         DeepAgent Web Application Launcher")
    print("=" * 60)
    print()
    print("NOTE: Agent initialization takes 30-60 seconds")
    print("      Please wait patiently for the service to be ready")
    print()

    mcp_proc = None
    backend_proc = None
    frontend_proc = None

    def cleanup():
        print("\n\n[System] Stopping services...")
        stop_process("Frontend", frontend_proc)
        stop_process("Backend", backend_proc)
        stop_process("MCP", mcp_proc)
        print("[System] All services stopped")

    def signal_handler(sig, frame):
        cleanup()
        sys.exit(0)

    try:
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    except Exception:
        pass

    try:
        if port_in_use(MCP_HOST, MCP_PORT, timeout=2):
            print(f"[MCP] Port {MCP_PORT} already in use, reuse existing MCP server")
        else:
            mcp_proc = run_mcp_server()
            if not check_mcp_ready(mcp_proc, max_wait=60):
                print("[ERROR] MCP server failed to start within 60 seconds")
                cleanup()
                return

        backend_proc = run_backend()
        if not check_backend_ready(backend_proc, max_wait=300):
            print("[ERROR] Backend failed to start within 300 seconds")
            cleanup()
            return

        frontend_proc = run_frontend()

        print()
        print("=" * 60)
        print("  All services started successfully!")
        print("=" * 60)
        print()
        print(f"    - MCP Server: http://{MCP_HOST}:{MCP_PORT}/mcp")
        print(f"    - API docs:   http://localhost:{BACKEND_PORT}/docs")
        print("    - Frontend:   http://localhost:3000")
        print()
        print("  Press Ctrl+C to stop all services")
        print("=" * 60)

        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        cleanup()
    except Exception as e:
        print(f"[ERROR] An error occurred: {e}")
        cleanup()


if __name__ == "__main__":
    main()
