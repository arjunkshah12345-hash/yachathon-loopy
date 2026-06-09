"""Basic tests for Circular."""

from circular.memory import compress_for_turn
from circular.store import create_project, init_db, list_projects
from circular.agents.runner import available_agents


def test_compress_for_turn():
    blocks = ["## Tavily\nAI agents need memory.", "## GitHub\nPR #1 open"]
    text, mem = compress_for_turn(blocks, "What to ship?", budget_ratio=0.35)
    assert mem.original_tokens > 0
    assert mem.kept_tokens > 0
    assert text


def test_store_project(tmp_path, monkeypatch):
    monkeypatch.setattr("circular.store.DB_PATH", tmp_path / "t.db")
    monkeypatch.setattr("circular.store.CONFIG_DIR", tmp_path)
    init_db()
    p = create_project("Test", idea="CLI tool", agent="codex")
    assert p.id
    assert list_projects()


def test_product_brand_slug():
    from circular.nebius_client import ProductBrand, _fallback_slug

    b = ProductBrand.from_idea("CLI that connects to the Circular frontend dashboard")
    assert len(b.repo_slug) <= 18
    assert _fallback_slug("My Cool App!!", 18) == "my-cool-app"


def test_parse_pytest_failures():
    from circular.review.qa import _parse_pytest_failures

    out = "FAILED tests/test_api.py::test_x - AssertionError: boom\n1 failed, 2 passed"
    fails = _parse_pytest_failures(out)
    assert fails and "test_x" in fails[0].test_id


def test_collect_sync_files(tmp_path):
    from circular.integrations.project_tracker import ProjectTracker
    from circular.integrations.composio_ops import ComposioOps
    from circular.config import UserSecrets

    wd = tmp_path / "proj"
    (wd / "src").mkdir(parents=True)
    (wd / "src" / "main.py").write_text("print('hi')")
    (wd / ".venv" / "x").mkdir(parents=True)
    (wd / ".venv" / "x" / "y.py").write_text("skip")
    tracker = ProjectTracker(ComposioOps(UserSecrets(), demo=True), UserSecrets())
    files = tracker._collect_sync_files(wd)
    assert "src/main.py" in files
    assert not any(".venv" in f for f in files)


def test_delete_project(tmp_path, monkeypatch):
    from circular.store import delete_project, get_project

    monkeypatch.setattr("circular.store.DB_PATH", tmp_path / "t.db")
    monkeypatch.setattr("circular.store.CONFIG_DIR", tmp_path)
    init_db()
    p = create_project("Gone", idea="x", agent="cursor")
    assert delete_project(p.id)
    assert get_project(p.id) is None


def test_delete_project_api():
    from fastapi.testclient import TestClient

    from circular.server import app

    client = TestClient(app)
    created = client.post("/api/projects", json={"name": "Del", "agent": "cursor"}).json()
    r = client.post(f"/api/projects/{created['id']}/delete")
    assert r.status_code == 200
    assert client.get(f"/api/projects/{created['id']}").status_code == 404


def test_available_agents():
    agents = available_agents()
    assert len(agents) == 4
    assert {a["id"] for a in agents} == {"codex", "claude", "opencode", "cursor"}


def test_parse_plan_steps():
    from circular.integrations.project_tracker import parse_plan_steps

    plan = "1. Scaffold app\n2. Add tests\n3. Ship"
    steps = parse_plan_steps(plan)
    assert len(steps) == 3
    assert "Scaffold" in steps[0]


def test_track_state_context():
    from circular.integrations.project_tracker import LinearIssueRef, TrackState

    s = TrackState(
        linear_project_url="https://linear.app/p/x",
        github_url="https://github.com/o/r",
        linear_issues=[LinearIssueRef(id="1", title="Step 1", state="done")],
    )
    block = s.to_context_block()
    assert "Linear" in block and "GitHub" in block


def test_firecrawl_via_composio_demo():
    from circular.config import UserSecrets
    from circular.integrations.composio_ops import ComposioOps
    from circular.research.firecrawl import FirecrawlResearch

    secrets = UserSecrets()
    ops = ComposioOps(secrets, demo=True)
    bundle = FirecrawlResearch(secrets, composio=ops, demo=True).scrape_urls(
        ["https://example.com/a", "https://example.com/b"]
    )
    assert len(bundle.pages) >= 1
    assert "Composio" in bundle.to_context_block()


def test_validate_live_run_missing_keys():
    from circular.config import UserSecrets
    from circular.validate import RunValidationError, validate_live_run

    secrets = UserSecrets()
    try:
        validate_live_run(secrets, "codex")
        assert False, "expected validation error"
    except RunValidationError as e:
        assert "Missing" in str(e)

