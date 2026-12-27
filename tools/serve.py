"""Shows the site on this computer, and with --phone to phones on the same Wi-Fi.

    python3 tools/serve.py            http://localhost:8137/samples.html
    python3 tools/serve.py --phone    the same with QR codes to scan, open to the local network until it is stopped

Python's own http.server keeps five callers waiting and turns the rest away.
A browser opens more than that at once, and now and then a report did not load.
"""
import functools
import http.server
import os
import socket
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = 8137


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *a):
        pass


class Server(http.server.ThreadingHTTPServer):
    request_queue_size = 128


def main():
    phone = "--phone" in sys.argv[1:]
    name = "localhost"
    if phone:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:         # this computer's address on the network. Nothing is sent
            s.connect(("192.0.2.1", 9))
            name = s.getsockname()[0]
    site = f"http://{name}:{PORT}/"
    subprocess.run([sys.executable, "-B", os.path.join(HERE, "simulate.py")] + (["--site", site] if phone else []), check=True)
    print(f"\nOpen {site}samples.html   (control C stops it)", flush=True)
    try:
        Server(("0.0.0.0" if phone else "127.0.0.1", PORT), functools.partial(Handler, directory=os.path.join(HERE, "..", "site"))).serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
