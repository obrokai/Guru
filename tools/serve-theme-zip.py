"""Serve one theme zip to the logged-in live admin tab, so it can be installed
without any password (used since 1.4.8, 2026-12-01).

    python3 -I tools/serve-theme-zip.py ~/Guru/guru-theme-v<ver>-<date>-slim.zip

Listens on 127.0.0.1:8765 only, serves only /theme.zip, and only lets
https://www.guruonline.com.hk read it. Then, in the live tab on
/wp-admin/theme-install.php?upload (Mike logged in):
  1. fetch('http://localhost:8765/theme.zip') -> blob
  2. POST FormData(_wpnonce, _wp_http_referer, themezip, install-theme-submit)
     to the form's action (update.php?action=upload-theme)
  3. fetch the "overwrite=update-theme" link from the reply
Stop the server (Ctrl-C / kill) as soon as the install is done.
"""
import http.server, os, sys

FILE = os.path.expanduser(sys.argv[1])
ORIGIN = 'https://www.guruonline.com.hk'


class H(http.server.BaseHTTPRequestHandler):
    def cors(self):
        self.send_header('Access-Control-Allow-Origin', ORIGIN)
        self.send_header('Access-Control-Allow-Private-Network', 'true')
        self.send_header('Access-Control-Allow-Methods', 'GET')

    def do_OPTIONS(self):
        self.send_response(204)
        self.cors()
        self.end_headers()

    def do_GET(self):
        if self.path.split('?')[0] != '/theme.zip':
            self.send_response(404)
            self.end_headers()
            return
        with open(FILE, 'rb') as f:
            data = f.read()
        self.send_response(200)
        self.cors()
        self.send_header('Content-Type', 'application/zip')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)


print('serving', FILE, 'on http://localhost:8765/theme.zip', flush=True)
http.server.HTTPServer(('127.0.0.1', 8765), H).serve_forever()
