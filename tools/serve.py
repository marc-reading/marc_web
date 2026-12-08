#!/usr/bin/env python3
"""Local preview server that behaves like GitHub Pages.

    python3 tools/serve.py          # then open http://localhost:8000/

Unlike `python3 -m http.server`, this serves /about from about.html
(URLs without .html) and shows 404.html for pages that do not exist.
"""
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def end_headers(self):
        # always fetch fresh files while previewing, so edits show on a normal refresh
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def send_head(self):
        path = self.translate_path(self.path)
        clean = self.path.split('?')[0].split('#')[0]

        # /contact/ -> /contact (the live site's 404 page does the same in the browser)
        if clean != '/' and clean.endswith('/') and not os.path.isdir(path) \
                and os.path.isfile(path.rstrip('/') + '.html'):
            self.send_response(301)
            self.send_header('Location', clean.rstrip('/') + self.path[len(clean):])
            self.end_headers()
            return None

        if not os.path.exists(path) and os.path.isfile(path + '.html'):
            self.path = self.path.split('?')[0].split('#')[0] + '.html'
        elif not os.path.exists(path):
            return self.not_found()

        return super().send_head()

    def not_found(self):
        page = os.path.join(ROOT, '404.html')
        if not os.path.isfile(page):
            self.send_error(404)
            return None

        body = open(page, 'rb')
        self.send_response(404)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(os.fstat(body.fileno()).st_size))
        self.end_headers()
        return body


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print('Serving MARC website at http://localhost:%d/' % port)
    ThreadingHTTPServer(('', port), Handler).serve_forever()
