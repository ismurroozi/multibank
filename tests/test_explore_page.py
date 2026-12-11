import re

import pytest
from playwright.sync_api import Page, expect

from pages.explore_page import ExplorePage
from pages.home_page import HomePage


@pytest.fixture
def explore_page(page: Page) -> ExplorePage:
    page.set_viewport_size({"width": 1920, "height": 1080})
    home_page = HomePage(page)
    response = home_page.open()
    assert response is not None, "Homepage navigation returned no HTTP response"
    assert response.ok, f"Homepage returned HTTP {response.status}"

    home_page.explore_all_assets_link.wait_for(state="visible")
    home_page.click_explore_all_assets()
    page.wait_for_url("**/explore", wait_until="commit")

    explore_page = ExplorePage(page)
    explore_page.spot_market_heading.wait_for(state="visible")
    explore_page.trading_pair_rows.first.wait_for(state="visible")
    return explore_page


def test_spot_market_renders_trading_pairs(explore_page: ExplorePage) -> None:
    assert explore_page.spot_market_heading.is_visible()
    assert explore_page.trading_pairs_table.is_visible()
    assert explore_page.trading_pair_rows.count() > 0


@pytest.mark.parametrize(
    ("endpoint_path", "payload_kind", "required_fields"),
    [
        (
            "/api/io/v1/refdata/config",
            "object",
            ("features", "supportedLanguages", "supportedQuotes"),
        ),
        (
            "/api/io/v1/market/instruments",
            "instruments",
            ("code", "symbol", "type", "tradeEnabled"),
        ),
    ],
    ids=["reference-config", "market-instruments"],
)
def test_explore_api_responses_have_expected_payloads(
    page: Page,
    endpoint_path: str,
    payload_kind: str,
    required_fields: tuple[str, ...],
) -> None:
    with page.expect_response(
        lambda response: response.url.endswith(endpoint_path)
    ) as response_info:
        response = page.goto(ExplorePage.URL)

    assert response is not None, "Explore navigation returned no HTTP response"
    assert response.ok, f"Explore page returned HTTP {response.status}"

    api_response = response_info.value
    assert api_response.status == 200, (
        f"{endpoint_path} returned HTTP {api_response.status}"
    )
    assert "application/json" in api_response.headers.get("content-type", ""), (
        f"{endpoint_path} did not return JSON"
    )

    payload = api_response.json()
    if payload_kind == "object":
        assert isinstance(payload, dict), (
            f"{endpoint_path} should return a JSON object"
        )
        assert set(required_fields) <= payload.keys(), (
            f"{endpoint_path} is missing fields: "
            f"{set(required_fields) - payload.keys()}"
        )
    else:
        assert isinstance(payload, list) and payload, (
            f"{endpoint_path} should return a non-empty JSON array"
        )
        for instrument in payload:
            assert isinstance(instrument, dict), (
                f"{endpoint_path} contains a non-object instrument"
            )
            assert set(required_fields) <= instrument.keys(), (
                f"Instrument is missing fields: "
                f"{set(required_fields) - instrument.keys()}"
            )
            if "displayName" in instrument:
                assert instrument["displayName"], (
                    f"Instrument {instrument['code']} has an empty display name"
                )


def test_marketing_banners_render_before_spot_market(
    explore_page: ExplorePage,
) -> None:
    assert explore_page.marketing_banner_heading.is_visible()
    assert explore_page.marketing_banner_section.is_visible()
    assert explore_page.marketing_banner_cards.count() == 3
    assert explore_page.marketing_banner_section.evaluate(
        """banner => {
            const spotHeading = [...document.querySelectorAll("h2")]
                .find(heading => heading.innerText.trim() === "Spot market");
            return Boolean(
                spotHeading &&
                (banner.compareDocumentPosition(spotHeading) &
                    Node.DOCUMENT_POSITION_FOLLOWING)
            );
        }"""
    ), "Marketing banners are not rendered before the Spot market section"

    expected_banners = (
        ("Earn interest on your assets", "Up to 25% APY", "Earn rewards"),
        ("Get crypto with your card", "Instant buy", "Instant buy crypto"),
        (
            "Deposits using card or wire transfer",
            "Top up today",
            "Deposit funds",
        ),
    )
    for index, (title, description, image_alt) in enumerate(expected_banners):
        banner = explore_page.marketing_banner_cards.nth(index)
        assert banner.is_visible(), f"Marketing banner {title!r} is not visible"
        assert banner.get_by_text(title, exact=True).is_visible()
        assert banner.get_by_text(description, exact=True).is_visible()
        assert banner.get_by_role("img", name=image_alt).is_visible()


def test_trading_pairs_are_grouped_by_category(explore_page: ExplorePage) -> None:
    category_symbols: dict[str, set[str]] = {}

    for category in explore_page.CATEGORIES:
        button = explore_page.category_buttons[category]
        button.wait_for(state="visible")
        explore_page.select_category(category)
        expect(button).to_have_class(re.compile(r"\bbg-lighter\b"))

        assert explore_page.is_category_selected(category), (
            f"{category} category is not marked selected"
        )
        for other_category in explore_page.CATEGORIES:
            if other_category != category:
                expect(
                    explore_page.category_buttons[other_category]
                ).not_to_have_class(re.compile(r"\bbg-lighter\b"))
                assert not explore_page.is_category_selected(other_category), (
                    f"{other_category} remains selected after choosing {category}"
                )

        rows = explore_page.trading_pair_rows
        rows.first.wait_for(state="visible")
        symbols = {
            row.locator('td[id$="_displayName-td"] span').first.inner_text()
            for row in rows.all()
        }
        assert symbols, f"{category} category has no trading pairs"
        assert len(symbols) == rows.count(), (
            f"{category} category contains duplicate trading-pair symbols"
        )
        category_symbols[category] = symbols

    assert len(set(map(frozenset, category_symbols.values()))) == len(
        explore_page.CATEGORIES
    ), "Spot market categories display identical trading-pair groups"


def test_trading_pairs_contain_expected_data_fields(
    explore_page: ExplorePage,
) -> None:
    explore_page.trading_pair_rows.first.wait_for(state="visible")

    for pair_row in explore_page.trading_pair_rows.all():
        symbol_cell = pair_row.locator('td[id$="_displayName-td"]')
        symbol_and_name = symbol_cell.locator("span")
        price_cell = pair_row.locator('td[id$="_price-td"]')
        change_cell = pair_row.locator('td[id$="_change-td"]')
        chart_cell = pair_row.locator('td[id$="_week-chart-td"]')

        assert pair_row.locator("td").count() == 4, (
            "Trading pair row should contain symbol, price, change, and chart cells"
        )
        assert symbol_and_name.count() == 2, (
            "Trading pair should contain a symbol and asset name"
        )
        symbol = symbol_and_name.nth(0).inner_text().strip()
        name = symbol_and_name.nth(1).inner_text().strip()
        assert symbol, "Trading pair symbol is empty"
        assert name, f"Asset name for {symbol} is empty"
        assert symbol_cell.locator("img").get_attribute("alt") == symbol

        price = price_cell.inner_text().strip()
        assert re.fullmatch(r"\$[\d,]+(?:\.\d+)?", price), (
            f"Unexpected price for {symbol}: {price!r}"
        )

        change = change_cell.inner_text().strip()
        assert re.fullmatch(r"-?\d+(?:\.\d+)?%", change), (
            f"Unexpected percentage change for {symbol}: {change!r}"
        )
        assert chart_cell.count() == 1
