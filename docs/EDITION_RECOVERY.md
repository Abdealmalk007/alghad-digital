# Daily edition and recovery

The five existing GitHub schedules target 07:30, 08:00, 08:17, 10:47 and 14:13 in Riyadh. A schedule is a request, never proof of publication. On 29 December 2026 the 04:30 UTC event reached the guard at 15:54 Riyadh (run 52524848079). The 30 December edition was manually dispatched (52709975544).

## Decision and evidence

1. Planning reads current main with read-only credentials and compares the general feed clock to the Riyadh cutoff. Concurrent runs share one queue. A manual dispatch is an intentional refresh.
2. If due, collect feeds, translate, build TOP 5, check coverage and render. Daily rendering uses prerender_home --news-only and refresh_news_pages. Both homepage paths use home_hub and home_front_news. Rebuild the search index before allowing a commit. No article, translation or timestamp should be manufactured to satisfy freshness.
3. Full generation also runs build_v7, which invokes build_v8. The V8 generator owns navigation and calls static_controls for stable sharing and theme controls. Keep generated editorial fragments separate from the catalog. Only enable a verified public Store URL through config/microsoft-store-releases.json. Keep Joho no Todai disabled.
4. If main advances, discard the runner output and let the next guard reassess. Do not force push or rebase generated fragments. A same-day schedule compares 18 deployed files with normalized repository bytes. A timeout or service error fails the check without requesting Pages. Two failed probes ending in a mismatch or 404 can enter recovery. Recovery only requests a build of the current verified revision and checks again. Check the Actions summary for verification time and news digest. This is a confirmation time, not a claimed Pages deployment timestamp.
5. If no run arrives, this workflow cannot wake itself. An independent read-only cloud monitor can compare the public edition to 07:30 and alert the maintainer after 08:20. Reuse the existing monitor if available. Do not configure dispatch credentials, a new scheduler or paid services without approval.

## Release and rollback

Review the PR against current main, especially newly published news, catalog inputs and Windows ISO links. If main moved, rebuild affected fragments on a fresh branch and review the diff. Require both PR checks and owner approval. After merge, confirm the Pages deployment for the merge revision and run python scripts/verify_news_deployment.py against a clean checkout of that revision. Check both homepages and program links. If the code regresses, revert the merge in a new PR, retaining newer editions and ISO metadata. Resolve generated files by regenerating from current data. Never reset shared history or deploy an old snapshot over newer downloads.
