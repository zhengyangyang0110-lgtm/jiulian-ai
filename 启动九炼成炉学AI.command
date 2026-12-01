#!/bin/zsh
cd "${0:A:h}/jiulian" || exit 1
exec python3 -u - <<'PY'
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from pathlib import Path
import webbrowser
class Site(SimpleHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if not Path(path).suffix and not Path(self.translate_path(path)).is_file():
            self.path = '/index.html'
        super().do_GET()
server = ThreadingHTTPServer(('127.0.0.1', 0), Site)
url = f'http://127.0.0.1:{server.server_port}/'
print('九炼成炉学AI', url, flush=True)
webbrowser.open(url)
server.serve_forever()
PY
