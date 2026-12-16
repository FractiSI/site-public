# AGENTS.md — FractiSI public website

## Purpose and scope

This public repository serves https://fractisi.com via GitHub Pages from the root of main. Maintain a precise, attractive, accessible, reproducible research presence for the 2027 FractiSI iteration. Keep the historical FractiAI source trail complete and attributable. Do not imply scientific validation, operational readiness, legal incorporation, funding, or achieved superintelligence without cited evidence and owner review.

## Start here

- `index.html`: homepage, research directions, evidence practice, historical entry point and contact.
- `assets/site.css`, `assets/catalog.js`: shared styles and progressively enhanced filtering.
- `tools/check_site.py`, `tests/catalog.test.cjs`: offline structural and filter regression tests. Run `python3 tools/check_site.py && node tests/catalog.test.cjs` before a PR.
- `fractiai.html`: dedicated historical index, thematic pathways and searchable source links. The original upstream repositories remain authoritative.
- [FractiSI/FractiSI](https://github.com/FractiSI/FractiSI): public work-order and coordination queue.
- [FractiAI source repositories](https://github.com/FractiAI): read-only historical provenance.
- [Private archive ledger](https://github.com/FractiSI/fractiai-archive): owner-access preservation controls; do not copy sensitive contents into this site.

## Workflow for Daniel, Pru, and agents

1. Open or link a scoped issue with owner, outcome, non-goals, source references, milestone sequence and acceptance tests.
2. Inspect current main, relevant docs, and existing PRs. Use an independent branch; do not commit unreviewed changes directly to main.
3. Make a focused site change. Prefer progressive enhancement and static HTML/CSS/JS; do not introduce frameworks or analytics without clear value, privacy assessment and owner agreement.
4. Test locally with `python3 -m http.server 8000` from the repo root. Open both pages; validate navigation, keyboard access, content hierarchy, layout at 320/768/1440px, search/category filters and no-JavaScript behavior.
5. Validate HTML structure, internal links and data consistency; check source URLs against GitHub, verify external claims from original evidence. Do not run archived third-party code or scrape credentials.
6. Submit a PR containing a summary, screenshots or visual notes, test outcomes, known limitations, evidence/source links, and rollback plan. Request owner review for publication-sensitive changes.
7. After merge, verify the Pages deployment, the exact content/URL, custom-domain routing and HTTPS. Never change DNS, email, billing, access, or credentials without explicit authorization.

## Content and design standards

- FractiSI = the 2027 iteration; FractiAI = historical predecessor through 2026. Preserve names and exact source links. Distinguish archive inventory from verified mirrors.
- Research evidence hierarchy: proposal → operational artifact → fixture result → independent replication → established claim. Do not upgrade a claim silently.
- Preserve technical nuance, provenance, limitations and appropriate baselines. Prefer primary repositories and reproducible artifacts.
- Design for readability: clear headings, visible focus, responsive layouts, high contrast, no motion required for comprehension. Keep the shared identity coherent across all pages.
- Avoid redundant marketing copy, fake testimonials, invented metrics, or unnecessary third-party scripts.
- Protect privacy: no credentials, private drafts, private archive contents or personal details in commits, comments, metadata, or website files.
- Keep pages fast: no external runtime dependencies; optimize images if added, use dimensions and useful alt text. Use semantic markup.
- Keep GitHub Pages rooted at main. Keep the custom domain fractisi.com; coordinate any CNAME/DNS changes with owners.

## Acceptance checklist for long-horizon work

- [ ] Scope and owner clearly recorded in issue/PR.
- [ ] Source verification and change list recorded.
- [ ] Local desktop/mobile/keyboard testing performed.
- [ ] Internal links and historical catalog verified.
- [ ] No unrelated config or secrets; no surprise dependencies.
- [ ] Documented tests, screenshots or visual notes, limitations, remediation.
- [ ] Deployment and post-merge HTTPS verification.
- [ ] Handoff: issue/PR URL, exact commit(s), next steps and blockers.

If blocked, report what failed, the affected repository/path, evidence, what remains unverified, and the smallest safe recovery step. Never report an action as completed merely because it was planned or initiated.
