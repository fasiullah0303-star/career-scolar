"""Real-browser tests (Playwright + Chromium) for the Matcher and Scholar AI: wizard, results, Load more, compare, dashboard,
Scholar AI chats and failures, mobile layout, overflow and CSP. They run against a throwaway server with a FAKE Groq provider
(tests/e2e/server.py), so nothing touches the internet or the real database. Skipped when Node or Playwright is not installed."""
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent / "e2e"


def _node_path():
    node = shutil.which("node")
    if not node:
        return None, "node is not installed"
    env = dict(os.environ)
    try:
        root = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        root = ""
    env["NODE_PATH"] = os.pathsep.join(filter(None, [env.get("NODE_PATH", ""), root, str(ROOT / "node_modules")]))
    probe = subprocess.run([node, "-e", "require('playwright')"], capture_output=True, env=env, timeout=30)
    return (node, env) if probe.returncode == 0 else (None, "the playwright package is not installed")


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.mark.e2e
def test_matcher_and_scholar_ai_in_a_real_browser():
    node, env = _node_path()
    if node is None:
        pytest.skip(env)
    port = _free_port()
    server = subprocess.Popen([sys.executable, str(HERE / "server.py"), str(port)], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        for _ in range(120):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/scholarship-matcher", timeout=1)
                break
            except OSError:
                if server.poll() is not None:
                    pytest.fail("test server exited: " + server.stdout.read().decode()[-2000:])
                time.sleep(0.5)
        else:
            pytest.fail("test server did not start")
        run = subprocess.run([node, str(HERE / "run.js"), f"http://127.0.0.1:{port}"], capture_output=True, text=True, env=env, timeout=600)
        report = run.stdout.strip()
        assert run.returncode == 0, "browser checks failed:\n" + report[-4000:] + run.stderr[-1500:]
        assert json.loads(report)["failed"] == 0
    finally:
        server.terminate()
        try:
            server.wait(10)
        except subprocess.TimeoutExpired:
            server.kill()
