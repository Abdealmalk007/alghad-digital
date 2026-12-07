# News/catalog isolation audit

Baseline: `7cdedea14ae19ce0cbc1058b945330f122e678ec` (fresh `origin/main`).
Review branch: `codex/news-catalog-isolation`. No production dispatch or merge.

## Reproductions before edits

- `python tests/test_news_catalog_isolation.py`: failed on Windows because
  `en\\index.html` was compared with POSIX allowlist `en/index.html`.
- `python tests/test_top5_shell_refresh.py`: ImportError: `bounds` was imported
  from `refresh_news_pages` instead of its owner `news_fragments`.
- `catalog_platforms.enrich(load_catalog() + [dict(id='qa-fixture', sections=['windows'])])`:
  new record returned `sections=[]`, `platforms=[]`. A verified new program
  disappeared from its declared platform because only hardcoded IDs survived.
- `site-quality.yml` had no `pull_request` event, so its isolation check did
  not protect review branches.
- `build_software_hub.py` and `build_learning.py` called global `build_v8.main()`;
  it traversed every sitemap and rewrote news/home shells during catalog edits.
- `python tests/test_search_identity.py` failed at `/`: the identity generator
  removed its existing block and appended it after later approved-design CSS.
  Metadata values were correct, but unrelated rebuilds reordered the head.
  Replacing the block in place fixes this without regenerating published HTML.

## Published baseline (read only)

Playwright inspected `/`, `/en/`, `/news/`, `/en/news/`,
`/software/windows/`, `/en/software/windows/` at 390 and 1440 CSS pixels.
All 12 had one H1, no horizontal overflow and no loaded broken images.
Email/WhatsApp links exist on home/news; software hub pages do not have them.
Screenshots are saved locally under `../evidence/alghad-*.png`.

Latest Pages build: `built`, commit `7cdedea14ae19ce0cbc1058b945330f122e678ec`,
updated `2026-12-07T06:20:39Z`. Latest observed scheduled news run:
https://github.com/Abdealmalk007/alghad-digital/actions/runs/47690143079
(`success`, created `2026-12-06T19:13:50Z`). Earlier failed run:
https://github.com/Abdealmalk007/alghad-digital/actions/runs/47558284318.
These are separate build/schedule observations, not proof of future cron timing.

Serena, Open Code Review, protech-quality and CodeView were not exposed in this
session. No MCP scan success is claimed. No third-party photos were fetched.

## Implemented boundaries and observed results

- `python tests/test_news_catalog_isolation.py`: PASS for missing AND corrupted
  product/download/release/catalog manifests. Executes feed collectors with mock
  responses, translation, TOP5, prerender and bilingual fragments offline.
  18 changed files are inside the news allowlist. Homepage shells outside news
  and TOP5 fragments are byte-equivalent as text; all other files are SHA-256 checked.
  Total source outage returns exit 2 and preserves the prior JSON/JS snapshots.
- `python tests/test_catalog_refresh.py`: PASS. Unchanged catalog: zero writes.
  Unapproved entry: zero writes. Dummy Windows app: exactly eight intended outputs,
  no news changes and no relative reordering of existing cards. Duplicate IDs,
  invalid platform, string approval flag and malformed JSON are rejected with zero
  output changes. Fixtures are only in disposable copies, never public content.
  Article rebuild changed 26 allowed outputs; arcade rebuild changed three allowed
  outputs. ProTech dummy addition changed exactly six allowed outputs, preserved
  existing order, and succeeded with deliberately broken news inputs.
- `python tests/test_content_guards.py`: 3 tests PASS, including valid/broken internal
  links and a stale HTTP 200 response rejected by the deployment verifier.
- `python scripts/check_content_links.py`: 225 existing HTML routes retained;
  4,888 internal destinations valid; all 12 recommended release URLs returned HTTP
  200 via HEAD. No installer was downloaded or executed.
- `python scripts/verify_news_deployment.py --attempts 1`: seven published files
  match local LF-normalized SHA-256. Initial raw Windows comparison failed solely
  because checkout used CRLF; both recorded news timestamps were
  `2026-12-06T19:13:58Z`. The verifier now handles this explicitly.
