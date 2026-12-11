from playwright.sync_api import Page, Response

from pages.components.language_selector import LanguageSelector


class LoginPage:
    URL = "https://trade.mb.io/login?next=%2F"

    def __init__(self, page: Page) -> None:
        self.page = page
        self.logo_link = page.get_by_role("link", name="Logo")
        self.sign_up_button = page.get_by_role("button", name="Sign up")
        self.language_selector = LanguageSelector(page)
        self.language_selector_button = self.language_selector.open_button
        self.email_input = page.locator('input[name="email"]')
        self.password_input = page.locator('input[name="password"]')
        self.submit_button = page.locator('form button[type="submit"]')

    def open(self) -> Response | None:
        response = self.page.goto(self.URL)
        self.email_input.wait_for(state="visible")
        return response

    def click_logo(self) -> None:
        self.logo_link.click()

    def click_sign_up(self) -> None:
        self.sign_up_button.click()

    def open_language_selector(self) -> None:
        self.language_selector.open()

    def fill_credentials(self, email: str, password: str) -> None:
        self.email_input.fill(email)
        self.password_input.fill(password)

    def submit(self) -> None:
        self.submit_button.click()
