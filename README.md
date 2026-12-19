# rattle-docs

Source of the website for the unofficial community Rattle tools. Not affiliated with Anthropic.

The site is plain HTML in `content/` (each file starts with `title` and `description` front matter),
rendered with a shared template by `build.py` into `site/`. There are no runtime dependencies beyond
Python 3.

```sh
python3 build.py                       # writes site/
python3 tests/check_site.py            # structure + internal links
python3 tests/check_site.py --external # also checks every external link
python3 -m http.server -d site 8000    # preview
```

Rules for content: do not copy upstream's documentation, link to it (pinned to a commit). State what
was tested and what was not; the Status page must match `rattle-toolchain/docs/validation.md`.
Pushes to `main` deploy through GitHub Pages; changes go through pull requests.

License: Apache-2.0.
