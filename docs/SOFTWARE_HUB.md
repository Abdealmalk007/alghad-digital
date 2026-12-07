# ALGHAD DIGITAL Free Software Hub
Offline build: python scripts/build_software_hub.py
The default now refreshes only changed catalog fragments. `--full-site` explicitly
opts into the legacy broad rebuild. See [the content guide](ADDING_CONTENT_AR.md).
Validation: python tests/test_software_hub.py
Sources: assets/tools.json + assets/tools/vendor/SOURCES.json (legacy Windows, unchanged), assets/software-hub/seed-verified.json (additional entries). The single generated catalog.json is the normalized public index. Existing Windows route remains canonical.
The hub has its own sitemap /software/sitemap.xml, declared in robots.txt and preserved by the old SEO generator. It is deliberately outside the daily news generation pipeline; no news fetch, translation, cron or publishing settings were modified.
Publisher artwork is stored locally with source URL and SHA-256. Text monograms are labeled where an authentic project icon could not be confirmed; no third-party sponsor artwork is intentionally used. Licenses with no confirmed SPDX identification are marked publisher terms; verify the license before redistribution. Stars are a dated snapshot, not live. Android entries are not asserted exclusive to non-Play stores. No installers are mirrored.
Rebuild and commit only hub assets and pages when updating the catalog. A dated source check is not a malware scan or a guarantee of continuing link availability.

## V8.1 - platform audit and free learning
- scripts/catalog_platforms.py: explicit OS membership. Desktop, CLI and documented runtime support count; browser-only or phone-control capability does not imply native Android support. Linux ISO distributions are listed separately from tools. Windows full directory is /software/windows/; original /free-windows-tools/ stays accessible.
- Platform popularity is an editorial ordering of recognizable products followed by available GitHub stars. It is not measured global market share or download ranking. GitHub section uses descending measured repository stars; missing data goes last. legacy-github.json stores dated official API results. All stars are snapshots.
- courses-seed.json: 24 curated free learning resources in 12 specialties. Official publisher links returned HTTP 200 on 2026-11-30. Free content is distinct from optional paid credentials, compute, subscriptions and account requirements.
- Sources: https://www.7-zip.org/download.html (console Linux/macOS); https://www.freedownloadmanager.org/download.htm (four platforms); https://www.ventoy.net/en/doc_start.html (Windows/Linux host); https://kdeconnect.kde.org/download.html (Windows/macOS/Android/Linux); https://github.com/louislam/uptime-kuma/wiki (runtime); https://github.com/open-webui/open-webui (Windows/Linux/macOS).
- Offline rebuild: python scripts/build_software_hub.py; test python tests/test_catalog_courses.py, python tests/test_software_hub.py, python tests/test_v8.py, node tests/v8-browser.cjs. No news workflow schedule change.

## V8.2 Windows consolidation and Linux migration
The full Windows directory includes a compact Microsoft download panel sourced from scripts/software_sources.py; the eight existing CDN URLs and legacy windows-office pages are preserved. Linux includes five additional distributions and migration guides with anchor links to the canonical cards. MX Linux uses the official project SourceForge listing (linked by MX Linux); direct Windows fetch of mxlinux.org returned 403. No compatibility with original Windows/macOS applications is implied. Publisher artwork is recorded with its source and checksum.
