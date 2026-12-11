import re

import pytest
from playwright.sync_api import Locator, Page

from pages.login_page import LoginPage
from pages.register_page import RegisterPage

HOME_ROUTE = re.compile(
    r"^https://mb\.io/[a-z]{2}(?:-[A-Z]{2})?/?(?:\?.*)?$"
)


def _assert_visible_components(components: dict[str, Locator]) -> None:
    for name, component in components.items():
        component.wait_for(state="visible")
        assert component.is_visible(), f"{name} is not visible"


def _switch_to_french(
    page: Page, page_object: LoginPage | RegisterPage, french_url: str
) -> Locator:
    page.set_viewport_size({"width": 1920, "height": 1080})
    response = page_object.open()
    assert response is not None, "Page navigation returned no HTTP response"
    assert response.ok, f"Page returned HTTP {response.status}"

    page_object.language_selector.open()
    page_object.language_selector.select("Français")
    page.wait_for_url(french_url)

    email_input = page.locator('input[name="email"]:visible')
    email_input.wait_for(state="visible")
    return email_input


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
        (LoginPage, "click_logo", HOME_ROUTE),
        (LoginPage, "click_sign_up", "https://trade.mb.io/register**"),
        (RegisterPage, "click_logo", HOME_ROUTE),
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
    expected_url: str | re.Pattern[str],
) -> None:
    page.set_viewport_size({"width": 1920, "height": 1080})
    page_object = page_object_class(page)

    response = page_object.open()
    assert response is not None, "Page navigation returned no HTTP response"
    assert response.ok, f"Page returned HTTP {response.status}"

    getattr(page_object, action)()
    page.wait_for_url(expected_url, wait_until="commit")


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


@pytest.mark.parametrize(
    ("page_object_class", "french_url", "expected_action_text"),
    [
        (LoginPage, "https://trade.mb.io/fr/login?next=%2F", "S'inscrire"),
        (RegisterPage, "https://trade.mb.io/fr/register", "Se connecter"),
    ],
    ids=["login-header-action", "register-header-action"],
)
def test_french_auth_pages_keep_header_account_action(
    page: Page,
    page_object_class: type[LoginPage] | type[RegisterPage],
    french_url: str,
    expected_action_text: str,
) -> None:
    page_object = page_object_class(page)
    _switch_to_french(page, page_object, french_url)

    header_action = page.get_by_role("banner").get_by_role(
        "button", name=expected_action_text, exact=True
    )
    assert header_action.is_visible(), (
        f"Header account action {expected_action_text!r} is missing "
        "after switching to French"
    )


@pytest.mark.parametrize(
    ("page_object_class", "french_url", "required_controls"),
    [
        (
            LoginPage,
            "https://trade.mb.io/fr/login?next=%2F",
            (
                ("password input", 'input[name="password"]:visible'),
                ("login submit button", 'form:visible button[type="submit"]:visible'),
                ("forgot password link", 'a[href="/fr/forgot-password"]:visible'),
                ("register link", 'a[href="/fr/register"]:visible'),
            ),
        ),
        (
            RegisterPage,
            "https://trade.mb.io/fr/register",
            (
                ("password input", 'input[name="password"]:visible'),
                ("age and privacy switch", '[role="switch"]:visible'),
                ("Next button", 'form:visible button[type="submit"]:visible'),
                ("login link", 'a[href="/fr/login"]:visible'),
            ),
        ),
    ],
    ids=["french-login-controls", "french-register-controls"],
)
def test_french_auth_pages_keep_form_components(
    page: Page,
    page_object_class: type[LoginPage] | type[RegisterPage],
    french_url: str,
    required_controls: tuple[tuple[str, str], ...],
) -> None:
    page_object = page_object_class(page)
    _switch_to_french(page, page_object, french_url)

    for name, selector in required_controls:
        control = page.locator(selector)
        assert control.count() > 0, f"{name} is missing after switching to French"
        assert control.first.is_visible(), (
            f"{name} is not visible after switching to French"
        )


@pytest.mark.parametrize(
    ("page_object_class", "french_url", "untranslated_text"),
    [
        (
            LoginPage,
            "https://trade.mb.io/fr/login?next=%2F",
            ("Email address", "Password", "Log in", "common."),
        ),
        (
            RegisterPage,
            "https://trade.mb.io/fr/register",
            (
                "Create account",
                "I certify that",
                "Privacy Policy",
                "common.",
            ),
        ),
    ],
    ids=["french-login-translations", "french-register-translations"],
)
def test_french_auth_pages_do_not_show_english_text(
    page: Page,
    page_object_class: type[LoginPage] | type[RegisterPage],
    french_url: str,
    untranslated_text: tuple[str, ...],
) -> None:
    page_object = page_object_class(page)
    email_input = _switch_to_french(page, page_object, french_url)
    form = page.locator("form:visible").filter(has=email_input).first
    form_text = form.inner_text()
    page_text = form_text

    if page_object_class is RegisterPage:
        page_text += "\n" + page.locator("h1:visible").first.inner_text()

    untranslated_found = [
        text for text in untranslated_text if text.casefold() in page_text.casefold()
    ]
    assert not untranslated_found, (
        f"French {page_object_class.__name__} still displays English or "
        f"untranslated text: {untranslated_found}"
    )
