# FractiSI public website

Official 2027 research presence at https://fractisi.com. Static HTML, CSS, and JavaScript, deployed from main using GitHub Pages. No analytics, remote dependencies, or build step.

## Start here

| Path | Purpose |
| --- | --- |
| index.html | Research questions, agenda, evidence and collaboration |
| fractiai.html | Single-page historical guide and 100-source catalog |
| assets/site.css | Shared design system and responsive styles |
| assets/catalog.js | Progressive search and category filtering |
| tests/catalog.test.cjs | Dependency-free filter regression tests |
| tests/rendered_site.py | Real Chrome viewport, keyboard, filter, and no-JS QA |
| tools/check_site.py | Deterministic offline structural and provenance checks |
| AGENTS.md | Agent workflow, research and publishing standards |
| CNAME | Custom domain; do not modify independently |

## Development

```sh
python3 tools/check_site.py
node --check assets/catalog.js
node tests/catalog.test.cjs
python3 -m http.server 8000
```

When Chrome and ChromeDriver are installed, run `python3 tests/rendered_site.py` for six real viewport tests and a no-JavaScript check. CI runs this on a pinned Ubuntu runner and retains screenshots for 7 days.

Open localhost:8000/ and /fractiai.html; check responsive widths, keyboard navigation and search/filter behavior. Static HTML remains usable without JavaScript. See [website work order](https://github.com/FractiSI/FractiSI/issues/2).

Use a scoped issue, independent branch, evidence-bearing pull request, and post-merge Pages/HTTPS verification. Do not publish private information or unsubstantiated scientific claims. Historical links point to upstream FractiAI repositories, not private preservation copies.
