# Frontend automation

This repository uses Python, pytest, and Playwright to run browser-based
frontend checks with Chromium.

## Setup

Create and activate a virtual environment, then install the Python dependencies
and Playwright's Chromium browser:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
```

On Linux CI, install the browser's system dependencies with
`python -m playwright install --with-deps chromium`.

## Run the checks

The page-object checks navigate to the live mb.io pages, so they require
network access. Run:

```sh
python -m pytest
```

To run only the page-object checks:

```sh
python -m pytest tests/
```

The auth page tests also verify that the header logo and account links navigate
to the expected pages, and that choosing Français changes the login or
registration route to its French version. Localization regression tests check
that auth controls remain present and that account actions and form text are
translated after switching to French.

## Login page object

`pages/login_page.py` provides a `LoginPage` object for the mb.io login form.
Use it from a test with Playwright's `page` fixture:

```python
from pages.login_page import LoginPage


def test_login_form(page):
    login_page = LoginPage(page)
    login_page.open()

    assert login_page.logo_link.is_visible()
    assert login_page.sign_up_button.is_visible()
    assert login_page.language_selector_button.is_visible()
    assert login_page.email_input.is_visible()
    assert login_page.password_input.is_visible()
```

The page object exposes the header's logo, Sign up button, and language
selector, with `click_logo()`, `click_sign_up()`, and
`open_language_selector()` actions. It also provides
`fill_credentials(email, password)` and `submit()` for authorized test
accounts. It does not bypass CAPTCHA or other interactive verification.
The shared language selector component is available as
`login_page.language_selector`; call `select("Français")` after opening it to
choose a language.

## Register page object

`pages/register_page.py` provides a `RegisterPage` object for the mb.io
registration form, including its shared header and Log In button:

```python
from pages.register_page import RegisterPage


def test_register_form(page):
    register_page = RegisterPage(page)
    register_page.open()

    assert register_page.logo_link.is_visible()
    assert register_page.login_button.is_visible()
    assert register_page.language_selector_button.is_visible()
    assert register_page.email_input.is_visible()
    assert register_page.password_input.is_visible()
```

The page object also exposes the age/privacy certification switch, Privacy
policy link, Next button, and form's Log In link, with methods to interact with
them. Registration tests should use authorized test data and must not bypass
CAPTCHA or other interactive verification.
Its shared language selector is available as
`register_page.language_selector`, with the same language options and methods
as the login page object.

## Company homepage page object

`pages/home_page.py` provides a `HomePage` object for the mb.io company
homepage:

```python
from pages.home_page import HomePage


def test_homepage_navigation(page):
    home_page = HomePage(page)
    home_page.open()

    assert home_page.hero_heading.is_visible()
    assert home_page.sign_in_link.is_visible()
    assert home_page.sign_up_link.is_visible()
```

The page object exposes the main navigation, hero content, app download and
account links, and the responsive menu button. Use `click_sign_in()`,
`click_sign_up()`, or `click_open_account()` to follow the corresponding
account actions. Its `click_explore_all_assets()` action opens the Explore
page, modeled by `pages/explore_page.py`. Tests in
`tests/test_explore_page.py` verify the Spot market section, category selection
and grouping, and trading-pair symbols, names, prices, percentage changes, and
chart cells. They also verify that the Explore page's promotional banners
appear before the Spot market section.

`tests/test_app_download_links.py` verifies that the homepage app download
smart link resolves to the App Store for iOS and Google Play for Android.
`pages/company_page.py` models the Why MultiBank Group page at
`/en-AE/company`; `tests/test_company_page.py` checks its headings, statistics,
and section copy.

`tests/test_navigation_regressions.py` checks handling for invalid routes,
missing or server-error responses across homepage navigation links, horizontal
overflow at a 375px mobile viewport, and bounded timeouts when expected page
content is missing.

The Explore tests also validate the reference-configuration and market-
instrument API responses, including their JSON shape. The parameterized visual
layout checks cover desktop at 1440px and mobile at 375px, verifying responsive
navigation, hero bounds, and the absence of horizontal overflow.

GitHub Actions runs the Chromium suite on pushes and pull requests.
The workflow currently excludes the four French-auth localization regression
cases because the live site is known to fail them; they remain enabled for
local runs so the defects stay visible.
