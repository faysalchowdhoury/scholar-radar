import json
import logging
import smtplib

import pytest

from scholar_radar import mailer, watchlist
from scholar_radar.cli import main

BRIEF = """# Scholar Radar Daily Brief: 2026-11-26

> 3 new works

| A | B |
|---|---|
| x \\| y | [link](https://example.org) |

```latex
\\begin{align}
  x &= y \\\\
  z &< w
\\end{align}
```

```bibtex
@misc{a2026x,
  title = {{X}}
}
```
"""


class FakeSMTP:
    instances = []

    def __init__(self, host, port, context=None, timeout=None, fail=False):
        self.host, self.port, self.sent, self.log = host, port, [], []
        if fail:
            raise smtplib.SMTPConnectError(421, "nope")
        FakeSMTP.instances.append(self)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def ehlo(self):
        self.log.append("ehlo")

    def starttls(self, context=None):
        self.log.append("starttls")

    def login(self, u, p):
        self.log.append(("login", u, p))

    def sendmail(self, frm, to, msg):
        self.sent.append((frm, to, msg))


@pytest.fixture
def brief(tmp_path):
    p = tmp_path / "LATEST_BRIEF.md"
    p.write_text(BRIEF, encoding="utf-8")
    FakeSMTP.instances = []
    return p


def test_skip_without_secrets(brief, caplog):
    with caplog.at_level(logging.WARNING):
        assert mailer.send_brief(brief, smtp_ssl_cls=FakeSMTP, smtp_cls=FakeSMTP) is False
    assert "Email skipped" in caplog.text
    assert FakeSMTP.instances == []


def test_ssl_send_defaults_recipient(monkeypatch, brief):
    monkeypatch.setenv("GMAIL_USER", "bot@example.com")
    monkeypatch.setenv("GMAIL_APP_PASSWORD", "abcd efgh ijkl mnop")
    assert mailer.send_brief(brief, smtp_ssl_cls=FakeSMTP, smtp_cls=FakeSMTP) is True
    s = FakeSMTP.instances[0]
    assert (s.host, s.port) == ("smtp.gmail.com", 465)
    assert ("login", "bot@example.com", "abcdefghijklmnop") in s.log
    frm, to, raw = s.sent[0]
    assert to == ["bot@example.com"]
    assert "multipart/alternative" in raw and "text/plain" in raw and "text/html" in raw


def test_fallback_to_starttls(monkeypatch, brief):
    monkeypatch.setenv("GMAIL_USER", "bot@example.com")
    monkeypatch.setenv("GMAIL_APP_PASSWORD", "pw")
    monkeypatch.setenv("RECIPIENT_EMAIL", "a@example.com, b@example.com")

    def failing_ssl(*a, **k):
        return FakeSMTP(*a, fail=True, **k)

    assert mailer.send_brief(brief, smtp_ssl_cls=failing_ssl, smtp_cls=FakeSMTP) is True
    s = FakeSMTP.instances[0]
    assert s.port == 587 and "starttls" in s.log
    assert s.sent[0][1] == ["a@example.com", "b@example.com"]


def test_html_preserves_pre_blocks():
    html = mailer.markdown_to_html(BRIEF)
    assert "<pre" in html and "x &amp;= y \\\\\n  z &amp;&lt; w" in html
    assert "@misc{a2026x,\n  title = {{X}}\n}" in html
    assert "<table" in html and "x | y" in html and '<a href="https://example.org">link</a>' in html


def test_parse_issue_commands():
    body = "Please update:\n- add-org: Purdue University\nadd-topic: V2X misbehavior detection\nADD-TOPIC:  `LLM agents for grid ops` \nrandom: x"
    assert watchlist.parse_issue_commands(body) == [
        ("add-org", "Purdue University"), ("add-topic", "V2X misbehavior detection"), ("add-topic", "LLM agents for grid ops")]


def test_apply_commands_and_cli(tmp_path):
    changes = watchlist.apply_commands(tmp_path, [("add-org", "Purdue University"), ("add-topic", "V2X misbehavior detection"),
                                                  ("add-org", "MIT")])
    assert changes[0].startswith("+ org: Purdue University") and changes[2].startswith("= org already")
    orgs = json.loads((tmp_path / "watched_orgs.json").read_text(encoding="utf-8"))["organizations"]
    assert orgs[-1]["name"] == "Purdue University" and "purdue university" in orgs[-1]["matchers"]
    prof = json.loads((tmp_path / "researcher_profile.json").read_text(encoding="utf-8"))
    assert "V2X misbehavior detection" in prof["topics"]
    body = tmp_path / "body.md"
    body.write_text("remove-topic: V2X misbehavior detection", encoding="utf-8")
    assert main(["watchlist", "apply-issue", "--state-dir", str(tmp_path), "--body-file", str(body), "--no-resolve"]) == 0
    prof = json.loads((tmp_path / "researcher_profile.json").read_text(encoding="utf-8"))
    assert "V2X misbehavior detection" not in prof["topics"]


def test_resolve_institution_with_mocked_openalex():
    def get(url, **kw):
        assert "institutions" in url
        return json.dumps({"results": [{"id": "https://openalex.org/I219193219", "ror": "https://ror.org/02dqehb95",
                                        "display_name": "Purdue University West Lafayette"}]}).encode()
    e = watchlist.resolve_institution("Purdue University", get)
    assert e["openalex_id"] == "I219193219" and e["ror"] == "02dqehb95"


def test_default_watchlist_covers_required_orgs():
    names = {o["name"] for o in watchlist.DEFAULT_ORGS}
    for n in ["Google Research", "Google DeepMind", "Meta FAIR", "Microsoft Research", "Amazon Science", "Apple", "NVIDIA",
              "OpenAI", "Anthropic", "IBM Research", "MIT", "Stanford University", "Carnegie Mellon University", "UC Berkeley",
              "ETH Zurich", "University of Oxford", "University of Cambridge", "Georgia Tech", "UIUC", "University of Washington"]:
        assert n in names
    assert all(o["openalex_id"] and o["ror"] for o in watchlist.DEFAULT_ORGS)
    assert watchlist.match_orgs(["Dept. of EECS, Carnegie Mellon University"], watchlist.DEFAULT_ORGS) == ["Carnegie Mellon University"]
