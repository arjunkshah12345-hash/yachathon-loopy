"""Marketing integration tests."""

from loopy.integrations import marketing as mkt


def test_build_launch_email_html_includes_links():
    html = mkt.build_launch_email_html(
        product_name="SyncCLI",
        tagline="Sync everything",
        idea="Add OAuth",
        deploy_url="https://sync.vercel.app",
        github_url="https://github.com/u/r",
    )
    assert "SyncCLI" in html
    assert "https://sync.vercel.app" in html


def test_build_launch_social_post():
    post = mkt.build_launch_social_post(
        product_name="SyncCLI",
        tagline="Sync everything",
        idea="Add OAuth",
        deploy_url="https://sync.vercel.app",
    )
    assert "SyncCLI" in post
    assert "https://sync.vercel.app" in post


def test_parse_platforms():
    assert mkt._parse_platforms("twitter, linkedin, x") == ["twitter", "linkedin"]
    assert mkt._parse_platforms("all") == ["all"]


def test_launch_marketing_demo():
    result = mkt.launch_marketing(demo=True, social_post="hello")
    assert result.success
    assert "social" in result.channels


def test_launch_marketing_requires_config():
    result = mkt.launch_marketing(social_post="hello")
    assert not result.success
    assert "not configured" in result.message.lower()


def test_post_ayrshare_mock(monkeypatch):
    class Resp:
        status_code = 200

        def json(self):
            return {
                "status": "success",
                "id": "abc123",
                "postIds": [
                    {"platform": "twitter", "postUrl": "https://x.com/h/status/1", "status": "success"}
                ],
            }

    class Client:
        def __init__(self, *a, **k):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def post(self, url, **kwargs):
            return Resp()

    monkeypatch.setattr(mkt.httpx, "Client", Client)
    result = mkt._post_ayrshare(
        api_key="test-key",
        post_text="Shipped!",
        platforms=["twitter"],
        media_urls=[],
    )
    assert result.success
    assert result.platforms == ["twitter"]
    assert result.post_urls[0].startswith("https://")
