from playwright.sync_api import Page

from pages.company_page import CompanyPage
from pages.home_page import HomePage


def test_why_multibank_page_renders_expected_content(page: Page) -> None:
    page.set_viewport_size({"width": 1920, "height": 1080})
    home_page = HomePage(page)
    response = home_page.open()
    assert response is not None, "Homepage navigation returned no HTTP response"
    assert response.ok, f"Homepage returned HTTP {response.status}"

    home_page.open_company_page()
    page.wait_for_url("**/company", wait_until="commit")

    company_page = CompanyPage(page)
    assert company_page.heading.is_visible()

    expected_components = {
        "introduction": company_page.introduction,
        "annual turnover statistic": company_page.annual_turnover_stat,
        "customers statistic": company_page.customers_stat,
        "offices statistic": company_page.offices_stat,
        "global leadership heading": company_page.global_leadership_heading,
        "global leadership text": company_page.global_leadership_text,
        "innovation heading": company_page.innovation_heading,
        "innovation text": company_page.innovation_text,
        "integrity heading": company_page.integrity_heading,
        "integrity text": company_page.integrity_text,
        "strength heading": company_page.strength_heading,
        "regulation text": company_page.regulation_text,
        "track record text": company_page.track_record_text,
        "security text": company_page.security_text,
    }

    for name, component in expected_components.items():
        component.wait_for(state="visible")
        assert component.is_visible(), f"{name} is missing from Why MultiBank"
