# Frontend Automation Test Report

## Run summary

| Item | Result |
|---|---|
| Command | `.venv/bin/python -m pytest -q --html=reports/playwright-report.html --self-contained-html --junitxml=reports/junit.xml` |
| Run date | 2026-12-11 |
| Browser | Chromium |
| Total | 33 |
| Passed | 29 |
| Failed | 4 |
| Errors / skipped | 0 / 0 |
| Duration | 162.02 seconds |

Open the browser report at [reports/playwright-report.html](./reports/playwright-report.html).
Machine-readable results are in [reports/junit.xml](./reports/junit.xml).

### Failures

All failures are existing French-auth localization regressions in
`tests/test_auth_page_objects.py`:

1. Login page does not show the French “S'inscrire” header action.
2. Register page does not show the French “Se connecter” header action.
3. French login contains untranslated English text (“Password”) and `common.*`.
4. French registration contains “Create account”, “I certify that”, and
   “Privacy Policy” after switching to French.

The test run validates the live site; these are observed failures, not local
application code failures. The other 29 tests passed, including route and
navigation checks, homepage and market rendering, API payload validation,
mobile/desktop layout checks, app-store link resolution, and company-page
content checks.

Pytest emitted one non-blocking `PytestRemovedIn10Warning` for the
pytest-playwright `base_url` fixture.

## Cross-browser execution evidence

The same six-test smoke selection was run separately on each engine. Each run
passed all six cases:

| Browser | Result | HTML report | JUnit report |
|---|---:|---|---|
| Chromium | 6 passed | [Open report](./reports/chromium/playwright-report.html) | [JUnit](./reports/chromium/junit.xml) |
| Firefox | 6 passed | [Open report](./reports/firefox/playwright-report.html) | [JUnit](./reports/firefox/junit.xml) |
| WebKit | 6 passed | [Open report](./reports/webkit/playwright-report.html) | [JUnit](./reports/webkit/junit.xml) |

The smoke selection includes homepage components and mobile menu, two viewport
profiles with layout checks, and both Explore API payload contracts. This is
cross-browser evidence for these cases, not a claim that the full suite passed
on all engines. The full 33-test Chromium result above remains 29 passed and 4
failed.

## Framework and design decisions

- **Python + pytest + Playwright sync API:** keeps the tests straightforward
  and works with the existing dependencies and pytest fixtures.
- **Page Object Model:** page and shared-component classes keep selectors and
  actions out of test intent, making navigation and content checks reusable.
- **Chromium as the default browser, with Firefox and WebKit supported:**
  provides a consistent local default while allowing explicit multi-engine
  coverage with `--browser`.
- **Live-site integration checks:** tests use public mb.io, trade.mb.io, and
  their relevant endpoints rather than a local mock. This validates deployed
  behavior but depends on external availability and changing content.
- **API response contracts:** market tests assert successful JSON responses
  and required stable fields. Optional instrument metadata is only checked
  when present.
- **Layout-oriented visual regression:** responsive visibility, element
  bounds, and overflow are checked at defined viewport sizes. Pixel screenshot
  baselines were not introduced because live content, fonts, and CI rendering
  can vary and there is no existing visual-baseline workflow.
- **Parameterized test data:** auth page variants, language choices, API
  endpoints, and viewport profiles share test logic while retaining distinct
  test identifiers.
- **CI:** GitHub Actions runs a Chromium/Firefox/WebKit matrix and uploads a
  report artifact per browser. The workflow currently excludes the four known
  localization failures to keep unrelated checks actionable; this means a
  green CI result is not equivalent to a clean full-suite release gate.

## Assumptions and limitations

- The target public pages and API endpoints represent the intended release
  behavior and are reachable from the test runner.
- The test suite is read-only: it does not submit login or registration forms
  or use real account credentials.
- Invalid-route behavior is acceptable when the server returns HTTP 404 or
  renders a recognizable not-found message.
- Navigation checks treat missing pages (404/410) and server errors (5xx) as
  broken; some external services may deny automated requests or return 403.
- API fields validated as required are stable contracts; values such as prices,
  market ordering, and live balances are intentionally not fixed in tests.
- Current visual checks are layout regressions, not pixel-perfect screenshot
  comparisons.
- The four French localization failures were reproducible during this run and
  remain release risks until resolved or explicitly accepted by the product
  owner.

## Test plan

| Area | Planned verification | Current coverage |
|---|---|---|
| Authentication pages | Login/register controls, language selector, header redirects and language routing | Implemented |
| Localization | French header actions, required form controls, and translated text | Implemented; 4 failures |
| Homepage | Main components, desktop navigation, mobile menu and key links | Implemented |
| Invalid routing | Unknown route returns 404 or a not-found page | Implemented |
| Navigation links | Homepage links resolve without 404/410 or 5xx responses | Implemented |
| Responsive layout | Mobile and desktop navigation, hero bounds, no horizontal overflow | Implemented |
| Loading timeout | Missing expected content fails within a bounded timeout | Implemented |
| Market/API | Spot market categories/data and config/instrument response contracts | Implemented |
| Marketing and company content | Explore banners, Why MultiBank page copy and component checks | Implemented |
| App downloads | iOS App Store and Android Google Play destination resolution | Implemented |
| CI | Chromium suite on pushes and pull requests | Implemented; known localization tests excluded |

## Release readiness checklist

- [x] Run all 33 tests and retain the JUnit report.
- [x] Confirm API contract and responsive-layout smoke tests pass in Chromium,
  Firefox, and WebKit.
- [x] Confirm `git diff --check` and Python syntax validation passed during
  implementation.
- [ ] Fix or formally accept the two missing French auth header actions.
- [ ] Fix or formally accept untranslated French login and registration copy.
- [ ] Re-run the complete suite and achieve zero unexpected failures.
- [ ] Reconcile the CI exclusion with the product decision; remove it when the
  localization failures are fixed, or document an explicit release exception.
- [ ] Review the pytest-playwright fixture deprecation before upgrading pytest
  to a version that removes the deprecated behavior.
- [ ] Review the generated JUnit report and confirm no target pages or API
  contracts changed before release.

**Current readiness: Not ready for an unconditional release.** Four user-facing
French localization checks fail. CI currently excludes those checks, so release
approval must use the full-suite result or an explicit exception rather than
the CI status alone.

## Risk matrix

| Risk | Likelihood | Impact | Rating | Mitigation / release action |
|---|---|---|---|---|
| French auth navigation actions missing | Observed | High: localized users may be blocked from switching account flows | High | Fix the live UI and require both localized header-action tests to pass |
| English/untranslated text on French forms | Observed | Medium: confusing/incomplete localized sign-in or registration | High | Fix translations and require both localized text tests to pass |
| CI omits known failing localization tests | High while configured | High: CI can appear green while a known release defect remains | High | Keep full-suite result as a release gate; remove exclusion after fixes or record an approved exception |
| Live-site/API changes or outages cause intermittent failures | Medium | Medium: tests may fail independently of code under test | Medium | Record endpoint/status failures, rerun to distinguish transient outages, and retain reports |
| Market/API schema changes break assumptions | Medium | Medium: market data or page behavior may regress | Medium | Review contract failures and update expectations only after confirming intended API changes |
| Visual checks miss styling-only regressions | Medium | Medium: spacing, colors, or typography changes may go unnoticed | Medium | Add screenshot baselines with a controlled environment if pixel-level assurance is required |
| pytest-playwright fixture deprecation becomes removal | Low near term | Low/Medium: future test startup failure | Low | Address the warning before the dependency upgrade that removes the behavior |
