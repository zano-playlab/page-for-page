"""Lending a page to a tablet: what is given out, what is not, and that it ends."""
import contextlib
import hashlib
import http.client
import io
import os
import re
import sys
import tempfile
import time
import unittest
from unittest import mock
import urllib.parse

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "page-for-page")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import lending
import sources

PAGE = '<!doctype html><html lang="ja"><title>ランプ</title><p>ランプは九時に消えた。</p></html>'


def ask(url, method="GET", **headers):
    place = urllib.parse.urlsplit(url)
    line = http.client.HTTPConnection(place.hostname, place.port, timeout=5)
    line.request(method, place.path, headers={k.replace("_", "-"): v for k, v in headers.items()})
    answer = line.getresponse()
    body = answer.read()
    line.close()
    return answer.status, dict(answer.getheaders()), body


class Lending(unittest.TestCase):
    def setUp(self):
        self.place = tempfile.TemporaryDirectory()
        self.addCleanup(self.place.cleanup)
        self.folder = os.path.join(self.place.name, "lamp-ja")
        os.mkdir(self.folder)
        self.file = os.path.join(self.folder, "lamp-ja.html")
        with open(self.file, "w", encoding="utf-8") as f:
            f.write(PAGE)
        with open(os.path.join(self.folder, "book.json"), "w", encoding="utf-8") as f:
            f.write("{}")
        self.urls = []

    def tearDown(self):
        for url in self.urls:
            with contextlib.redirect_stdout(io.StringIO()):
                lending.stop(url)

    def lend(self, target=None, **more):
        out = io.StringIO()
        # These tests use loopback. Discovering the runner's LAN can block on DNS.
        with contextlib.redirect_stdout(out), mock.patch.object(lending, "addresses", return_value=[]):
            lending.lend(target or self.folder, address="127.0.0.1", window=False, **more)
        url = re.search(r"http://\S+/", out.getvalue()).group()
        self.urls.append(url)
        return url, out.getvalue()

    def test_only_this_page(self):
        url, said = self.lend()
        status, headers, body = ask(url)
        self.assertEqual((status, body.decode()), (200, PAGE))
        self.assertTrue(headers["Content-Type"].startswith("text/html"))
        self.assertEqual(ask(url, "HEAD")[0::2], (200, b""))
        self.assertEqual(ask(url, If_Modified_Since=headers["Last-Modified"])[0], 304)
        root = url[:url.index("/", 7)]
        for path in ("/", "/x/", "/book.json", "/lamp-ja.html"):
            self.assertEqual(ask(root + path)[0], 404, path)
        for path in ("book.json", "../book.json", "lamp-ja.html", "x"):
            self.assertEqual(ask(url + path)[0], 404, path)
        self.assertIn("same Wi-Fi", said)

    def test_the_file_itself(self):
        self.assertEqual(ask(self.lend(self.file)[0])[2].decode(), PAGE)

    def test_window_with_the_code(self):
        url, _ = self.lend()
        sheet = ask(url + "code")[2].decode()
        self.assertIn('lang="ja"', sheet)
        self.assertIn("同じWi-Fi", sheet)
        self.assertIn(url, sheet)
        with lending.Loan(self.file, "127.0.0.1", "secret", 0) as loan:                   # the window and the button are for this computer alone
            guest = object.__new__(lending.Lender)
            guest.server, guest.client_address = loan, ("192.168.1.77", 50000)
            self.assertFalse(guest.at_home())
            guest.client_address = ("127.0.0.1", 50000)
            self.assertTrue(guest.at_home())

    def test_ends_when_told(self):
        url, _ = self.lend()
        with contextlib.redirect_stdout(io.StringIO()) as out:
            lending.stop(url)
            time.sleep(0.6)
            lending.stop(url)
        self.assertIn("no longer works", out.getvalue())
        self.assertIn("ended already", out.getvalue())

    def test_ends_by_itself(self):
        # The loan clock starts before the child interpreter starts. Allow for a cold macOS runner.
        seconds = 60 if sys.platform == "darwin" and os.environ.get("GITHUB_ACTIONS") else 1.5
        deadline = time.monotonic() + seconds
        url, _ = self.lend(hours=seconds / 3600)
        self.assertEqual(ask(url)[0], 200)
        time.sleep(max(0, deadline + 1 - time.monotonic()))
        self.assertIsNone(lending.ask(url, "HEAD"))

    def test_refusals(self):
        empty = os.path.join(self.place.name, "empty")
        os.mkdir(empty)
        for wrong in (lambda: lending.lend(empty), lambda: lending.lend(os.path.join(self.folder, "book.json")), lambda: lending.lend(self.folder, hours=0), lambda: lending.stop("http://example.com/")):
            self.assertRaises(sources.Refuse, wrong)
        with mock.patch.object(lending, "addresses", return_value=[]):
            self.assertRaises(sources.Refuse, lending.lend, self.folder)

    def test_words(self):
        self.assertTrue(all(len(w) == 5 and "{}" in w[2] for w in lending.SAY.values()))
        self.assertEqual(lending.words_of("zh-TW"), lending.SAY["zh-hant"])
        self.assertEqual(lending.words_of("pt-BR"), lending.SAY["pt"])
        self.assertEqual(lending.words_of("sw"), lending.SAY["en"])


class Code(unittest.TestCase):
    def test_pattern(self):
        """The same pattern python-qrcode makes, read correctly by Apple Vision; the fingerprint keeps it that way."""
        rows = lending.code("http://192.168.1.23:50211/h7Kq2xPz/")
        self.assertEqual(len(rows), 29)
        self.assertEqual(hashlib.sha256("".join(str(v) for row in rows for v in row).encode()).hexdigest(), "41017d28ef4b976be833d2329f67012af674043125103a51116f121b72395db4")

    def test_sizes(self):
        self.assertEqual([len(lending.code("a" * n)) for n in (17, 18, 32, 33, 53, 54, 78, 79, 106)], [21, 25, 25, 29, 29, 33, 33, 37, 37])
        self.assertRaises(ValueError, lending.code, "a" * 107)


if __name__ == "__main__":
    unittest.main()
