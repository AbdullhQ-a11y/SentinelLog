"""Loopback-only console. All routes are explicit."""
import json
import sqlite3
from storage import history
import argparse
from watch import Watch
import threading
import webbrowser
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from core import LIMIT, report

ROOT = Path(__file__).resolve().parent
STATIC = {'/': ('index.html', 'text/html'), '/ui.js': ('ui.js', 'text/javascript'),
          '/ui.css': ('ui.css', 'text/css')}


class Handler(BaseHTTPRequestHandler):
    timeout = 10

    def log_message(self, *args):
        pass

    def send(self, data, status=200, mime='application/json'):
        if not isinstance(data, bytes):
            data = json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'none'; script-src 'self'; "
                         "style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(data)

    def handle_request(self):
        host = '%s:%d' % self.server.server_address
        if self.headers.get('Host') != host:
            return self.send({}, 403)
        try:
            if self.command == 'GET':
                if self.path.startswith('/live/') and getattr(self.server, 'watch', None):
                    return self.send(self.server.watch.read(self.path[6:]))
                if self.path == '/history':
                    return self.send(history())
                if self.path.startswith('/case/'):
                    return self.send(history(number=int(self.path[6:])))
                if self.path in STATIC:
                    name, mime = STATIC[self.path]
                    return self.send((ROOT / name).read_bytes(), mime=mime)
                if self.path in ('/windows', '/linux'):
                    name = 'windows.xml' if self.path == '/windows' else 'linux.txt'
                    return self.send(report((ROOT / 'samples' / name).read_bytes()))
                if self.path == '/incident':
                    return self.send(report((ROOT / 'samples/incident.txt').read_bytes()))
                if self.path in ('/login', '/practice'):
                    return self.send(report((ROOT / 'samples' / (self.path[1:]+'.log')).read_bytes()))
            else:
                if (self.headers.get('Origin') != 'http://'+host or
                        self.headers.get('Content-Type') != 'application/octet-stream'):
                    return self.send({}, 403)
                size = int(self.headers.get('Content-Length', '0'))
                if not 0 < size <= (12 * LIMIT if self.path == '/save' else LIMIT):
                    return self.send({'error': 'Choose a nonempty file up to 4 MiB.'}, 413)
                if self.path == '/save':
                    case = json.loads(self.rfile.read(size))
                    if not isinstance(case, dict) or not isinstance(case.get('name'), str) or not isinstance(case.get('events'), list):
                        raise ValueError
                    return self.send(history(case))
                if self.path == '/import':
                    return self.send(report(self.rfile.read(size)))
            self.send({}, 404)
        except UnicodeError:
            self.send({'error': 'Use UTF-8 text.'}, 422)
        except ValueError:
            self.send({'error': 'Invalid data or file limit exceeded.'}, 422)
        except (OSError, sqlite3.Error):
            self.send({'error': 'Cannot read local file.'}, 500)

    do_GET = do_POST = handle_request


def run(path=None):
    with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
        server.watch = Watch(path) if path else None
        url = 'http://%s:%d/' % server.server_address
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            with_check = HTTPConnection(*server.server_address, timeout=4)
            with_check.request('GET', '/')
            assert with_check.getresponse().status == 200
            with_check.close()
            print('Ready', url, '| Leave this window open. Ctrl+C to stop.', flush=True)
            webbrowser.open(url + ('#watch' if path else ''))
            while worker.is_alive():
                worker.join(.5)
        except KeyboardInterrupt:
            pass
        finally:
            server.shutdown()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("--watch", type=Path)
    run(parser.parse_args().watch)

