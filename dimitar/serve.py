"""A small local server for looking at the page while it is being changed.

What it does: serves the folder of the repository on this computer only
    (127.0.0.1) and tells the browser never to keep a copy of what it gets.
    So a reload always shows the files as they are on disk now. Python's own
    "http.server" sends no such word, and a browser then keeps an older copy
    of a script or of the stylesheet for a while: the page looks unchanged
    after a change (seen on 28 Nov 2026).
What it reads: the files of the repository, from its top folder (the folder
    above this file's folder), so that the page's link to the business
    calculator (ivan/calc/business.html) also opens. An address that names
    no file ("/") is sent on to the page: /dimitar/web/.
What it gives: the page at http://localhost:<port>/dimitar/web/ (the port is
    the first argument; 8766 when none is given). Nothing is written.

It is a tool for the developer. The page itself needs no server: it opens
from disk (dimitar/web/index.html) with the network off (requirement S1).

Run from the top folder of the repository:
    python -X utf8 dimitar/serve.py
    python -X utf8 dimitar/serve.py 8766
"""

import functools
import http.server
import pathlib
import sys

DEFAULT_PORT = 8766
PAGE = "/dimitar/web/"
# The top folder of the repository: the folder above this file's folder.
ROOT = pathlib.Path(__file__).resolve().parent.parent


class NoCopyHandler(http.server.SimpleHTTPRequestHandler):
    """Serves files and forbids the browser to keep a copy of any of them."""

    def end_headers(self):
        # "no-store": the browser keeps nothing; the next load asks again.
        self.send_header("Cache-Control", "no-store, max-age=0")
        super().end_headers()

    def do_GET(self):
        # The bare address of the server opens the page, not a list of folders.
        if self.path in ("/", "/index.html"):
            self.send_response(302)
            self.send_header("Location", PAGE)
            self.end_headers()
            return
        super().do_GET()

    def send_head(self):
        # A browser that still holds an older copy asks "has it changed since
        # ...?" and would be told "no" from the file's date. Take that question
        # away before the file is looked up, so that the answer is always the
        # file as it is now.
        for name in ("If-Modified-Since", "If-None-Match"):
            if name in self.headers:
                del self.headers[name]
        return super().send_head()


def make_server(port):
    """Returns the server, not yet running. Port 0 lets the system pick a free one."""
    handler = functools.partial(NoCopyHandler, directory=str(ROOT))
    # 127.0.0.1: reachable from this computer only.
    return http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)


def main(arguments):
    """Starts the server. "arguments" may hold one thing: the port."""
    port = int(arguments[0]) if arguments else DEFAULT_PORT
    with make_server(port) as server:
        print(f"The page: http://localhost:{port}{PAGE}  (folder served: {ROOT})", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("Stopped.", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
