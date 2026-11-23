#!/usr/bin/env python3
"""Local preview server for the staging site (never deployed: Pages copies an explicit file list).

`python3 -m http.server` sends no Cache-Control header, so browsers reuse a stored page for 10% of the time since the
file last changed (heuristic freshness) without asking again. `/`, `/#showcase` and `/index.html` are stored separately,
so after an edit one of them can keep showing an old homepage that loads an old demo script. This server sends
`Cache-Control: no-cache`, so every visit revalidates and shows the files on disk.

Usage: python3 tools/serve-local.py [port]   (default 4872, binds 127.0.0.1, serves this site folder)
"""
import functools
import http.server
import os
import sys


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 4872
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    handler = functools.partial(NoCacheHandler, directory=root)
    with http.server.ThreadingHTTPServer(('127.0.0.1', port), handler) as httpd:
        print(f'Serving {root} at http://127.0.0.1:{port}/ (Cache-Control: no-cache)')
        httpd.serve_forever()


if __name__ == '__main__':
    main()
