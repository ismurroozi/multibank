from playwright.sync_api import Page, Response


class HomePage:
    URL = "https://mb.io/en-AE"

    def __init__(self, page: Page) -> None:
        self.page = page
        self.header = page.get_by_role("banner")
        self.home_link = self.header.get_by_role("link", name="Home")
        self.explore_link = self.header.get_by_role(
            "link", name="Explore", exact=True
        )
        self.features_link = self.header.get_by_role(
            "link", name="Features", exact=True
        )
        self.otc_desk_link = self.header.get_by_role("link", name="OTC Desk")
        self.company_link = self.header.get_by_role(
            "link", name="Company", exact=True
        )
        self.support_link = self.header.get_by_role(
            "link", name="Support", exact=True
        )
        self.blog_link = self.header.get_by_role("link", name="Blog", exact=True)
        self.sign_in_link = self.header.get_by_role(
            "link", name="Sign in", exact=True
        )
        self.sign_up_link = self.header.get_by_role(
            "link", name="Sign up", exact=True
        )
        self.hero_heading = page.get_by_text("Crypto for everyone", exact=True)
        self.hero_description = page.get_by_text(
            "Simple, secure and speedy. Our platform offers everything from "
            "beginner crypto trading to the most advanced features on the market.",
            exact=True,
        )
        self.download_app_link = page.get_by_role(
            "link", name="Download the app"
        )
        self.open_account_link = page.get_by_role(
            "link", name="Open an account"
        )
        self.explore_all_assets_link = page.get_by_role(
            "link", name="Explore all assets"
        )
        self.open_menu_button = page.get_by_role("button", name="Open menu")
        self.mobile_menu = page.get_by_role("dialog")
        self.mobile_navigation = self.mobile_menu.get_by_role("navigation")

    def open(self) -> Response | None:
        return self.page.goto(self.URL)

    def open_company_page(self) -> None:
        self.company_link.click()

    def click_sign_in(self) -> None:
        self.sign_in_link.click()

    def click_sign_up(self) -> None:
        self.sign_up_link.click()

    def click_open_account(self) -> None:
        self.open_account_link.click()

    def click_explore_all_assets(self) -> None:
        self.explore_all_assets_link.click()

    def open_menu(self) -> None:
        self.open_menu_button.click()
