#!/usr/bin/env python3
"""Offline checks for the FractiSI public site; no network or dependencies."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
from xml.etree import ElementTree
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
PAGES = ("index.html", "fractiai.html", "404.html")
ORIGIN = "https://fractisi.com"
SOURCE = re.compile(r"^https://github\.com/FractiAI/[A-Za-z0-9_.-]+$")
class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.ids = []
        self.links = []
        self.tags = Counter()
        self.canonical = []
        self.sources = []
        self.categories = []
        self.options = []
        self.lang = ""
        self.in_catalog = False
        self.in_option = None
        self.feed((ROOT / path).read_text(encoding="utf-8"))
        self.close()
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags[tag] += 1
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "html":
            self.lang = a.get("lang", "")
        if tag in ("link", "a") and "href" in a:
            self.links.append(a["href"])
        if tag in ("script", "img") and "src" in a:
            self.links.append(a["src"])
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical.append(a["href"])
        if tag == "li" and "data-category" in a:
            self.in_catalog = True
            self.categories.append(a["data-category"])
        if tag == "a" and self.in_catalog:
            self.sources.append(a.get("href", ""))
        if tag == "option":
            self.in_option = a.get("value", None)
            self.option_text = ""
    def handle_data(self, data):
        if hasattr(self, "option_text"):
            self.option_text += data
    def handle_endtag(self, tag):
        if tag == "li":
            self.in_catalog = False
        if tag == "option" and hasattr(self, "option_text"):
            self.options.append(self.option_text.strip() if self.in_option is None else self.in_option)
            del self.option_text

def main():
    pages = {name: Page(name) for name in PAGES}
    errors = []
    def check(cond, message):
        if not cond:
            errors.append(message)
    for name, page in pages.items():
        check(page.lang == "en", f"{name}: missing lang")
        check(page.tags["h1"] == 1, f"{name}: expected one h1")
        check(page.tags["main"] == 1, f"{name}: expected one main")
        check(len(set(page.ids)) == len(page.ids), f"{name}: duplicate ID")
        if name != "404.html":
            expected = ORIGIN + ("/" if name == "index.html" else "/" + name)
            check(page.canonical == [expected], f"{name}: incorrect canonical")
        for link in page.links:
            u = urlsplit(link)
            if u.scheme or u.netloc:
                continue
            raw = unquote(u.path)
            target = ((ROOT / raw.lstrip("/")) if raw.startswith("/") else ((ROOT / name).parent / raw)).resolve() if raw else ROOT / name
            if target.is_dir():
                target /= "index.html"
            check(target.is_relative_to(ROOT), f"{name}: path outside site: {link}")
            check(target.is_file(), f"{name}: missing link: {link}")
            if u.fragment and target.name in pages:
                check(unquote(u.fragment) in pages[target.name].ids, f"{name}: missing anchor: {link}")
    history = pages["fractiai.html"]
    check(len(history.sources) == 100, f"expected 100 catalog entries, got {len(history.sources)}")
    check(len({url.lower() for url in history.sources}) == len(history.sources), "duplicate source URLs")
    check(all(SOURCE.fullmatch(url) for url in history.sources), "invalid source URL")
    check(set(history.categories) == set(history.options) - {""}, "category filters do not match catalog")
    check(len(history.categories) == len(history.sources), "source/category count differs")
    check((ROOT / "CNAME").read_text().strip() == "fractisi.com", "CNAME mismatch")
    sitemap = ElementTree.parse(ROOT / "sitemap.xml").getroot()
    urls = [el.text for el in sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    check(set(urls) == {ORIGIN + "/", ORIGIN + "/fractiai.html"}, "sitemap mismatch")
    check("Sitemap: " + ORIGIN + "/sitemap.xml" in (ROOT / "robots.txt").read_text(), "robots sitemap missing")
    if errors:
        print("\n".join(f"FAIL: {error}" for error in errors), file=sys.stderr)
        return 1
    print(f"PASS: {len(pages)} pages; {len(history.sources)} unique source links; {len(set(history.categories))} categories; local paths, anchors, metadata, and domain.")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
