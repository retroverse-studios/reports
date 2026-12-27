"""Shows the site on this computer, at http://localhost:8137/

Python's own http.server keeps five callers waiting and turns the rest away.
A browser opens more than that at once, and now and then a report did not load.
"""
import functools
import http.server
import os

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site")
PORT = 8137


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *a):
        pass


class Server(http.server.ThreadingHTTPServer):
    request_queue_size = 128


if __name__ == "__main__":
    print(f"Open http://localhost:{PORT}/lot-and-block/samples.html   (control C stops it)", flush=True)
    try:
        Server(("127.0.0.1", PORT), functools.partial(Handler, directory=SITE)).serve_forever()
    except KeyboardInterrupt:
        pass
