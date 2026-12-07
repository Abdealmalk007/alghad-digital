# Home / Our software UI review — 2026-12-07

Branch: `codex/home-programs-ui`. Started from freshly fetched `origin/main`
`7cdedea14ae19ce0cbc1058b945330f122e678ec`. This change does not depend on PR #5.
No production deployment or merge was requested or performed. Email setup was cancelled;
the existing address and WhatsApp destinations remain intact.

## Scope and observed baseline

- Four pages: `/`, `/en/`, `/programs/`, `/en/programs/`.
- Both directories already contain all 13 approved ProTech programs in the same order.
  There was no Windows/Android filter. The third-party software library is a separate section.
- At 390px, the English homepage hero started at y=391 beneath wrapping navigation.
  It now starts at y=256 with the same navigation links in a scrollable row.
- Large card artwork and spacing delayed access to actions. Download, details and
  sharing had competing visual treatments. Card text and release notes are retained in full.

## Changes

- Scoped `assets/home-programs.css` reduces top/section spacing, gives descriptions
  a 16px / 1.7 reading rhythm, contains artwork at 160px without cropping, and anchors
  card actions at the bottom. Downloads are primary, sharing and details secondary.
- Native labelled platform selector combines with the existing search and availability
  checkbox. Default is all 13 programs. Filtering hides cards in place; it never sorts.
  Platform facts come from `assets/products.js`, including multi-platform programs.
- `python scripts/ui_refinement.py` updates only the four target HTML files. The same
  function is already used by the existing generator. No full-site/news generator is
  required for this UI change. Unknown program IDs fail closed.
- Preserve existing anchor links when refreshing UI. The former refinement pass could
  rewrite `/#downloads` into `/programs/`; the regression test caught this before delivery.
- Extend the existing Site interaction workflow to PRs with the focused tests. News cron
  and publishing workflow are unchanged. Two existing tests now accept valid extra card
  attributes and normalize Windows path separators respectively.

## Verification

Commands run successfully (Python 3.14 / Node 24 locally; existing CI uses Python 3.12 / Node 22):

```sh
python scripts/ui_refinement.py
python tests/test_home_programs_ui.py
node tests/program-directory-filter-test.cjs
node --check assets/program-directory.js
python tests/test_v83.py
python tests/test_program_catalog_art.py
node tests/universal-share-browser.cjs --static
python scripts/check_priority_seo.py
python tests/test_news_catalog_isolation.py
git diff --check
```

- `HOME_PROGRAMS_UI_PASS`: idempotent generation; all existing hrefs, complete card
  contents/order, section ID order and homepage news fragments unchanged; invalid ID rejected.
  `UI_BASE_REF=origin/main` can explicitly compare generation with the pre-change baseline.
- `PROGRAM_FILTER_PASS`: all/Windows/Android, combined availability, Arabic normalization,
  no-results and reset/focus states, stable order.
- `V83_STATIC_PASS pages=96 tiles=226`, `PROGRAM_CATALOG_ART_PASS 13`,
  `SHARE_STATIC_PASS routes=96`, `PRIORITY_SEO_PASS pages=10`.
- `NEWS_ISOLATION_PASS`: existing news-only builders complete in a temporary copy with
  broken product and release files; writes stay within the existing news page allowlist.
- Actual Playwright MCP: 4 routes × 5 widths (320,390,768,1024,1440) × 2 themes = 40 cases.
  One H1, no horizontal document overflow, no broken loaded images, zero runtime errors.
  All 13 cards visible initially. Windows/Android counts match catalog facts in each case;
  empty results and reset tested. Additional keyboard select, share open/Escape, mobile
  menu open/Escape checks passed. First-row action bottoms align within 1px at 1440px in
  both languages/themes. No downloads were executed or messages sent.
- No-JavaScript browser checks: all 13 cards remain visible in both directories; the inactive toolbar stays hidden.
- CodeView local-rules review: approve, no findings; medium risk reflects diff size and CI edit.
- ProTech Quality on a copied source set under `E:\ProTech\QA\alghad-ui-polish-20261207`:
  Ruff 0 findings; Biome 0 errors/warnings (3 informational template-string suggestions);
  Bandit 11 LOW notices for test assertions and shell-free `git show` subprocess use,
  no MEDIUM/HIGH findings. Sources under C: and Reports were rejected by its path policy
  before the successful scan. No automatic healing was used.
- Serena and Open Code Review `scan_directory` are not exposed in this session; they
  could not be run. Actual source inspection, CodeView, ProTech Quality and tests were used.

Reports: `E:\ProTech\Tools\CodeQualityStack\Reports\alghad-ui-polish-20261207-d4cc22d0c8ee-auto.json`.
Existing historical V7 workflow may have separate baseline expectations; its result is
reported separately on the PR, not represented by these focused checks.

## Before / after

All screenshots are real local browser captures, 900px tall, light theme, optional analytics
declined in both sets. Card views use the same first-card scroll target. No image retouching.

[Open the full comparison gallery](ui-review/comparison.html).

| Page / width | Before | After |
| --- | --- | --- |
| Arabic home 390 | [before](ui-review/before-390-home.png) | [after](ui-review/after-390-home.png) |
| Arabic home 1440 | [before](ui-review/before-1440-home.png) | [after](ui-review/after-1440-home.png) |
| English home 390 | [before](ui-review/before-390-en.png) | [after](ui-review/after-390-en.png) |
| English home 1440 | [before](ui-review/before-1440-en.png) | [after](ui-review/after-1440-en.png) |
| Arabic programs 390 | [before](ui-review/before-390-programs.png) | [after](ui-review/after-390-programs.png) |
| Arabic programs 1440 | [before](ui-review/before-1440-programs.png) | [after](ui-review/after-1440-programs.png) |
| English programs 390 | [before](ui-review/before-390-en-programs.png) | [after](ui-review/after-390-en-programs.png) |
| English programs 1440 | [before](ui-review/before-1440-en-programs.png) | [after](ui-review/after-1440-en-programs.png) |

## Review and rollback

Preview with `python -m http.server 8768 --bind 127.0.0.1`, then open the four routes.
Check the complete catalog, each platform, combined search and availability, reset,
keyboard navigation, sharing, both themes, email/WhatsApp and original logo glow.
Revert this PR's commits to roll back; no data migration or external configuration exists.
