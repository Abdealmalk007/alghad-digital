# Alghad Digital SEO playbook

Project-local installations from Corey Haines' Marketing Skills, pinned to commit
`7f27586ad939437a79600c5643278073cdbc089d`. See MARKETINGSKILLS-LICENSE.txt.
Automatic checks implement selected on-site rules in first-party Python; they
do not execute upstream scripts, install packages, or send data to vendors.

- Begin with seo-audit for indexability and reciprocal Arabic/English signals.
- Use schema for accurate page types, the Arabic site name and program entities.
- Run `python scripts/check_priority_seo.py`, `python scripts/test_seo.py`,
  and `python scripts/seo_inventory.py --check` after SEO edits.
- Read Search Console from the existing site connection via read methods only.
  Measure queries by page, using complete periods. Missing rows do not prove no ranking.
- Never infer that passing a static check means Google indexed or ranked a page.
  Do not submit sitemaps, buy links, exchange secrets or publish generated content
  from these rules.
