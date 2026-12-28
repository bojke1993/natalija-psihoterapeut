# -*- coding: utf-8 -*-
"""Lokalni server za site/ koji, kao Netlify, prihvata adrese bez .html
(/tekstovi -> tekstovi.html) i vraća 404.html ako postoji.

    python serve.py            # http://localhost:8080
    python serve.py 9000       # drugi port
"""
import os, sys, http.server, functools

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site')


class Handler(http.server.SimpleHTTPRequestHandler):
    def send_head(self):
        path, _, query = self.path.partition('?')
        local = self.translate_path(path)
        if not os.path.exists(local) and not path.endswith('/') and os.path.isfile(local + '.html'):
            self.path = path + '.html' + ('?' + query if query else '')
        return super().send_head()


if __name__ == '__main__':
    try:  # Windows konzola (cp1252) ne ume da ispiše č/ć/ž iz forme
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    handler = functools.partial(Handler, directory=ROOT)
    with http.server.ThreadingHTTPServer(('127.0.0.1', port), handler) as httpd:
        print('Sajt radi na http://localhost:%d  (Ctrl+C za gasenje)' % port)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