- `python tests/test_search_identity.py`: PASS, 97 routes and four sitemaps.
- `python tests/test_top5_shell_refresh.py`, `test_industry_heading_refresh.py`,
  `test_news_original_photos.py` (3 tests), `test_v83.py` (96 pages),
  `test_catalog_courses.py` (51 courses), `test_software_hub.py` (100 entries),
  `test_social_links.py`, `test_program_catalog_art.py`: PASS.
- `node tests/universal-share-browser.cjs --static`: 96 routes PASS.
  `node tests/share-download-test.cjs`, `node tests/arcade-routes-test.cjs`: PASS.
  `python scripts/check_priority_seo.py`: ten priority pages PASS.
  `python -m compileall -q scripts tests` and `git diff --check`: PASS.

## Browser scope and limits

The old standalone Chrome suites (`v83-quality-browser.cjs` and
`universal-share-browser.cjs`) failed locally at `CDP timeout Page.enable` before
their interaction checks. This is NOT reported as a suite pass. A separate real
Playwright MCP session successfully exercised 16 local route/viewport cases
(home, news, Windows, gaming, both languages, 390/1440): share dialog opens within
viewport, retains focus, has 12 destinations, and closes with Escape; no horizontal
overflow or page errors. AR/EN mobile menus opened, and the Windows filter returned
one 7-Zip result then restored all 57 cards. Local DOMContentLoaded was 33–331 ms;
these are localhost observations, not Core Web Vitals or a production speed score.

The existing V7 full-regeneration PR workflow remains separate; this audit does not
claim every historical suite passed. No production deployment, merge, Google
indexing submission, new publisher image, or release binary changes were performed.

The failed scheduled run above ended with `cannot pull with rebase: You have
unstaged changes`. Current daily workflow already stages a constrained set; the new
guard additionally rejects untracked writes before commit, and the post-Pages check
verifies the public files rather than treating a rebuild request as deployment proof.
All four cron expressions remain unchanged.

## PR CI follow-up

Initial PR run `47781198769` passed all data/isolation/route/download/SEO steps.
The legacy V7 run `47781198764` exposed a hardcoded preservation baseline
`7c1fb109...`: it demanded the retired ASTOOL beta.5 URL after the approved
beta.8 update already on main. The preservation check now compares generated output
with immutable `HEAD` (the checked-out input), optionally overridden by
`PRESERVATION_BASE`. It still checks route equality, all release link occurrences,
source manifests and brand assets. Local verification passes 50 canonical pages,
124 preserved download occurrences and zero new broken links.

Final code check: `d96f4d9`. Site-quality CI run `47782369605` PASSED, including
the standalone browser suites on Linux. Earlier CI browser evidence includes
`SHARE_BROWSER_PASS cases=92 cards=608 runtimeErrors=0` and
`PROGRAM_ART_BROWSER_PASS 78 images`. Thus the local CDP failure above is retained
as local evidence, while the CI browser result is explicitly successful.

The corrected preservation baseline exposed two real generator regressions:
ASTOOL's existing Portable ZIP `.sha256` link was lost, and the existing Masareef
Plus APK link disappeared from the Arabic program directory. Both are now backed
by shared download metadata. The checksum returned HTTP 200; Masareef's public
GitHub release API confirmed a non-draft v2.0.1 release, `MasareefPlus.apk`,
8,910,637 bytes. No binaries were fetched. There are now 13 recommended download
records, all checked by the successful CI link step. Guard unit tests now total 5.
The ProTech addition test also verifies preservation of ALL existing directory
release links, in addition to card order and file hashes.

Remaining failure: V7 run `47782369581` now passes the preservation stage but
fails `tests/bilingual-test.cjs:51`: expected 12 English product cards, actual 13.
`git show origin/main:assets/products.js` independently confirms 13 products on the
baseline. Local `tests/two-actions-test.cjs:13` has the same stale expected count.
These historical full-template suites have not been migrated as part of the scoped
content update path; the draft PR is not represented as an all-green release.
Serena/Open Code Review/protech-quality/CodeView remain unavailable. No generated
HTML or news snapshots changed in the delivered branch.
