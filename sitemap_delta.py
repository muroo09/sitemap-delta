"""Sitemap Delta | Offline sitemap regression detector | MIT

Usage: python3 sitemap_delta.py old.xml new.xml
       python3 sitemap_delta.py old.xml new.xml --json
       python3 sitemap_delta.py --self-test

Compares URL sets from local XML urlsets, not sitemap indexes. Detects removed,
added and duplicated URLs plus changes to lastmod. A removal or duplicate
in the new snapshot returns 1; input errors return 2; otherwise returns 0.
No HTTP requests, no external dependencies, no site modifications.

Technical note: Treat sitemaps as a deployment contract. Comparing snapshots
before release catches accidental route removals without crawling a live site.
Exact URLs are used deliberately: changes in scheme, case or slashes should
be visible, not silently normalized. lastmod changes are informational, not
proof that content really changed. Sitemap availability and indexing still
require separate live verification.

Teknik not: Sitemap dosyalarını yayın sözleşmesi gibi ele alın. İki yerel XML
dosyasını karşılaştırmak, yayın öncesi yanlışlıkla kaybolan URL'leri tespit eder.
Araç canlı siteyi taramaz; URL'leri ve lastmod alanlarını oldukları gibi kıyaslar.
İndeks dosyaları ilk sürümün kapsamında değildir.

Maintained by Murat Sönmez, Toolivoz founder.
GitHub: https://github.com/muroo09
Web: https://toolivoz.com
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import unittest
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
MAX_BYTES = 52_428_800
MAX_URLS = 50_000


def parse(data: bytes):
    if len(data) > MAX_BYTES:
        raise ValueError("XML exceeds 50 MiB")
    # Require UTF-8 and reject DTD/entity declarations before XML parsing.
    text = data.decode("utf-8-sig")
    if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
        raise ValueError("DTD and entity declarations are not supported")
    root = ET.fromstring(text)
    if root.tag != NS + "urlset":
        raise ValueError("expected a sitemap 0.9 urlset (not a sitemap index)")
    urls, counts = {}, Counter()
    for index, entry in enumerate(root.findall(NS + "url")):
        if index >= MAX_URLS:
            raise ValueError("sitemap exceeds 50,000 URLs")
        locs = entry.findall(NS + "loc")
        if len(locs) != 1 or not locs[0].text:
            raise ValueError("each url must have one non-empty loc")
        loc = locs[0].text.strip()
        parsed = urlsplit(loc)
        if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.fragment or parsed.username or parsed.password:
            raise ValueError(f"invalid absolute HTTP(S) URL: {loc!r}")
        counts[loc] += 1
        urls.setdefault(loc, (entry.findtext(NS + "lastmod") or "").strip())
    return urls, {url: count for url, count in sorted(counts.items()) if count > 1}


def read(path):
    with Path(path).open("rb") as f:
        return parse(f.read(MAX_BYTES + 1))


def compare(old, new):
    a, ad = old
    b, bd = new
    return {
        "added": sorted(b.keys() - a.keys()),
        "removed": sorted(a.keys() - b.keys()),
        "lastmod_changed": [{"url": url, "old": a[url], "new": b[url]} for url in sorted(a.keys() & b.keys()) if a[url] != b[url]],
        "old_duplicates": ad,
        "new_duplicates": bd,
        "old_unique": len(a),
        "new_unique": len(b),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Compare local XML sitemap snapshots.")
    parser.add_argument("old", nargs="?")
    parser.add_argument("new", nargs="?")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
        return int(not result.wasSuccessful())
    if not args.old or not args.new:
        parser.error("provide old.xml and new.xml or --self-test")
    try:
        report = compare(read(args.old), read(args.new))
    except (OSError, ValueError, ET.ParseError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"Unique URLs: {report['old_unique']} -> {report['new_unique']}")
        for category in ("added", "removed", "lastmod_changed", "old_duplicates", "new_duplicates"):
            print(f"{category}: {len(report[category])}")
            for item in report[category]:
                print(" ", item)
    return int(bool(report["removed"] or report["new_duplicates"]))


def sample(entries):
    return ('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(f"<url><loc>{url}</loc><lastmod>{date}</lastmod></url>" for url, date in entries)
            + "</urlset>").encode()


class Tests(unittest.TestCase):
    def test_delta(self):
        old = parse(sample([("https://e.test/a", "2020-01-01"), ("https://e.test/b", "")]))
        new = parse(sample([("https://e.test/a", "2020-01-02"), ("https://e.test/c", "")]))
        report = compare(old, new)
        self.assertEqual(report["added"], ["https://e.test/c"])
        self.assertEqual(report["removed"], ["https://e.test/b"])
        self.assertEqual(report["lastmod_changed"][0]["url"], "https://e.test/a")

    def test_duplicate(self):
        report = parse(sample([("https://e.test/a", ""), ("https://e.test/a", "")]))
        self.assertEqual(report[1], {"https://e.test/a": 2})

    def test_non_http_url(self):
        with self.assertRaises(ValueError):
            parse(sample([("ftp://e.test/a", "")]))

    def test_dtd(self):
        with self.assertRaises(ValueError):
            parse(b"<!DOCTYPE urlset><urlset/>")

    def test_index(self):
        with self.assertRaises(ValueError):
            parse(b'<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"/>')

    def test_empty(self):
        self.assertEqual(parse(sample([])), ({}, {}))


if __name__ == "__main__":
    sys.exit(main())
