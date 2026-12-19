#!/usr/bin/env python3
"""Builds the static site: content/*.html (with a small header) + template -> site/."""
import html, pathlib, re, shutil, sys

ROOT = pathlib.Path(__file__).parent
SITE = ROOT / "site"
NAV = [("index", "Home"), ("install", "Install"), ("images", "Images"), ("cli", "CLI"), ("first-project", "First project"), ("ci", "CI/CD"),
       ("editor", "Editor"), ("learn", "Learn"), ("status", "Status"), ("security", "Security"), ("community", "Community")]
UPDATED = "2026-12-19"

TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} - Rattle tools (unofficial)</title>
<meta name="description" content="{description}">
<link rel="stylesheet" href="{base}style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site">
  <div class="wrap">
    <a class="brand" href="{base}index.html">rattle-tools <span>unofficial</span></a>
    <nav aria-label="Main">{nav}</nav>
  </div>
</header>
<div class="banner" role="note"><div class="wrap">Unofficial community project, not affiliated with Anthropic. Rattle is a research preview and is not security audited. Nothing here is production ready.</div></div>
<main id="main" class="wrap">
{body}
</main>
<footer class="site"><div class="wrap">
  <p>Last updated {updated}. Content is licensed Apache-2.0. Rattle and AnTT are Copyright 2026 Anthropic PBC (Apache-2.0); see
  <a href="https://github.com/anthropics/rattle">the upstream repository</a>.
  <a href="https://github.com/rattle-tools/rattle-docs">Edit this site on GitHub</a>.</p>
</div></footer>
</body>
</html>
"""

def parse(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\ntitle: (.+)\ndescription: (.+)\n---\n", text)
    if not m:
        sys.exit(f"{path}: missing front matter (title, description)")
    return m.group(1), m.group(2), text[m.end():]

def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()
    shutil.copy(ROOT / "static" / "style.css", SITE / "style.css")
    for src in sorted((ROOT / "content").glob("*.html")):
        name = src.stem
        title, desc, body = parse(src)
        nav = "".join(
            f'<a href="{n}.html"{" aria-current=\"page\"" if n == name else ""}>{label}</a>' for n, label in NAV)
        out = TEMPLATE.format(title=html.escape(title), description=html.escape(desc, quote=True), base="",
                              nav=nav, body=body, updated=UPDATED)
        (SITE / f"{name}.html").write_text(out, encoding="utf-8")
    (SITE / ".nojekyll").write_text("")
    print(f"built {len(list(SITE.glob('*.html')))} pages")

if __name__ == "__main__":
    main()
