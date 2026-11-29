"""Tests of the developer's local server (dimitar/serve.py).

What it checks: the server sends the page's files as they are on disk, tells
    the browser to keep no copy, answers with the file even when the browser
    asks "changed since?", sends the bare address on to the page, and serves
    the top folder of the repository (so the link to the business calculator
    opens).
What it reads: dimitar/serve.py and the files it serves. It starts the server
    on a free port of this computer and stops it at the end. No internet.
"""

import importlib.util
import pathlib
import threading
import urllib.request

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def address():
    spec = importlib.util.spec_from_file_location("serve", ROOT / "dimitar" / "serve.py")
    # A missing or unreadable serve.py gives no spec or no loader: stop here with that, not an AttributeError.
    assert spec is not None and spec.loader is not None, "dimitar/serve.py could not be loaded"
    serve = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(serve)
    server = serve.make_server(0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()


def get(url, headers=None):
    request = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(request, timeout=10) as answer:
        return answer.status, answer.headers, answer.read(), answer.url


def test_a_file_is_served_as_it_is_on_disk_and_may_not_be_kept(address):
    status, headers, body, _ = get(address + "/dimitar/web/css/page.css")
    assert status == 200
    assert body == (ROOT / "dimitar" / "web" / "css" / "page.css").read_bytes()
    assert "no-store" in headers["Cache-Control"]


def test_changed_since_is_answered_with_the_file_itself(address):
    # A browser that holds an older copy asks this; "not changed" would keep the old copy on the screen.
    status, _, body, _ = get(address + "/dimitar/web/js/app.js",
                             {"If-Modified-Since": "Fri, 01 Jan 2100 00:00:00 GMT"})
    assert status == 200
    assert body == (ROOT / "dimitar" / "web" / "js" / "app.js").read_bytes()


def test_the_bare_address_opens_the_page(address):
    status, headers, body, final = get(address + "/")
    assert status == 200
    assert final.endswith("/dimitar/web/")
    assert b"<title>The Next Hour</title>" in body
    assert "no-store" in headers["Cache-Control"]


def test_the_business_calculator_is_reached(address):
    # The page links to ../../ivan/calc/business.html, which is outside dimitar/web.
    status, _, body, _ = get(address + "/ivan/calc/business.html")
    assert status == 200
    assert body == (ROOT / "ivan" / "calc" / "business.html").read_bytes()