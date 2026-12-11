from playwright.sync_api import Page, Response


class ExplorePage:
    URL = "https://mb.io/en-AE/explore"
    CATEGORIES = ("Hot", "Gainers", "Losers")

    def __init__(self, page: Page) -> None:
        self.page = page
        self.marketing_banner_heading = page.get_by_role(
            "heading", name="Markets at your fingertips"
        )
        self.marketing_banner_section = self.marketing_banner_heading.locator(
            "xpath=.."
        )
        self.marketing_banner_cards = self.marketing_banner_section.locator(
            "div.overflow-x-auto > *"
        )
        self.spot_market_heading = page.get_by_role("heading", name="Spot market")
        self.spot_market_section = self.spot_market_heading.locator("xpath=../..")
        self.category_buttons = {
            category: self.spot_market_section.get_by_role(
                "button", name=category, exact=True
            )
            for category in self.CATEGORIES
        }
        self.trading_pairs_table = self.spot_market_section.locator("table")
        self.trading_pair_rows = self.trading_pairs_table.locator(
            'tbody tr:has(td[id$="_displayName-td"] a)'
        )

    def open(self) -> Response | None:
        return self.page.goto(self.URL)

    def select_category(self, category: str) -> None:
        if category not in self.category_buttons:
            raise ValueError(f"Unsupported spot market category: {category}")
        self.category_buttons[category].click()

    def is_category_selected(self, category: str) -> bool:
        if category not in self.category_buttons:
            raise ValueError(f"Unsupported spot market category: {category}")
        classes = self.category_buttons[category].get_attribute("class") or ""
        return "bg-lighter" in classes.split()
