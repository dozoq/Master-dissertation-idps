import socket
import select
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn
import requests


class ProxyHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"[{self.client_address[0]}] {format % args}")

    def do_CONNECT(self):
        target_host, target_port = self.path.split(":")
        target_port = int(target_port)
        self.log_message("CONNECT to %s:%d", target_host, target_port)

        try:
            # Połączenie TCP do serwera docelowego
            remote_socket = socket.create_connection((target_host, target_port))
            self.send_response(200, "Connection Established")
            self.end_headers()

            # Ustaw opcjonalnie TCP_NODELAY
            remote_socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            self.connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

            # Przekazywanie danych (tunelowanie TCP)
            sockets = [self.connection, remote_socket]
            while True:
                r, _, _ = select.select(sockets, [], [])
                if self.connection in r:
                    data = self.connection.recv(8192)
                    if not data:
                        break
                    remote_socket.sendall(data)
                if remote_socket in r:
                    data = remote_socket.recv(8192)
                    if not data:
                        break
                    self.connection.sendall(data)
        except Exception as e:
            self.send_error(500, f"CONNECT error: {e}")
            self.log_message("CONNECT failed: %s", e)

    def do_GET(self):
        self.log_message("GET %s", self.path)
        try:
            response = requests.get(self.path, headers=self.headers, timeout=10)
            self.send_response(response.status_code)
            for key, value in response.headers.items():
                if key.lower() not in [
                    "content-encoding",
                    "transfer-encoding",
                    "content-length",
                ]:
                    self.send_header(key, value)
            self.end_headers()
            self.wfile.write(response.content)
        except Exception as e:
            self.send_error(500, f"GET error: {e}")
            self.log_message("GET failed: %s", e)

    def do_POST(self):
        self.log_message("POST %s", self.path)
        content_length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_length)
        self.log_message("POST data: %s", post_data.decode(errors="replace"))

        try:
            response = requests.post(
                self.path, headers=self.headers, data=post_data, timeout=10
            )
            self.send_response(response.status_code)
            for key, value in response.headers.items():
                if key.lower() not in [
                    "content-encoding",
                    "transfer-encoding",
                    "content-length",
                ]:
                    self.send_header(key, value)
            self.end_headers()
            self.wfile.write(response.content)
        except Exception as e:
            self.send_error(500, f"POST error: {e}")
            self.log_message("POST failed: %s", e)


class ThreadingHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True


def run_proxy(port=8888):
    server_address = ("", port)
    httpd = ThreadingHTTPServer(server_address, ProxyHandler)
    print(f"[+] Proxy działa na porcie {port}")
    httpd.serve_forever()


if __name__ == "__main__":
    run_proxy()
