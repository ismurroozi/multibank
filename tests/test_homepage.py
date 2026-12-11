from playwright.sync_api import Page

from pages.home_page import HomePage


def test_homepage_components(page: Page) -> None:
    page.set_viewport_size({"width": 1512, "height": 982})
    home_page = HomePage(page)

    response = home_page.open()
    assert response is not None, "Homepage navigation returned no HTTP response"
    assert response.ok, f"Homepage returned HTTP {response.status}"

    components = {
        "header": home_page.header,
        "home link": home_page.home_link,
        "Explore link": home_page.explore_link,
        "Features link": home_page.features_link,
        "OTC Desk link": home_page.otc_desk_link,
        "Company link": home_page.company_link,
        "Support link": home_page.support_link,
        "Blog link": home_page.blog_link,
        "Sign in link": home_page.sign_in_link,
        "Sign up link": home_page.sign_up_link,
        "hero heading": home_page.hero_heading,
        "hero description": home_page.hero_description,
        "Download the app link": home_page.download_app_link,
        "Open an account link": home_page.open_account_link,
    }

    for name, component in components.items():
        component.wait_for(state="visible")
        assert component.is_visible(), f"{name} is not visible"


def test_homepage_mobile_menu(page: Page) -> None:
    page.set_viewport_size({"width": 390, "height": 844})
    home_page = HomePage(page)

    response = home_page.open()
    assert response is not None, "Homepage navigation returned no HTTP response"
    assert response.ok, f"Homepage returned HTTP {response.status}"
    assert home_page.open_menu_button.is_visible(), "Mobile menu button is not visible"

    home_page.open_menu()

    home_page.mobile_menu.wait_for(state="visible")
    assert home_page.mobile_menu.is_visible(), "Mobile menu is not visible"
    assert home_page.mobile_navigation.is_visible(), "Mobile navigation is not visible"

    for name, component in {
        "Explore link": home_page.mobile_navigation.get_by_role(
            "link", name="Explore", exact=True
        ),
        "Features link": home_page.mobile_navigation.get_by_role(
            "link", name="Features", exact=True
        ),
        "Company link": home_page.mobile_navigation.get_by_role(
            "link", name="Company", exact=True
        ),
        "Support link": home_page.mobile_navigation.get_by_role(
            "link", name="Support", exact=True
        ),
        "Blog link": home_page.mobile_navigation.get_by_role(
            "link", name="Blog", exact=True
        ),
    }.items():
        component.wait_for(state="visible")
        assert component.is_visible(), f"{name} is not visible in the open menu"
