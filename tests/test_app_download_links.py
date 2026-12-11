from urllib.parse import unquote

import pytest
from playwright.sync_api import Page, Playwright

from pages.home_page import HomePage


IOS_USER_AGENT = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 "
    "Mobile/15E148 Safari/604.1"
)
ANDROID_USER_AGENT = (
    "Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
)


@pytest.mark.parametrize(
    ("user_agent", "expected_store_url"),
    [
        (IOS_USER_AGENT, "https://apps.apple.com/app/id1592119946"),
        (
            ANDROID_USER_AGENT,
            "https://play.google.com/store/apps/details?id=com.multibank.app",
        ),
    ],
    ids=["app-store", "google-play"],
)
def test_app_download_link_resolves_to_platform_store(
    page: Page,
    playwright: Playwright,
    user_agent: str,
    expected_store_url: str,
) -> None:
    home_page = HomePage(page)
    response = home_page.open()
    assert response is not None, "Homepage navigation returned no HTTP response"
    assert response.ok, f"Homepage returned HTTP {response.status}"

    link = home_page.download_app_link
    link.wait_for(state="visible")
    smart_link = link.get_attribute("href")
    assert smart_link == "https://mbio.go.link/6OW91"

    request_context = playwright.request.new_context(user_agent=user_agent)
    try:
        redirect = request_context.get(smart_link, max_redirects=0)
    finally:
        request_context.dispose()

    assert redirect.status == 302, (
        f"App download link returned HTTP {redirect.status}, expected a redirect"
    )
    destination = unquote(redirect.headers.get("location", ""))
    assert expected_store_url in destination, (
        f"App download link resolved to {destination!r}, "
        f"not {expected_store_url!r}"
    )
