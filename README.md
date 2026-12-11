# Frontend automation

This repository uses Python, pytest, and the Playwright synchronous API with
page objects to exercise the live mb.io frontend. Chromium, Firefox, and WebKit
are supported. The live-site checks need network access.

## Setup

Create and activate a virtual environment, install dependencies, and install
all three supported browser engines:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium firefox webkit
```

On Linux CI, install browser system dependencies with:

```sh
python -m playwright install --with-deps chromium firefox webkit
```

## Scenarios covered

- Login and registration page objects, controls, language options, and
  navigation redirects.
- French auth form/control and translation regression checks. Four known
  localization failures are currently excluded in CI but remain enabled in
  local full-suite runs.
- Homepage components, desktop navigation, and mobile menu.
- Invalid-route handling and homepage navigation links returning no 404/410
  or server errors.
- Locale-aware navigation checks accept the site's region-selected language
  prefix (for example, `/en` or `/en-AE`) rather than assuming one test-runner
  region.
- Responsive layout at 375px mobile and 1440px desktop, including viewport
  bounds and horizontal-overflow checks.
- Bounded failure when expected content does not load.
- Explore promo banners, Spot market sections, category grouping, trading-pair
  data, and reference/instrument API JSON responses.
- iOS App Store and Android Google Play destination resolution.
- Company / Why MultiBank page headings and content.

## Run tests

The default test run uses Chromium:

```sh
python -m pytest
```

Run a specific browser engine by selecting it on the command line:

```sh
python -m pytest --browser=chromium
python -m pytest --browser=firefox
python -m pytest --browser=webkit
```

To run a focused cross-browser smoke set and keep separate execution evidence:

```sh
for browser in chromium firefox webkit; do
  mkdir -p "reports/$browser"
  python -m pytest \
    --browser="$browser" \
    tests/test_homepage.py \
    tests/test_visual_regressions.py \
    tests/test_explore_page.py::test_explore_api_responses_have_expected_payloads \
    --html="reports/$browser/playwright-report.html" \
    --self-contained-html \
    --junitxml="reports/$browser/junit.xml"
done
```

For CI-like behavior, exclude only the currently known French localization
regressions:

```sh
python -m pytest -q \
  -k "not french_auth_pages_keep_header_account_action and \
  not french_auth_pages_do_not_show_english_text"
```

For the complete suite, omit `-k`; the known French localization tests will
fail until the live site is corrected.

## Read reports and cross-browser evidence

Generate a self-contained HTML report and JUnit XML for a run:

```sh
mkdir -p reports
python -m pytest \
  --html=reports/playwright-report.html \
  --self-contained-html \
  --junitxml=reports/junit.xml
```

Open `reports/playwright-report.html` in a browser to review the summary,
individual test results, captured assertion details, and failure tracebacks.
The single-file report includes its own assets. The JUnit XML is intended for
CI test-result publishers and automated processing.

Cross-browser smoke runs save one HTML and one JUnit report per engine under
`reports/chromium/`, `reports/firefox/`, and `reports/webkit/`. Compare these
reports for browser-specific failures; a report is evidence only for the tests
and browser named in that run. GitHub Actions runs the CI-selected suite in a
Chromium/Firefox/WebKit matrix and uploads a
`playwright-test-reports-<browser>` artifact for each engine, including on
failure.

## Debug failures

1. Re-run only the failing test and browser, for example:

   ```sh
   python -m pytest -vv --browser=webkit \
     tests/test_homepage.py::test_homepage_mobile_menu
   ```

2. Use `-s` to show test output and `--tb=long` for expanded tracebacks:

   ```sh
   python -m pytest -s --tb=long --browser=firefox tests/test_explore_page.py
   ```

3. Generate an HTML/JUnit report for the focused run and inspect the failing
   test entry. Verify the page URL, response status, and whether the same
   failure reproduces in another browser.
4. For live-site failures, check network access and site/API availability
   before treating a transient outage or access denial as an application
   regression. Do not weaken assertions without confirming the expected
   behavior.

## Page objects and tests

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

GitHub Actions runs the suite on pushes and pull requests using Chromium,
Firefox, and WebKit. It currently excludes the four French-auth localization
regression cases because the live site is known to fail them; they remain
enabled for local full-suite runs so the defects stay visible.
