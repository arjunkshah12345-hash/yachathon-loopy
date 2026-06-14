"""Platform features — templates, queue, webhooks, portfolio, git PR helpers."""

from pathlib import Path

from loopy.config import UserSecrets
from loopy.integrations.git_sync import workdir_diff
from loopy.store import create_project, enqueue_project, init_db, list_queue, portfolio_summary
from loopy.templates import apply_template, list_templates
from loopy.webhooks import sign_payload


def test_list_templates():
    t = list_templates()
    assert any(x["id"] == "cli" for x in t)


def test_apply_cli_template(tmp_path):
    wd = tmp_path / "p"
    hint = apply_template(wd, "cli", "sync tool")
    assert "CLI" in hint
    assert (wd / "app" / "main.py").exists()
    assert (wd / "api" / "index.py").exists()
    assert (wd / "vercel.json").exists()


def test_python_templates_are_vercel_ready(tmp_path):
    for template_id in ("python-api", "stripe-saas", "qdrant-rag", "motherduck-analytics"):
        wd = tmp_path / template_id
        apply_template(wd, template_id, "ship it")
        assert (wd / "api" / "index.py").exists()
        assert (wd / "vercel.json").exists()


def test_workdir_diff_empty(tmp_path):
    assert workdir_diff(tmp_path) == ""


def test_webhook_sign():
    sig = sign_payload("secret", b'{"a":1}')
    assert len(sig) == 64


def test_queue_and_portfolio(tmp_path, monkeypatch):
    monkeypatch.setattr("loopy.store.DB_PATH", tmp_path / "t.db")
    monkeypatch.setattr("loopy.store.CONFIG_DIR", tmp_path)
    init_db()
    p = create_project("Q", template_id="cli")
    qid = enqueue_project(p.id, "seed idea")
    assert qid
    assert len(list_queue()) == 1
    pf = portfolio_summary()
    assert pf and pf[0]["name"] == "Q"


def test_templates_api():
    from fastapi.testclient import TestClient

    from loopy.server import app

    client = TestClient(app)
    r = client.get("/api/templates")
    assert r.status_code == 200
    assert len(r.json()) >= 3


def test_portfolio_api():
    from fastapi.testclient import TestClient

    from loopy.server import app

    client = TestClient(app)
    assert client.get("/api/portfolio").status_code == 200
