# Weekly check: safety comparison + cost calculator (movebacktoafrica.com)

Two pages share the same 17 cities in 8 countries (Ghana, Kenya, Nigeria, Rwanda, Senegal, Côte d'Ivoire, Uganda, Tanzania):
- Safety comparison: `guides/safest-african-countries-for-women-over-60.html`, built from `_source/pages/article-safety-60.html` (city data in the `<script>` at the bottom: `K` = country facts, `C` = city facts and scores) and its FAQ in `_source/build.py`.
- Cost calculator: `cost-of-living-in-africa.html`. The live page is the frozen copy `_source/frozen/cost-of-living-in-africa.html`, and its data is `_source/cost-calculator.js` (`D` = monthly costs, `R` = visa and entry rules, `BLURB`, `UP` = upfront rent).

## What to check each week
1. U.S. State Department travel advisory level and date for all 8 countries (travel.state.gov), plus any city-level changes: Nigeria's state list (Lagos, Rivers outside Port Harcourt), Rwanda's 10 km DRC border rule (Rubavu), Kenya's Level 4 areas.
2. Health events that drive advisories (Ebola, cholera, etc.): CDC, WHO, Africa CDC. Kenya was due to be declared Ebola-free on Dec 23, 2026; Uganda's Level 4 (Ebola) may be lowered.
3. Residency and entry rules quoted on either page: Ghana Right of Abode and e-visa, Kenya Class K and eTA, Rwanda assured-income permit, Tanzania Class C retirees, Senegal 90 days visa-free, Côte d'Ivoire e-visa, Uganda e-visa, Nigeria visa.
4. Cost figures: change only for a big, well-sourced move (for example a currency crash or rent jump above about 15%). Otherwise leave them.

## Rules
- Only change something when an official or reliable current source shows it changed. Never guess or invent figures, dates or names.
- When a country's advisory level changes, update `lv`, `lvt` and the city `safe` notes for that country, and rethink its safety scores (1 to 5). A city scoring 1 drops to the bottom automatically.
- Update the "Checked <date>" line in `article-safety-60.html` and the sitemap lastmod for the guide whenever you change the page.
- The calculator is frozen during Ada's Facebook ad test. If a calculator fact is now wrong, fix it in `_source/cost-calculator.js` AND bump its `?v=` date in `_source/frozen/cost-of-living-in-africa.html`; do not change the page layout.
- Plain, friendly English, no em dashes.

## Publish
1. `python3 _source/build.py`
2. Copy `_source/site/` over the top folder, then delete `_source/site/`.
3. Check `git diff --stat`: only the guide, calculator files, `_source/` sources, `sitemap.xml` and `guides/index.html` should change.
4. If the guide is on `main`, commit "Safety + calculator: weekly check (DATE)" and push to `main`. If the guide is not on `main` yet, commit to branch `safety-comparison-women-60` instead.
5. If nothing changed, commit nothing.
