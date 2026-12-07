# Weekly job board update (movebacktoafrica.com/jobs)

The job board is built from `_source/jobs.json`. Edit only that file for job changes.

## Rules for listings
- Only jobs **posted within the last 6 months** and **still open** (deadline not passed, no "closed" / "no longer accepting" notice).
- Every listing needs a working link to the posting and a posting date you actually saw on a page. If you can't confirm the date or that it's open, leave it out.
- Remove listings whose deadline has passed, that show as closed, or that are now older than 6 months.
- Aim for 12–20 listings across the three sections:
  1. "International development jobs in Africa" (UN agencies, NGOs, foundations, development banks; e.g. unjobnet.org country pages, ReliefWeb, UNICEF/UNDP job sites, Devex, Impactpool)
  2. "Remote jobs you can do from Africa" (remote roles open to people living in African countries)
  3. "Remote jobs open worldwide" (remote, anywhere-in-the-world roles that can hire someone living in Africa)
- Include LinkedIn-sourced jobs only when the posting date can be confirmed (LinkedIn pages often can't be fetched; the board already has LinkedIn search links).
- Prefer variety: different countries (Nigeria, Ghana, Kenya, South Africa, Rwanda, Senegal, etc.), levels and fields. Keep a nursing/health role if one is available.
- No scams: skip anything asking applicants to pay, with no real employer named, or on WhatsApp/gmail only.
- Never invent pay, dates or details. Write "Pay not listed" when pay isn't stated.

## Fields
`posted` (e.g. "Posted Dec 4, 2026"), `location`, `pay_or_deadline` (pay if stated, otherwise the closing date), `employer`, `title`, `summary` (one or two plain sentences; mention pay currency when the posting says it), `links` (label + url).
Update `checked_on` (e.g. "December 13, 2026") and `checked_on_iso` (e.g. "2026-12-13").

## Writing style
Plain, friendly English. No em dashes. Don't use Ada's full name.

## Publish
1. `python3 _source/build.py`
2. Copy `_source/site/` over the top folder, then delete `_source/site/`.
3. Check `git diff --stat`: only `jobs/index.html`, `sitemap.xml`, `_source/jobs.json` (and CSS version hashes if styles changed) should change.
4. Commit "Job board: weekly update (DATE)" and push to `main`. GitHub Pages publishes it.
