import pytest
from playwright.sync_api import Locator, Page

from pages.login_page import LoginPage
from pages.register_page import RegisterPage


def _assert_visible_components(components: dict[str, Locator]) -> None:
    for name, component in components.items():
        component.wait_for(state="visible")
        assert component.is_visible(), f"{name} is not visible"


def test_login_page_components(page: Page) -> None:
    page.set_viewport_size({"width": 1920, "height": 1080})
    login_page = LoginPage(page)

    response = login_page.open()
    assert response is not None, "Login navigation returned no HTTP response"
    assert response.ok, f"Login page returned HTTP {response.status}"

    components = {
        "logo link": login_page.logo_link,
        "Sign up button": login_page.sign_up_button,
        "language selector button": login_page.language_selector_button,
        "email input": login_page.email_input,
        "password input": login_page.password_input,
        "submit button": login_page.submit_button,
    }

    _assert_visible_components(components)


def test_register_page_components(page: Page) -> None:
    page.set_viewport_size({"width": 1512, "height": 982})
    register_page = RegisterPage(page)

    response = register_page.open()
    assert response is not None, "Registration navigation returned no HTTP response"
    assert response.ok, f"Register page returned HTTP {response.status}"

    components = {
        "logo link": register_page.logo_link,
        "Log In button": register_page.login_button,
        "language selector button": register_page.language_selector_button,
        "email input": register_page.email_input,
        "password input": register_page.password_input,
        "age and privacy switch": register_page.age_and_privacy_switch,
        "Privacy policy link": register_page.privacy_policy_link,
        "Next button": register_page.next_button,
        "form Log In link": register_page.login_link,
    }

    _assert_visible_components(components)


@pytest.mark.parametrize(
    "page_object_class",
    [LoginPage, RegisterPage],
    ids=["login", "register"],
)
def test_language_selector_options(
    page: Page, page_object_class: type[LoginPage] | type[RegisterPage]
) -> None:
    page.set_viewport_size({"width": 1920, "height": 1080})
    page_object = page_object_class(page)

    response = page_object.open()
    assert response is not None, "Page navigation returned no HTTP response"
    assert response.ok, f"Page returned HTTP {response.status}"

    page_object.language_selector.open()

    for language, option in page_object.language_selector.options.items():
        option.wait_for(state="visible")
        assert option.is_visible(), f"{language} language option is not visible"


@pytest.mark.parametrize(
    ("page_object_class", "action", "expected_url"),
    [
        (LoginPage, "click_logo", "https://mb.io/en-AE**"),
        (LoginPage, "click_sign_up", "https://trade.mb.io/register**"),
        (RegisterPage, "click_logo", "https://mb.io/en-AE**"),
        (RegisterPage, "click_login", "https://trade.mb.io/login**"),
    ],
    ids=[
        "login-logo-to-home",
        "login-sign-up-to-register",
        "register-logo-to-home",
        "register-login-to-login",
    ],
)
def test_auth_page_header_redirects(
    page: Page,
    page_object_class: type[LoginPage] | type[RegisterPage],
    action: str,
    expected_url: str,
) -> None:
    page.set_viewport_size({"width": 1920, "height": 1080})
    page_object = page_object_class(page)

    response = page_object.open()
    assert response is not None, "Page navigation returned no HTTP response"
    assert response.ok, f"Page returned HTTP {response.status}"

    getattr(page_object, action)()
    page.wait_for_url(expected_url)


@pytest.mark.parametrize(
    ("page_object_class", "expected_url"),
    [
        (LoginPage, "https://trade.mb.io/fr/login?next=%2F"),
        (RegisterPage, "https://trade.mb.io/fr/register"),
    ],
    ids=["login-language-to-french", "register-language-to-french"],
)
def test_auth_page_language_redirect(
    page: Page,
    page_object_class: type[LoginPage] | type[RegisterPage],
    expected_url: str,
) -> None:
    page.set_viewport_size({"width": 1920, "height": 1080})
    page_object = page_object_class(page)

    response = page_object.open()
    assert response is not None, "Page navigation returned no HTTP response"
    assert response.ok, f"Page returned HTTP {response.status}"

    page_object.language_selector.open()
    page_object.language_selector.select("Français")
    page.wait_for_url(expected_url)
