# ALGHAD DIGITAL Free Software Hub
Offline build: python scripts/build_software_hub.py
Validation: python tests/test_software_hub.py
Sources: assets/tools.json + assets/tools/vendor/SOURCES.json (legacy Windows, unchanged), assets/software-hub/seed-verified.json (additional entries). The single generated catalog.json is the normalized public index. Existing Windows route remains canonical.
The hub has its own sitemap /software/sitemap.xml, declared in robots.txt and preserved by the old SEO generator. It is deliberately outside the daily news generation pipeline; no news fetch, translation, cron or publishing settings were modified.
Publisher artwork is stored locally with source URL and SHA-256. Text monograms are labeled where an authentic project icon could not be confirmed; no third-party sponsor artwork is intentionally used. Licenses with no confirmed SPDX identification are marked publisher terms; verify the license before redistribution. Stars are a dated snapshot, not live. Android entries are not asserted exclusive to non-Play stores. No installers are mirrored.
Rebuild and commit only hub assets and pages when updating the catalog. A dated source check is not a malware scan or a guarantee of continuing link availability.
