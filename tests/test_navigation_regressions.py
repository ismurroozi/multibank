import re
from urllib.parse import urljoin, urlparse

import pytest
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError

from pages.home_page import HomePage


def test_invalid_homepage_route_is_handled(page: Page) -> None:
    invalid_url = f"{HomePage.URL}/__automation_route_that_does_not_exist__"
    response = page.goto(invalid_url)

    assert response is not None, "Invalid route navigation returned no HTTP response"
    if response.status != 404:
        not_found_message = page.get_by_text(
            re.compile(r"\b(?:404|not found|page doesn't exist)\b", re.IGNORECASE)
        ).first
        not_found_message.wait_for(
            state="visible",
            timeout=5_000,
        )


def test_homepage_navigation_links_do_not_return_missing_or_server_errors(
    page: Page,
) -> None:
    home_page = HomePage(page)
    response = home_page.open()

    assert response is not None, "Homepage navigation returned no HTTP response"
    assert response.ok, f"Homepage returned HTTP {response.status}"

    navigation_links = home_page.header.get_by_role("link").all()
    link_targets: dict[str, str] = {}
    for link in navigation_links:
        href = link.get_attribute("href")
        label = link.inner_text().strip() or link.get_attribute("aria-label") or href
        assert href, f"Navigation link {label!r} has no href"

        target_url = urljoin(page.url, href)
        if urlparse(target_url).scheme in {"http", "https"}:
            link_targets.setdefault(target_url, label or target_url)

    failures: list[str] = []
    link_page = page.context.new_page()
    for target_url, label in link_targets.items():
        target_response = link_page.goto(
            target_url,
            wait_until="domcontentloaded",
            timeout=20_000,
        )
        if target_response is None:
            failures.append(f"{label}: {target_url} returned no HTTP response")
        elif target_response.status in {404, 410} or target_response.status >= 500:
            failures.append(
                f"{label}: {target_url} returned HTTP {target_response.status}"
            )

    assert not failures, (
        "Broken navigation links detected:\n" + "\n".join(failures)
    )


def test_homepage_has_no_horizontal_overflow_at_mobile_breakpoint(
    page: Page,
) -> None:
    page.set_viewport_size({"width": 375, "height": 812})
    home_page = HomePage(page)
    response = home_page.open()

    assert response is not None, "Homepage navigation returned no HTTP response"
    assert response.ok, f"Homepage returned HTTP {response.status}"

    home_page.hero_heading.wait_for(state="visible")
    assert home_page.open_menu_button.is_visible(), (
        "Mobile menu button is not visible at 375px"
    )
    dimensions = page.evaluate(
        """() => ({
            viewportWidth: document.documentElement.clientWidth,
            contentWidth: document.documentElement.scrollWidth
        })"""
    )
    assert dimensions["contentWidth"] <= dimensions["viewportWidth"], (
        f"Homepage overflows horizontally at 375px: {dimensions}"
    )


def test_missing_homepage_content_surfaces_a_loading_timeout(page: Page) -> None:
    page.set_content("<html><body><main></main></body></html>")
    home_page = HomePage(page)

    with pytest.raises(PlaywrightTimeoutError):
        home_page.hero_heading.wait_for(state="visible", timeout=500)
