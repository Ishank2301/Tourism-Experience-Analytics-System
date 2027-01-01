from playwright.sync_api import sync_playwright, expect

with sync_playwright() as pw:
    browser = pw.chromium.launch(args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 375, "height": 800})
    page.goto("http://api:8000")
    expect(page.locator("#results")).to_contain_text("Distinct visitors")
    page.locator("#mode").select_option(index=1)
    with page.expect_response("**/api/recommend?*") as call:
        page.locator("#controls button").click()
    assert call.value.status == 200
    browser.close()
