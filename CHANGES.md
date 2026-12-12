# Changes

Recent work on the site, newest first. Commit hashes refer to `main`.

## 2026-12-10

### Blog: charts and diagrams in posts (5f490ad)
- Posts can hold up to two visuals. A post marks the spot with
  `<figure data-visual="SLUG-1"></figure>` and the visual lives in
  `posts/visuals/SLUG-1.json`.
- Two kinds: **chart** (horizontal bars, one to three series, numbers from one linked
  source) and **diagram** (three to six steps of a process, steps done by a person marked).
- `tools/visuals.py` renders them as plain HTML and CSS (no images, no scripts); the
  plain-text version of the post gets the same data as a table or list.
- `tools/check_site.py` validates visuals; with `--fetch-sources` it confirms every chart
  number appears on its source page.
- `tools/screenshot_post.py SLUG` takes desktop and phone screenshots of a built post
  (written to the system temp folder, never the repo) so the weekly run can look before
  publishing.
- `posts/_WEEKLY.md`, `_BRIEF.md` and `_TOPICS.md` updated with the rules for visuals.
- Chart and diagram styles added to `styles.css`; every page rebuilt.

### Sample post: What AI-ready data means for a 30-person company (5f490ad)
- New post at `/blog/what-ai-ready-data-means/`, the first to use a chart and a diagram
  (`posts/visuals/what-ai-ready-data-means-1.json`, `-2.json`).
- Added to the blog index, sitemap and `llms.txt`.

### Email logo asset (85dadcc)
- `assets/logo-email.png` (256x228, transparent): a PNG copy of the logo for email
  signatures, because Gmail does not show SVG. Outreach emails link to
  https://www.aidaconsulting.ca/assets/logo-email.png.

### Earlier the same day
- Human / Machine switch as a floating pill, with a text-only machine view (6a65fe5, 321d21f).
- Plain-text versions of every page for AI agents, and `llms.txt` (3c058ff).
- Dark theme removed; the light look is used for everyone (afcf1bf).
