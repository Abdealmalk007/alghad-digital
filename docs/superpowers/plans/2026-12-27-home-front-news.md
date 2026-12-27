# Homepage News Implementation Plan
> **For agentic workers:** Use superpowers:executing-plans to implement this plan task-by-task.
**Goal:** Add compact bilingual homepage stories, refreshed automatically from the existing news payload.
**Architecture:** Render static semantic HTML in home_front_news.py, insert/refresh only a marked fragment in each home page and integrate the full-site and news-only generators; scoped responsive CSS. No backend or new feed.
**Tech Stack:** Python stdlib, HTML, CSS, Playwright.
**Spec:** docs/superpowers/specs/2026-12-27-home-front-news-design.md
## Global constraints
No source link substitution, no unapproved original images, no product or existing news changes, no publication before preview approval.
## Review focus
Missing or stale stories; cross-topic duplicates; unsafe URLs; bilingual full rebuild and daily refresh; small screen overflow.
- [ ] Add tests for safe unique fresh selections, idempotent refresh, and original content preservation.
- [ ] Implement fragment, styles, build hooks; update the offline news-isolation test.
- [ ] Run source tests and browser captures at desktop/mobile in each language; prepare local review patch.
