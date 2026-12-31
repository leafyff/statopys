"""Димовий тест зібраного сайту у справжньому браузері."""

import os
from collections.abc import Iterator
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import pytest
from playwright.sync_api import Page, expect, sync_playwright

from scripts.build_site import SITE, browser_requirements

pytestmark = pytest.mark.browser

STARTUP_TIMEOUT_MS = 90_000


@pytest.fixture
def site_url() -> Iterator[str]:
    if not (SITE / "index.html").exists():
        pytest.fail("Спершу зберіть сайт: python scripts/build_site.py")
    handler = partial(SimpleHTTPRequestHandler, directory=SITE)
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        yield f"http://127.0.0.1:{server.server_port}/"
        server.shutdown()


@pytest.fixture
def page() -> Iterator[Page]:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.environ.get("BROWSER_CHANNEL", "chrome"))
        yield browser.new_page()
        browser.close()


def test_site_starts_with_pinned_versions(page: Page, site_url: str) -> None:
    page.goto(site_url)

    expect(page.locator("#loading")).to_be_hidden(timeout=STARTUP_TIMEOUT_MS)
    expect(page.get_by_role("heading", name="Статопис", exact=True)).to_be_visible(timeout=30_000)
    page.get_by_text("Версії середовища").click()
    rows = page.get_by_role("table").locator("tbody tr")
    expect(rows.first).to_be_visible()
    installed = {"==".join(row.split()) for row in rows.all_inner_texts()}

    assert set(browser_requirements()) <= installed


def test_failed_startup_is_explained(page: Page, site_url: str) -> None:
    page.route("**/wheels/statopys-*.whl", lambda route: route.fulfill(status=404))
    page.goto(site_url)

    message = page.get_by_text("Не вдалося запустити застосунок")
    expect(message).to_be_visible(timeout=STARTUP_TIMEOUT_MS)
