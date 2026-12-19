#!/usr/bin/env python3
"""Checks the built site: structure, internal links, and (with --external) external links.
Usage: python3 tests/check_site.py [--external]"""
import pathlib, re, sys, urllib.request, urllib.error
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor

SITE = pathlib.Path(__file__).resolve().parent.parent / "site"

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids, self.h1, self.title, self._t = [], set(), 0, "", False
        self.imgs_without_alt = 0
        self.lang = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html": self.lang = a.get("lang")
        if tag == "h1": self.h1 += 1
        if tag == "title": self._t = True
        if tag == "a" and "href" in a: self.links.append(a["href"])
        if "id" in a: self.ids.add(a["id"])
        if tag == "img" and not a.get("alt"): self.imgs_without_alt += 1
    def handle_endtag(self, tag):
        if tag == "title": self._t = False
    def handle_data(self, d):
        if self._t: self.title += d

errors, external = [], set()
pages = {p.name: p for p in sorted(SITE.glob("*.html"))}
parsed = {}
for name, path in pages.items():
    pg = Page(); pg.feed(path.read_text(encoding="utf-8")); parsed[name] = pg
    if pg.lang != "en": errors.append(f"{name}: missing lang=en")
    if pg.h1 != 1: errors.append(f"{name}: expected exactly one h1, found {pg.h1}")
    if not pg.title.strip(): errors.append(f"{name}: empty title")
    if pg.imgs_without_alt: errors.append(f"{name}: image without alt")
    import re as _re  # leftover template placeholders such as @SIZE@ must never be published
    if _re.search(r"@(?!RATTLE_HOME@)[A-Z][A-Z0-9_]+@", open(path, encoding="utf-8").read()): errors.append(f"{name}: unreplaced @PLACEHOLDER@")
for name, pg in parsed.items():
    for href in pg.links:
        if href.startswith(("http://", "https://")):
            external.add(href.split("#")[0]); continue
        if href.startswith("#"):
            if href[1:] not in pg.ids: errors.append(f"{name}: missing anchor {href}")
            continue
        target, _, frag = href.partition("#")
        if target not in pages: errors.append(f"{name}: broken internal link {href}")
        elif frag and frag not in parsed[target].ids: errors.append(f"{name}: missing anchor {href}")
print(f"{len(pages)} pages, {sum(len(p.links) for p in parsed.values())} links, {len(external)} distinct external")

if "--external" in sys.argv:
    def check(url):
        for method in ("HEAD", "GET"):
            try:
                req = urllib.request.Request(url, method=method, headers={"User-Agent": "rattle-docs-linkcheck"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    return url, r.status
            except urllib.error.HTTPError as e:
                if method == "GET": return url, e.code
            except Exception as e:
                if method == "GET": return url, str(e)
        return url, "error"
    with ThreadPoolExecutor(8) as ex:
        for url, status in ex.map(check, sorted(external)):
            if status != 200: errors.append(f"external {url}: {status}")
for e in errors: print("FAIL", e)
print("OK" if not errors else f"{len(errors)} problem(s)")
sys.exit(1 if errors else 0)
