"""Platform features — templates, queue, webhooks, portfolio, git PR helpers."""

from pathlib import Path

from circular.config import UserSecrets
from circular.integrations.git_sync import workdir_diff
from circular.store import create_project, enqueue_project, init_db, list_queue, portfolio_summary
from circular.templates import apply_template, list_templates
from circular.webhooks import sign_payload


def test_list_templates():
    t = list_templates()
    assert any(x["id"] == "cli" for x in t)


def test_apply_cli_template(tmp_path):
    wd = tmp_path / "p"
    hint = apply_template(wd, "cli", "sync tool")
    assert "CLI" in hint
    assert (wd / "app" / "main.py").exists()


def test_workdir_diff_empty(tmp_path):
    assert workdir_diff(tmp_path) == ""


def test_webhook_sign():
    sig = sign_payload("secret", b'{"a":1}')
    assert len(sig) == 64


def test_queue_and_portfolio(tmp_path, monkeypatch):
    monkeypatch.setattr("circular.store.DB_PATH", tmp_path / "t.db")
    monkeypatch.setattr("circular.store.CONFIG_DIR", tmp_path)
    init_db()
    p = create_project("Q", template_id="cli")
    qid = enqueue_project(p.id, "seed idea")
    assert qid
    assert len(list_queue()) == 1
    pf = portfolio_summary()
    assert pf and pf[0]["name"] == "Q"


def test_templates_api():
    from fastapi.testclient import TestClient

    from circular.server import app

    client = TestClient(app)
    r = client.get("/api/templates")
    assert r.status_code == 200
    assert len(r.json()) >= 3


def test_portfolio_api():
    from fastapi.testclient import TestClient

    from circular.server import app

    client = TestClient(app)
    assert client.get("/api/portfolio").status_code == 200
