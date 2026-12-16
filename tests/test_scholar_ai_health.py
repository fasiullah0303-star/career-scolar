"""Health-based provider routing: a provider that keeps failing slowly rests longer each time, one single request checks whether it is
back, everyone else is served by the other provider at once. No per-conversation memory, no parallel requests, no repeated retries."""
import socket
import threading
import time

import pytest

from app.db import connect
from app.scholar_ai import breaker, orchestrator
from app.utils import iso_utc
from tests.test_scholar_ai_failover import GROQ_KEY, M1, Net, Resp, app, ask, client, clock, csrf, groq_429, http, net, rows, saved, tok, user, admin, chat, post_settings  # noqa: F401


def state(app):
    with app.app_context():
        return breaker.fails("groq"), breaker.blocked("groq")


def test_the_rest_doubles_for_every_failure_in_a_row_up_to_five_minutes(app, clock):
    waits = []
    with app.app_context():
        for _ in range(8):
            waits.append(breaker.escalate(10, "groq"))
            clock["t"] += waits[-1] + 1
        assert breaker.fails("groq") == 8
    assert waits == [10, 20, 40, 80, 160, 300, 300, 300]


def test_a_failure_of_a_request_already_running_when_the_rest_began_is_the_same_outage(app, clock):
    with app.app_context():
        assert breaker.escalate(10, "groq") == 10
        clock["t"] += 3
        assert breaker.escalate(10, "groq") == 7           # still resting: no extra failure counted, rest not longer
        assert breaker.fails("groq") == 1


def test_one_single_request_gets_the_check_slot(app, clock):
    with app.app_context():
        assert breaker.claim_probe("groq") is True                      # healthy: everyone may call
        assert breaker.claim_probe("groq") is True
        breaker.escalate(10, "groq")
        assert breaker.claim_probe("groq") is False                     # resting
        clock["t"] += 11
        assert breaker.claim_probe("groq") is True                      # the first one after the rest ...
        assert breaker.claim_probe("groq") is False                     # ... and nobody else
        assert breaker.probing("groq") > 0
        clock["t"] += breaker.PROBE_TTL + 1
        assert breaker.claim_probe("groq") is True                      # a crashed worker does not hold the slot forever


