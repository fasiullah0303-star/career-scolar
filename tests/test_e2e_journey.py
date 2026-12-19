"""A student's whole journey in a real browser (tests/e2e/journey.js): search, nationality filter, profile, results, save, Scholar Manager,
shared profile, upload, reminder, export and import. Uses the same throwaway server as the other browser tests; skipped without Node/Playwright."""
import json
import subprocess
import sys
import time
import urllib.request

import pytest

from tests.test_e2e_browser import HERE, ROOT, _free_port, _node_path


@pytest.mark.e2e
def test_student_journey_in_a_real_browser():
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
        run = subprocess.run([node, str(HERE / "journey.js"), f"http://127.0.0.1:{port}"], capture_output=True, text=True, env=env, timeout=300)
        assert run.returncode == 0, "journey failed:\n" + run.stdout[-3000:] + run.stderr[-1500:]
        assert json.loads(run.stdout)["failed"] == 0
    finally:
        server.terminate()
        try:
            server.wait(10)
        except subprocess.TimeoutExpired:
            server.kill()
