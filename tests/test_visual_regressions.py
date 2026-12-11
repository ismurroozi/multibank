import pytest
from playwright.sync_api import Page

from pages.home_page import HomePage


@pytest.mark.parametrize(
    ("width", "height", "mobile_navigation"),
    [
        (375, 812, True),
        (1440, 900, False),
    ],
    ids=["mobile-375px", "desktop-1440px"],
)
def test_homepage_layout_fits_viewport(
    page: Page,
    width: int,
    height: int,
    mobile_navigation: bool,
) -> None:
    page.set_viewport_size({"width": width, "height": height})
    home_page = HomePage(page)

    response = home_page.open()
    assert response is not None, "Homepage navigation returned no HTTP response"
    assert response.ok, f"Homepage returned HTTP {response.status}"

    home_page.hero_heading.wait_for(state="visible")
    assert home_page.header.is_visible(), "Homepage header is not visible"

    if mobile_navigation:
        assert home_page.open_menu_button.is_visible(), (
            f"Mobile menu is not visible at {width}px"
        )
    else:
        assert home_page.explore_link.is_visible(), (
            f"Desktop navigation is not visible at {width}px"
        )

    for name, component in (
        ("hero heading", home_page.hero_heading),
        ("hero description", home_page.hero_description),
    ):
        bounds = component.bounding_box()
        assert bounds is not None, f"{name} has no rendered bounds"
        assert bounds["x"] >= 0 and bounds["x"] + bounds["width"] <= width, (
            f"{name} extends outside the {width}px viewport: {bounds}"
        )

    dimensions = page.evaluate(
        """() => ({
            viewportWidth: document.documentElement.clientWidth,
            contentWidth: document.documentElement.scrollWidth
        })"""
    )
    assert dimensions["contentWidth"] <= dimensions["viewportWidth"], (
        f"Homepage overflows horizontally at {width}px: {dimensions}"
    )