def test_the_check_slot_is_taken_once_even_by_requests_at_the_same_moment(app, clock):
    with app.app_context():
        breaker.escalate(10, "groq")
    clock["t"] += 11
    got, barrier = [], threading.Barrier(6)

    def worker():
        with app.app_context():
            barrier.wait()
            got.append(breaker.claim_probe("groq"))
    ts = [threading.Thread(target=worker) for _ in range(6)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert got.count(True) == 1 and got.count(False) == 5


def test_an_outage_costs_far_fewer_slow_attempts_than_a_fixed_ten_second_rest(client, net, app, clock):
    """A student asks every 5 simulated seconds for a minute and a half while the primary times out. Before: one 12 s wait every 10 s."""
    net.groq = lambda req, n: socket.timeout("slow")
    served = []
    for i in range(18):
        r = ask(client, f"Question number {i} about scholarships")
        served.append(r.status_code)
        clock["t"] += 5
    assert set(served) == {200}                                          # every student was answered by the backup
    old_style = 9                                                        # one probe per 10 s window over 90 s
    assert net.count("groq") <= 5 < old_style
    assert net.count("openrouter") >= 13
    fails, _ = state(app)
    assert fails >= 3


def test_a_successful_check_makes_the_primary_the_first_choice_again(client, net, app, clock):
    calls = {"down": True}
    net.groq = lambda req, n: socket.timeout("slow") if calls["down"] else Resp("Primary is back.", "groq-model")
    ask(client)
    assert state(app)[0] == 1
    calls["down"] = False
    clock["t"] += 12
    r = ask(client, "Second question please")
    assert "Primary is back" in r.get_json()["reply"]                    # the check request itself was answered by the primary
    assert state(app) == (0, None)
    r = ask(client, "Third question please")
    assert "Primary is back" in r.get_json()["reply"] and net.count("openrouter") == 1


def test_the_check_request_has_a_short_timeout_and_the_others_do_not_wait(client, net, app, clock, monkeypatch):
    seen = []

    def spy(req, timeout=None):
        seen.append(("groq" if "groq.com" in req.full_url else "or", timeout))
        return net(req, timeout)
    monkeypatch.setattr("urllib.request.urlopen", spy)
    net.groq = lambda req, n: socket.timeout("slow")
    ask(client)
    clock["t"] += 11
    ask(client, "Second question please")                                # this one is the check
    ask(client, "Third question please")                                 # during the rest nothing goes to the primary
    groq = [t for h, t in seen if h == "groq"]
    assert len(groq) == 2 and groq[1] <= orchestrator.PROBE_TIMEOUT


def test_a_rate_limit_does_not_count_as_a_slow_failure(client, net, app, clock):
    net.groq = lambda req, n: groq_429(req.full_url)
    ask(client)
    fails, blocked = state(app)
    assert fails == 0 and blocked and blocked[1] == "cooldown"


def test_without_a_backup_nothing_changes_every_request_still_reaches_the_primary(client, app, monkeypatch, clock):
    n = Net()
    monkeypatch.setenv("GROQ_API_KEY", GROQ_KEY)
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("OPENROUTER_MODELS", raising=False)
    monkeypatch.setattr("urllib.request.urlopen", n)
    from app.scholar_ai import groq_client as G
    monkeypatch.setattr(G.time, "sleep", lambda s: None)
    n.groq = lambda req, i: socket.timeout("slow")
    for i in range(3):
        ask(client, f"Question {i} about a scholarship")
        clock["t"] += 3
    assert state(app)[0] == 0 and n.count("groq") >= 3


def test_when_the_backup_is_resting_too_the_primary_is_still_tried(client, net, app, clock):
    net.groq = lambda req, n: socket.timeout("slow")
    ask(client)
    with app.app_context():
        breaker.open_for(600, provider="openrouter")                    # backup unavailable
    clock["t"] += 11
    with app.app_context():
        assert breaker.claim_probe("groq") is True                      # another request holds the check slot
    before = net.count("groq")
    r = ask(client, "Another question for you")
    assert net.count("groq") > before                                # with nobody else to ask, the primary keeps its own retries as before


def test_a_broken_health_table_never_becomes_an_error_for_the_student(client, net, app, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("db locked")
    monkeypatch.setattr(breaker, "claim_probe", boom)
    monkeypatch.setattr(breaker, "probing", boom)
    monkeypatch.setattr(breaker, "recovered", boom)
    r = ask(client)
    assert r.status_code == 200 and "primary" in r.get_json()["reply"]


def test_the_primary_timeout_follows_its_recent_answer_time(app):
    conn = connect(app.config["DATABASE"])

    def fill(ms, n):
        conn.execute("DELETE FROM ai_usage_log")
        for _ in range(n):
            conn.execute("INSERT INTO ai_usage_log (created_at, provider, model, status, latency_ms) VALUES (?, 'groq', 'm', 'ok', ?)", (iso_utc(), ms))
        conn.commit()
    with app.app_context():
        fill(400, 2)
        assert orchestrator.primary_timeout() == orchestrator.GROQ_ATTEMPT          # too few answers to judge
        fill(400, 8)
        assert orchestrator.primary_timeout() == orchestrator.FAST_MIN              # fast: shortened, never below the floor
        fill(2000, 8)
        assert orchestrator.primary_timeout() == 8
        fill(9000, 8)
        assert orchestrator.primary_timeout() == orchestrator.GROQ_ATTEMPT          # slow answers: the usual limit, never longer
    conn.close()


def test_only_the_primary_with_a_backup_is_ever_shortened_and_nothing_runs_in_parallel(client, net, app, clock):
    """One provider call at a time per question, and never the same provider twice for one question."""
    active, peak = [0], [0]
    lock = threading.Lock()

    def slow_fail(req, n):
        with lock:
            active[0] += 1
            peak[0] = max(peak[0], active[0])
        time.sleep(0.01)
        with lock:
            active[0] -= 1
        return socket.timeout("slow")
    net.groq = slow_fail
    ask(client)
    assert peak[0] == 1 and net.count("groq") == 1 and net.count("openrouter") == 1
