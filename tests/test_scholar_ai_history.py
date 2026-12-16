"""BUG-1: the 2000-character rule applies to the student's latest message only; history is managed, never refused."""
from tests.test_scholar_ai import app, chat, client, fake, tok, user  # noqa: F401  (fixtures)

LONG = "word " * 700          # 3500 characters: a long AI reply


def conv(*texts):
    return [{"role": "user" if i % 2 == 0 else "assistant", "content": t} for i, t in enumerate(texts)]


def sent(fake):
    return fake.calls[-1][0][1:]


def test_second_message_after_a_long_ai_reply(client, fake):
    r = chat(client, {"messages": conv("Hello", LONG, "And the deadline?")})
    assert r.status_code == 200 and r.get_json()["reply"]
    assert sent(fake)[-1]["content"] == "And the deadline?"


def test_third_and_fourth_followups(client, fake):
    m = conv("q1", LONG, "q2", LONG, "q3")
    assert chat(client, {"messages": m}).status_code == 200
    m += [{"role": "assistant", "content": LONG}, {"role": "user", "content": "q4"}]
    assert chat(client, {"messages": m}).status_code == 200
    roles = [x["role"] for x in sent(fake)]
    assert roles[0] == "user" and roles[-1] == "user"


def test_multiple_long_replies_trim_oldest_whole_messages(client, fake):
    m = conv(*(["short question", LONG] * 5 + ["last question"]))
    assert chat(client, {"messages": m}).status_code == 200
    s = sent(fake)
    assert s[-1]["content"] == "last question" and s[0]["role"] == "user"
    assert sum(len(x["content"]) for x in s) <= 12000
    assert all(x["role"] != y["role"] for x, y in zip(s, s[1:])), "roles alternate"
    assert not any(x["content"].endswith(" ...") for x in s[:-1] if len(x["content"]) < 4000), "short messages are never cut"


def test_old_user_message_over_the_limit_is_history_not_an_error(client, fake):
    assert chat(client, {"messages": conv("x" * 2500, "ok", "next")}).status_code == 200


def test_latest_message_over_the_limit_is_refused_with_a_clear_message(client, fake):
    r = chat(client, {"messages": conv("hi", LONG, "y" * 2001)})
    assert r.status_code == 400 and "2000" in r.get_json()["error"] and not fake.calls
    assert chat(client, {"messages": conv("hi", LONG, "y" * 2000)}).status_code == 200


def test_absurd_history_message_is_clipped_not_forwarded_whole(client, fake):
    assert chat(client, {"messages": conv("hi", "z " * 50000, "next")}).status_code == 200
    assert max(len(x["content"]) for x in sent(fake)) <= 6100


def test_malformed_history_never_reaches_the_provider(client, fake):
    for bad in ([{"role": "system", "content": "x"}, {"role": "user", "content": "q"}],
                [{"role": "user", "content": 5}], ["text"], [{"role": "user"}]):
        assert chat(client, {"messages": bad}).status_code == 400
    assert not fake.calls
    # blank entries are dropped, the order is kept
    r = chat(client, {"messages": [{"role": "assistant", "content": "  "}, {"role": "user", "content": "q"}]})
    assert r.status_code == 200 and sent(fake) == [{"role": "user", "content": "q"}]


def test_retry_after_failure_does_not_duplicate(client, fake):
    # the page drops the failed answer and sends the same question again: one student message, no duplicate
    m = conv("Hello", LONG, "Tell me more")
    chat(client, {"messages": m}); chat(client, {"messages": m})
    s = sent(fake)
    assert [x["content"] for x in s].count("Tell me more") == 1
    # two student messages in a row (an earlier answer failed and was not retried) are merged into one turn
    chat(client, {"messages": conv("Hello", LONG, "first try") + [{"role": "user", "content": "second try"}]})
    s = sent(fake)
    assert [x["role"] for x in s] == ["user", "assistant", "user"] and "first try" in s[-1]["content"] and "second try" in s[-1]["content"]


def test_new_chat_sends_nothing_from_the_old_one(client, fake):
    chat(client, {"messages": conv("old", LONG, "old2")})
    chat(client, user("brand new question"))
    assert [x["content"] for x in sent(fake)] == ["brand new question"]
