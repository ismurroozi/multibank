def test_homepage_loads(page):
    response = page.goto("/")

    assert response is not None, "Navigation did not return an HTTP response"
    assert response.ok, f"Homepage returned HTTP {response.status}"
