from playwright.sync_api import Page, Response

from pages.components.language_selector import LanguageSelector


class RegisterPage:
    URL = "https://trade.mb.io/register"

    def __init__(self, page: Page) -> None:
        self.page = page
        self.logo_link = page.get_by_role("link", name="Logo")
        self.login_button = page.get_by_role("button", name="Log In")
        self.language_selector = LanguageSelector(page)
        self.language_selector_button = self.language_selector.open_button
        self.email_input = page.locator('input[name="email"]')
        self.password_input = page.locator('input[name="password"]')
        self.age_and_privacy_switch = page.get_by_role("switch")
        self.privacy_policy_link = page.get_by_role("link", name="Privacy policy")
        self.next_button = page.get_by_role("button", name="Next")
        self.login_link = page.get_by_role("link", name="Log In")

    def open(self) -> Response | None:
        response = self.page.goto(self.URL)
        self.email_input.wait_for(state="visible")
        return response

    def click_logo(self) -> None:
        self.logo_link.click()

    def click_login(self) -> None:
        self.login_button.click()

    def open_language_selector(self) -> None:
        self.language_selector.open()

    def fill_registration(self, email: str, password: str) -> None:
        self.email_input.fill(email)
        self.password_input.fill(password)

    def certify_age_and_privacy_policy(self) -> None:
        self.age_and_privacy_switch.click()

    def continue_registration(self) -> None:
        self.next_button.click()

    def open_login_from_form(self) -> None:
        self.login_link.click()
