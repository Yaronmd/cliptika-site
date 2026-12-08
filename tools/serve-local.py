#!/usr/bin/env python3
"""Local preview server for the staging site (never deployed: Pages copies an explicit file list).

Why not `python3 -m http.server`: it sends no Cache-Control header, so a browser keeps a stored page "fresh" for 10% of
the time since the file last changed and reuses it WITHOUT asking the server — on an address-bar Enter, a link, Back or
Forward. `/`, `/#showcase` and `/index.html` are stored separately, so after an edit one of them keeps showing an old
homepage that loads an old demo script, while another URL looks current.

This server:
- sends `Cache-Control: no-cache` on every response, so new copies are always revalidated;
- sends `Clear-Site-Data: "cache"` with every HTML page, so the first page request that reaches it (any reload, or a
  page not stored before) also discards copies a browser stored from an earlier server without a cache rule
  (localhost is a secure context, so browsers honour it);
- listens on BOTH 127.0.0.1 and ::1. `localhost` resolves to ::1 first; if another server already holds the port on either
  address, start-up fails loudly instead of two servers silently answering different visitors.

Usage: python3 tools/serve-local.py [port]   (default 4872, serves this site folder, loopback only)
"""
import functools
import http.server
import os
import socket
import sys
import threading


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        path = self.path.split('?', 1)[0].split('#', 1)[0]
        if path.endswith('/') or path.endswith('.html'):
            self.send_header('Clear-Site-Data', '"cache"')
        super().end_headers()


    def send_error(self, code, message=None, explain=None):
        # Like GitHub Pages: a missing address gets the site's /404.html, with status 404
        page = os.path.join(self.directory, '404.html')
        if code == 404 and os.path.exists(page):
            body = open(page, 'rb').read()
            self.send_response(404)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            if self.command != 'HEAD':
                self.wfile.write(body)
            return
        super().send_error(code, message, explain)


class IPv6Server(http.server.ThreadingHTTPServer):
    address_family = socket.AF_INET6


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 4872
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    handler = functools.partial(NoCacheHandler, directory=root)
    try:
        v4 = http.server.ThreadingHTTPServer(('127.0.0.1', port), handler)
        v6 = IPv6Server(('::1', port), handler)
    except OSError as error:
        sys.exit(f'Port {port} is already in use on 127.0.0.1 or ::1 ({error}). Stop the other server first.')
    threading.Thread(target=v6.serve_forever, daemon=True).start()
    print(f'Serving {root} at http://localhost:{port}/ (127.0.0.1 and ::1; no-cache, Clear-Site-Data on pages)')
    v4.serve_forever()


if __name__ == '__main__':
    main()
