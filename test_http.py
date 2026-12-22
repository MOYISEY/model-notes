"""Defensive contract tests on a temporary loopback server; no model or web access."""
import http.client
import json
import socket
import threading
import unittest
from unittest.mock import patch

import server


class LocalHTTPTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = server.MODEL
        server.MODEL = None
        cls.httpd = server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        cls.port = cls.httpd.server_address[1]
        cls.host = f"127.0.0.1:{cls.port}"
        cls.localhost = f"localhost:{cls.port}"
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join(timeout=5)
        server.MODEL = cls.model

    def request(self, method, path, headers=(), body=b""):
        # skip_host enables explicit testing of absent and duplicate headers.
        client = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
        try:
            client.putrequest(method, path, skip_host=True)
            for key, value in headers:
                client.putheader(key, value)
            client.endheaders(body)
            with client.getresponse() as response:
                return response.status, response.headers, response.read()
        finally:
            client.close()

    def post(self, body, host=None, origin=None, content_type="application/json", extra=()):
        headers = [("Host", host or self.host), ("Content-Length", str(len(body))),
                   ("Content-Type", content_type)]
        if origin is not None:
            headers.append(("Origin", origin))
        return self.request("POST", "/review", headers + list(extra), body)

    def test_local_browser_and_cli(self):
        payload = json.dumps({"spot": "C", "answer": "Учебный ответ"}).encode()
        for host in (self.host, self.localhost):
            with self.subTest(host=host):
                self.assertEqual(self.request("GET", "/", [("Host", host)])[0], 200)
                status, headers, body = self.request("HEAD", "/app.js", [("Host", host)])
                self.assertEqual(status, 200)
                self.assertEqual(body, b"")
                self.assertGreater(int(headers["Content-Length"]), 0)
                for origin in (None, "http://" + host):
                    status, headers, body = self.post(payload, host, origin)
                    self.assertEqual(status, 200)
                    self.assertEqual(json.loads(body), {"status": "unavailable", "noteId": None})
                    self.assertIsNone(headers["Access-Control-Allow-Origin"])

    def test_wrong_missing_duplicate_host_is_forbidden(self):
        cases = [
            [], [("Host", "foreign.invalid")], [("Host", "127.0.0.1")],
            [("Host", f"localhost:{self.port + 1}")],
            [("Host", self.host), ("Host", "foreign.invalid")],
            [("Host", self.host), ("Host", self.host)],
        ]
        for headers in cases:
            for method in ("GET", "HEAD"):
                with self.subTest(method=method, headers=headers):
                    self.assertEqual(self.request(method, "/", headers)[0], 403)
        with patch("server.review") as review:
            self.assertEqual(self.post(b'{}', host="foreign.invalid", origin="http://foreign.invalid")[0], 403)
            review.assert_not_called()

    def test_untrusted_origin_is_rejected_before_inference(self):
        payload = b'{"spot":"A","answer":"study answer"}'
        foreign = ("http://foreign.invalid", "null", "https://" + self.host,
                   "http://" + self.localhost, f"http://127.0.0.1:{self.port + 1}")
        with patch("server.review") as review:
            for origin in foreign:
                with self.subTest(origin=origin):
                    status, headers, body = self.post(payload, origin=origin)
                    self.assertEqual(status, 403)
                    self.assertEqual(json.loads(body), {"error": "forbidden_origin"})
                    self.assertIsNone(headers["Access-Control-Allow-Origin"])
            self.assertEqual(self.post(payload, origin="http://" + self.host,
                                      extra=[("Origin", "http://" + self.host)])[0], 403)
            review.assert_not_called()

    def test_invalid_json_and_shape_are_rejected_before_inference(self):
        payloads = [b"", b"{", b"\xff", b"[]", b"null", b'"string"', b'{"spot":"Z","answer":"x"}',
                    b'{"spot":5,"answer":"x"}', b'{"spot":"A","answer":8}', b'{"spot":"A"}',
                    b'{"spot":"A","answer":" "}', json.dumps({"spot":"A","answer":"x"*221}).encode()]
        with patch("server.review") as review:
            for body in payloads:
                with self.subTest(body=body[:60]):
                    status, _, data = self.post(body)
                    self.assertEqual(status, 400)
                    self.assertEqual(json.loads(data), {"error":"invalid_request"})
            self.assertEqual(self.post(b"{}", content_type="text/plain")[0], 400)
            review.assert_not_called()

    def test_invalid_message_framing_is_rejected_before_inference(self):
        host = [("Host", self.host), ("Content-Type", "application/json")]
        with patch("server.review") as review:
            for extra in ([], [("Content-Length", "0")], [("Content-Length", "4096")],
                          [("Content-Length", "not-a-number")],
                          [("Content-Length", "1"), ("Content-Length", "1")],
                          [("Content-Length", "1"), ("Transfer-Encoding", "chunked")],
                          [("Content-Length", "1"), ("Content-Type", "application/json")]):
                with self.subTest(extra=extra):
                    self.assertEqual(self.request("POST", "/review", host + extra)[0], 400)
            # A client can close its write side early. The valid JSON prefix
            # must not be mistaken for a complete declared body.
            payload = b'{"spot":"A","answer":"study answer"}'
            with socket.create_connection(("127.0.0.1", self.port), timeout=3) as conn:
                conn.sendall(
                    f"POST /review HTTP/1.0\r\nHost: {self.host}\r\n"
                    f"Content-Type: application/json\r\nContent-Length: {len(payload)+10}\r\n\r\n".encode()
                    + payload
                )
                conn.shutdown(socket.SHUT_WR)
                response = b""
                while chunk := conn.recv(4096):
                    response += chunk
            self.assertIn(b" 400 ", response.split(b"\r\n", 1)[0])
            review.assert_not_called()

    def test_static_allowlist_and_response_headers(self):
        for path in ("/.git/config", "/.env", "/server.py", "/../server.py", "/%2e%2e/server.py",
                     "/.local/model/model.onnx", "/requirements.txt", "/qa/audit-cases.json", "/review"):
            with self.subTest(path=path):
                status, headers, body = self.request("GET", path, [("Host", self.host)])
                self.assertEqual(status, 404)
                self.assertEqual(json.loads(body), {"error": "not_found"})
                self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
                self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])
                self.assertEqual(headers["Cache-Control"], "no-store")
        for path in ("/", "/app.js", "/notes.json", "/model-notes-framework.glb"):
            status, headers, _ = self.request("GET", path, [("Host", self.host)])
            self.assertEqual(status, 200)
            self.assertIsNone(headers["Access-Control-Allow-Origin"])


if __name__ == "__main__":
    unittest.main()
