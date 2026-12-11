from playwright.sync_api import Locator, Page


class LanguageSelector:
    LANGUAGES = (
        "English",
        "عربى",
        "繁體中文",
        "Русский",
        "Español",
        "Italiano",
        "Français",
        "简体中文",
        "Deutsch",
        "Português",
        "Türkçe",
    )

    def __init__(self, page: Page) -> None:
        self.page = page
        self.open_button = page.locator("#language-header-option-open-button")
        self.options: dict[str, Locator] = {
            language: page.get_by_text(language, exact=True)
            for language in self.LANGUAGES
        }

    def open(self) -> None:
        self.open_button.click()

    def select(self, language: str) -> None:
        if language not in self.options:
            raise ValueError(f"Unsupported language: {language}")
        self.options[language].click()
