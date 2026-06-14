"""Deploy + ship receipt tests."""

from pathlib import Path

from loopy.integrations.deploy import DeployResult, deploy_project
from loopy.ship_receipt import build_ship_receipt


def test_deploy_demo_vercel(tmp_path: Path):
    (tmp_path / "package.json").write_text('{"name":"demo"}')
    result = deploy_project(tmp_path, demo=True)
    assert result.success
    assert result.url.startswith("https://")
    assert result.provider == "vercel"


def test_deploy_disabled(tmp_path: Path):
    result = deploy_project(tmp_path, target="none")
    assert not result.success


def test_build_ship_receipt():
    receipt = build_ship_receipt(
        idea="CLI tool",
        product_name="SyncCLI",
        tagline="Sync everything",
        turns=5,
        build_complete=True,
        tracking={"github_url": "https://github.com/u/r", "linear_project_url": "https://linear.app/p"},
        completion={"pr_url": "https://github.com/u/r/pull/1", "final_gmail": {"success": True}},
        deploy=DeployResult(True, "https://sync.vercel.app", "vercel", "ok"),
        memory={"kv_savings_pct": 65, "mem0_recalled": 3},
        agents=["codex", "claude"],
    )
    assert receipt["live_url"] == "https://sync.vercel.app"
    assert receipt["gmail_sent"] is True
    assert receipt["agents"] == ["codex", "claude"]
