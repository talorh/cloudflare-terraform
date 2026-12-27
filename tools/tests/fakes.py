"""Stand-ins for the Cloudflare API and for R2's S3 address, so the tests need no account."""

from __future__ import annotations

import hashlib
import json
import re
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, unquote, urlsplit
from xml.sax.saxutils import escape

ACCOUNT = "0123456789abcdef0123456789abcdef"
KEY_ID, SECRET = "test-key", "test-secret"


class Handler(BaseHTTPRequestHandler):
    def reply(self, code: int, body: bytes = b"", **headers: str) -> None:
        self.send_response(code)
        for name, value in {**headers, "Content-Length": str(len(body))}.items():
            self.send_header(name.replace("_", "-"), value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def body(self) -> bytes:
        return self.rfile.read(int(self.headers.get("content-length") or 0))

    def log_message(self, *_: Any) -> None:
        pass


class Cloudflare(Handler):
    """Workers KV namespaces and R2 buckets, with the bucket's lock and lifecycle rules."""

    things: dict[str, dict[str, Any]]
    lists = {"/storage/kv/namespaces": "title", "/r2/buckets": "name"}  # noqa: RUF012 - never changed

    def answer(self, result: Any, code: int = 200) -> None:
        good = code < 400
        errors = [] if good else [{"code": code, "message": "no"}]
        text = json.dumps({"success": good, "errors": errors, "messages": [], "result": result})
        self.reply(code, text.encode(), Content_Type="application/json")

    def handle_any(self) -> None:
        path = urlsplit(self.path).path.removeprefix(f"/accounts/{ACCOUNT}")
        body = json.loads(self.body() or b"{}")
        new = self.lists.get(path)
        if body.get("title") == "refused":
            self.answer(None, 400)
        elif self.command == "POST" and new:
            key = body["name"] if new == "name" else hashlib.md5(body["title"].encode()).hexdigest()
            extra = {"id": key, "supports_url_encoding": True} if new == "title" else {
                "creation_date": "2026-01-01T00:00:00Z", "location": "OC", "storage_class": "Standard",
                "jurisdiction": "default",
            }  # fmt: skip
            self.things[f"{path}/{key}"] = {**body, **extra}
            self.answer(self.things[f"{path}/{key}"])
        elif self.command == "PUT":
            self.things[path] = {**self.things.get(path, {}), **body}
            self.answer(self.things[path])
        elif path in self.lists and self.command == "GET":
            # Every bucket is in the default jurisdiction.
            elsewhere = self.headers.get("cf-r2-jurisdiction", "default") != "default"
            found = [] if elsewhere else [v for k, v in self.things.items() if k.rpartition("/")[0] == path]
            self.answer({"buckets": found} if path == "/r2/buckets" else found)
        elif path not in self.things:
            self.answer(None, 404)
        elif self.command == "DELETE":
            self.answer(self.things.pop(path))
        else:
            self.answer(self.things[path])

    do_GET = do_POST = do_PUT = do_DELETE = handle_any


class Storage(Handler):
    """Enough of S3 for Terraform's state, its lock file, and copies between buckets."""

    objects: dict[str, bytes]
    in_parts: set[str] = set()  # noqa: RUF012 - objects that arrived in parts, which changes their ETag
    failures: list[int] = []  # noqa: RUF012 - codes to answer with first, before it works

    def refuse(self, code: int, name: str) -> None:
        self.reply(code, f"<Error><Code>{name}</Code></Error>".encode(), Content_Type="application/xml")

    def etag(self, path: str) -> str:
        parts = "-2" if path in self.in_parts else ""
        return f'"{hashlib.md5(self.objects[path]).hexdigest()}{parts}"'

    def handle_any(self) -> None:
        url, data = urlsplit(self.path), self.body()
        path = unquote(url.path).strip("/")
        if self.failures:
            self.refuse(self.failures.pop(0), "InternalError")
        elif f"Credential={KEY_ID}/" not in self.headers.get("authorization", ""):
            self.refuse(403, "InvalidAccessKeyId")
        elif "/" not in path:
            self.list(path, {k: v[0] for k, v in parse_qs(url.query).items()})
        elif self.command == "PUT":
            self.put(path, data)
        elif path not in self.objects:
            self.refuse(204 if self.command == "DELETE" else 404, "NoSuchKey")
        elif self.command == "DELETE":
            del self.objects[path]
            self.reply(204)
        else:
            self.reply(200, self.objects[path], ETag=self.etag(path))

    def put(self, path: str, data: bytes) -> None:
        if self.headers.get("if-none-match") == "*" and path in self.objects:
            self.refuse(412, "PreconditionFailed")
            return
        source = unquote(self.headers.get("x-amz-copy-source", "")).strip("/")
        self.objects[path] = self.objects[source] if source else data
        self.reply(200, b"<CopyObjectResult/>" if source else b"", ETag=self.etag(path))

    def list(self, bucket: str, query: dict[str, str]) -> None:
        """Give one key for each page, so the tests cover reading more than one page."""
        names = sorted(k.partition("/")[2] for k in self.objects if k.startswith(f"{bucket}/"))
        names = [n for n in names if n.startswith(query.get("prefix", "")) and n > query.get("continuation-token", "")]
        items = "".join(
            f"<Contents><Key>{escape(n)}</Key><ETag>{escape(self.etag(f'{bucket}/{n}'))}</ETag>"
            f"<Size>{len(self.objects[f'{bucket}/{n}'])}</Size></Contents>"
            for n in names[:1]
        )
        more = f"<NextContinuationToken>{escape(names[0])}</NextContinuationToken>" if len(names) > 1 else ""
        space = 'xmlns="http://s3.amazonaws.com/doc/2006-03-01/"'
        flag = f"<IsTruncated>{'true' if more else 'false'}</IsTruncated>"
        text = f"<ListBucketResult {space}>{flag}{items}{more}</ListBucketResult>"
        self.reply(200, text.encode(), Content_Type="application/xml")

    do_GET = do_HEAD = do_PUT = do_DELETE = handle_any


@contextmanager
def serve(handler: type[BaseHTTPRequestHandler], **state: Any) -> Iterator[str]:
    """Run a stand-in on a free port, and give its address."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), type("Running", (handler,), state))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()


def hide_colours(text: str) -> str:
    return re.sub(r"\x1b\[[0-9;]*m", "", text)
