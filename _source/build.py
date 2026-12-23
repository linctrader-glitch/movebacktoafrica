"""Builds the Build With Ada static site into ./site from the page bodies below."""
import json, os, re, shutil
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "site")
DOMAIN = "https://movebacktoafrica.com"
STAN = "https://stan.store/buildwithada"
WAITLIST_URL = ""  # Stan waitlist link for Earn in Dollars, Live in Africa
WORKBOOK = "https://stan.store/buildwithada/p/how-to-move-back-to-africa"
TIKTOK = "https://www.tiktok.com/@build.withada"
INSTA = "https://www.instagram.com/build.withada/"
FACEBOOK = "https://www.facebook.com/buildwithada/"
SKILLFINDER = "https://theskillfinder.netlify.app/?utm_source=movebacktoafrica&amp;utm_medium=website"

MARK = """<svg viewBox="0 0 34 34" aria-hidden="true"><rect width="34" height="34" rx="6" fill="#1D2B64"/>
<path d="M17 5 29 17 17 29 5 17Z" fill="#E3A72F"/><path d="M17 11 23 17 17 23 11 17Z" fill="#1D2B64"/>
<rect x="15.5" y="15.5" width="3" height="3" fill="#2E6B45"/></svg>"""

STAN_TRACK = r"""<script>
(function () {
  var slug = location.pathname.replace(/^\/+|\/+$/g, "").replace(/\.html$/, "").replace(/\//g, "-") || "home";
  document.querySelectorAll('a[href*="stan.store"]').forEach(function (a) {
    var product = "stan";
    try {
      var u = new URL(a.href);
      var parts = u.pathname.split("/").filter(Boolean);
      if (parts.length) product = parts[parts.length - 1];
      if (!u.searchParams.has("utm_source")) {
        u.searchParams.set("utm_source", "movebacktoafrica");
        u.searchParams.set("utm_medium", "website");
        u.searchParams.set("utm_campaign", slug);
        u.searchParams.set("utm_content", product);
        a.href = u.toString();
      }
    } catch (e) {}
    a.addEventListener("click", function () {
      if (typeof fbq === "function") {
        fbq("trackCustom", "StanClick", { page: slug, product: product });
      }
    });
  });
})();
</script>
"""

PIXEL = """<!-- Meta Pixel Code -->
<script>
!function(f,b,e,v,n,t,s)
{if(f.fbq)return;n=f.fbq=function(){n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)};
if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
n.queue=[];t=b.createElement(e);t.async=!0;
t.src=v;s=b.getElementsByTagName(e)[0];
s.parentNode.insertBefore(t,s)}(window, document,'script',
'https://connect.facebook.net/en_US/fbevents.js');
fbq('init', '1704784206779963');
fbq('track', 'PageView');
</script>
<noscript><img height="1" width="1" style="display:none"
src="https://www.facebook.com/tr?id=1704784206779963&ev=PageView&noscript=1"
/></noscript>
<!-- End Meta Pixel Code -->"""

import hashlib
CSSV = hashlib.md5(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "styles.css"), "rb").read()).hexdigest()[:8]

NAV = [("guides/index.html", "Guides"), ("cost-of-living-in-africa.html", "Calculator"), ("quiz.html", "Quiz"),
       (SKILLFINDER + "&amp;utm_campaign=nav", "Skill Finder"), ("shop.html", "Shop"), ("about.html", "About")]


def responsive(html):
    """Swap each img/*.jpg|png for WebP versions at 600px and 1100px wide, with lazy loading."""
    def rep(m):
        tag, pre, name, ext = m.group(0), m.group(1), m.group(2), m.group(3)
        src = os.path.join(ROOT, "img", f"{name}.{ext}")
        if not os.path.exists(src):
            return tag
        im = Image.open(src)
        if im.mode not in ("RGB", "RGBA"):
            im = im.convert("RGB")
        variants = []
        done = set()
        for w in (300, 600, 1000):
            w = min(w, im.width)
            if w in done:
                continue
            done.add(w)
            out = os.path.join(OUT, "img", f"{name}-{w}.webp")
            if not os.path.exists(out):
                v = im.copy()
                if v.width > w:
                    v = v.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
                v.save(out, "WEBP", quality=66, method=6)
            variants.append(f'{pre}img/{name}-{w}.webp {w}w')
        small = re.search(r'width="(\d+)"', tag) and int(re.search(r'width="(\d+)"', tag).group(1)) <= 150
        sizes = "150px" if small else "(max-width: 860px) 92vw, 560px"
        fallback = variants[0 if small else min(1, len(variants) - 1)].split()[0]
        new = tag.replace(f'src="{pre}img/{name}.{ext}"',
                          f'src="{fallback}" srcset="{", ".join(variants)}" sizes="{sizes}" decoding="async"')
        if "fetchpriority" not in new and "loading=" not in new:
            new = new.replace("<img ", '<img loading="lazy" ', 1)
        return new
    return re.sub(r'<img [^>]*?src="((?:\.\./)*)img/([a-z0-9-]+)\.(jpg|png)"[^>]*>', rep, html)


def page(path, title, description, body, current=None, jsonld=None, image="img/share-home-v2.jpg"):
    depth = path.count("/")
    pre = "../" * depth
    nav = "".join(
        f'<a href="{"" if href.startswith("http") else pre}{href}"{" aria-current=\"page\"" if href == current else ""}>{label}</a>'
        for href, label in NAV)
    url = DOMAIN + "/" + ("" if path == "index.html" else path)
    ld = ""
    if jsonld:
        ld = '<script type="application/ld+json">' + json.dumps(jsonld, ensure_ascii=False) + "</script>"
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMAIN}/{image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&family=DM+Serif+Display&display=swap" rel="stylesheet">
<link rel="icon" href="{pre}favicon.ico" sizes="any">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{pre}apple-touch-icon.png">
<link rel="manifest" href="{pre}site.webmanifest">
<meta name="theme-color" content="#FFFFFF">
<link rel="stylesheet" href="{pre}styles.css?v={CSSV}">
{ld}
{PIXEL}
</head>
<body>
<div class="weave thin" aria-hidden="true"></div>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{pre}index.html">{MARK}<span>Move Back to Africa</span></a>
    <nav class="nav" aria-label="Main">{nav}</nav>
  </div>
</header>
<main>
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div>
      <p><strong>Move Back to Africa</strong><br>Honest planning for the African diaspora going home.<br>Created by Ada Eguzouwa, founder of Build With Ada.</p>
      <p><a href="{STAN}">Shop on Stan</a></p>
      <p class="social">Follow Build With Ada on <a href="{TIKTOK}">TikTok</a>, <a href="{INSTA}">Instagram</a> and <a href="{FACEBOOK}">Facebook</a></p>
    </div>
    <p class="small">The guides and workbooks on this site are general information, not legal, tax, immigration or financial advice. &copy; 2026 Move Back to Africa.</p>
  </div>
</footer>
{STAN_TRACK}</body>
</html>
"""
    html = responsive(html)
    dest = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(html)


def read(name):
    with open(os.path.join(ROOT, "pages", name), encoding="utf-8") as f:
        waitlist = """<form class="wl-form" id="wl-form" novalidate>
      <div class="wl-fields">
        <label class="sr-only" for="wl-name">First name</label>
        <input type="text" id="wl-name" placeholder="First name" autocomplete="given-name" maxlength="80">
        <label class="sr-only" for="wl-email">Email address</label>
        <input type="email" id="wl-email" placeholder="Email address" autocomplete="email" required maxlength="200">
      </div>
      <label class="wl-consent"><input type="checkbox" id="wl-consent"> Yes, email me the training dates and updates from Ada. I can unsubscribe anytime.</label>
      <button type="submit" class="wl-btn" id="wl-submit">Join the Training Waitlist</button>
      <p class="wl-msg" id="wl-msg" role="status" aria-live="polite"></p>
    </form>
    <script src="../firebase-config.js"></script>
    <script type="module" src="../waitlist.js?v=20261201"></script>"""
        return f.read().replace("{STAN}", WORKBOOK).replace("{SKILLFINDER}", SKILLFINDER + "&amp;utm_campaign=home").replace("{WAITLIST}", waitlist)


def job_board():
    """Renders the /jobs job board from jobs.json (the weekly scheduled update edits only that file)."""
    from html import escape as e
    data = json.load(open(os.path.join(ROOT, "jobs.json"), encoding="utf-8"))
    out = [f'''  <section class="jobs-board" id="more-jobs" aria-labelledby="more-jobs-h">
  <p class="kicker">Updated {e(data["checked_on"])}</p>
  <h2 id="more-jobs-h">More jobs you can apply for now</h2>
  <p>Every listing below was posted in the last six months, checked on {e(data["checked_on"])}. Jobs close fast, so open each one to confirm it's still taking applications.</p>
''']
    for sec in data["sections"]:
        if not sec["jobs"]:
            continue
        out.append(f'  <h3>{e(sec["heading"])}</h3>\n  <ul class="jobs-list">\n')
        for j in sec["jobs"]:
            links = "".join(f'<a href="{e(l["url"])}" target="_blank" rel="noopener">{e(l["label"])}</a>' for l in j["links"])
            out.append(f'''    <li>
      <p class="job-meta">{e(j["posted"])} · {e(j["location"])} · <span class="job-pay">{e(j["pay_or_deadline"])}</span></p>
      <p class="job-title"><strong>{e(j["employer"])}</strong> · {e(j["title"])}</p>
      <p>{e(j["summary"])}</p>
      <p class="job-links">{links}</p>
    </li>
''')
        out.append("  </ul>\n")
    out.append(JOB_BOARD_TAIL + "  </section>\n")
    return "".join(out), data

JOB_BOARD_TAIL = """  <h3>Search LinkedIn yourself</h3>
  <p>These links show remote LinkedIn jobs posted in the last 30 days:</p>
  <p class="job-links"><a href="https://www.linkedin.com/jobs/search/?keywords=remote&amp;location=Nigeria&amp;f_TPR=r2592000&amp;f_WT=2" target="_blank" rel="noopener">Nigeria</a><a href="https://www.linkedin.com/jobs/search/?keywords=remote&amp;location=Ghana&amp;f_TPR=r2592000&amp;f_WT=2" target="_blank" rel="noopener">Ghana</a><a href="https://www.linkedin.com/jobs/search/?keywords=remote&amp;location=Kenya&amp;f_TPR=r2592000&amp;f_WT=2" target="_blank" rel="noopener">Kenya</a><a href="https://www.linkedin.com/jobs/search/?keywords=remote&amp;location=South%20Africa&amp;f_TPR=r2592000&amp;f_WT=2" target="_blank" rel="noopener">South Africa</a><a href="https://www.linkedin.com/jobs/search/?keywords=remote%20worldwide&amp;f_TPR=r2592000&amp;f_WT=2" target="_blank" rel="noopener">Worldwide</a></p>
  <p class="job-links"><a href="https://www.unjobnet.org/countries/nigeria" target="_blank" rel="noopener">UN and NGO jobs in Nigeria</a><a href="https://reliefweb.int/jobs" target="_blank" rel="noopener">ReliefWeb development jobs</a><a href="https://weworkremotely.com/100-percent-remote-jobs" target="_blank" rel="noopener">Worldwide remote jobs</a></p>
  <p class="form-note">Never pay a fee to apply for a job. Real employers don't ask for money, and international organisations never do.</p>
"""


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copy(os.path.join(ROOT, "styles.css"), OUT)
    for f in ("cost-calculator.js", "firebase-config.js", "waitlist.js", "email-check.js", "guide-gate.js"):
        shutil.copy(os.path.join(ROOT, f), OUT)
    for f in ("favicon.svg", "favicon.ico", "apple-touch-icon.png", "icon-192.png", "icon-512.png"):
        shutil.copy(os.path.join(ROOT, f), OUT)
    with open(os.path.join(OUT, "site.webmanifest"), "w") as f:
        f.write(json.dumps({"name": "Move Back to Africa", "short_name": "Move Back", "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}], "theme_color": "#1D2B64", "background_color": "#ffffff", "display": "standalone"}))
    shutil.copytree(os.path.join(ROOT, "img"), os.path.join(OUT, "img"))
    shutil.copytree(os.path.join(ROOT, "downloads"), os.path.join(OUT, "downloads"))

    person = {"@context": "https://schema.org", "@type": "Person", "name": "Ada Eguzouwa",
              "jobTitle": "Nurse-turned-agripreneur, founder of Build With Ada and Move Back to Africa",
              "url": DOMAIN, "sameAs": [STAN, TIKTOK, INSTA, FACEBOOK],
              "description": "Nurse-turned-entrepreneur building agribusinesses in Nigeria, including Manna Farms and FarmLog, and helping the African diaspora plan their move or investment back home."}

    page("index.html", "Move Back to Africa | Plan your move home with a checklist, quiz and workbook",
         "Planning to move back to Africa? Get the 2026 checklist, a free readiness quiz and a relocation workbook for the African diaspora, by Ada Eguzouwa.",
         read("home.html"), "index.html", [person, {"@context": "https://schema.org", "@type": "WebSite", "name": "Move Back to Africa", "url": DOMAIN}])
    page("about.html", "About Ada Eguzouwa | Move Back to Africa",
         "Nurse. Farmer. Entrepreneur. Ada Eguzouwa, founder of Manna Farms and FarmLog, helps people reinvent themselves and build wealth in Africa with confidence.",
         read("about.html"), "about.html", person)
    page("shop.html", "Shop: Workbooks and Guides for the African Diaspora | Move Back to Africa",
         "How to Move Back to Africa, a $37 relocation planning workbook for the African diaspora by Ada Eguzouwa, plus guides coming soon.",
         read("shop.html"), "shop.html",
         {"@context": "https://schema.org", "@type": "Product",
          "name": "How to Move Back to Africa: A Relocation Planning Workbook for the African Diaspora",
          "description": "A 55-question readiness checklist and nine worksheets covering income, budget, property, family, health, schooling, papers and your first 90 days.",
          "brand": {"@type": "Brand", "name": "Move Back to Africa"},
          "offers": {"@type": "Offer", "price": "37.00", "priceCurrency": "USD", "url": WORKBOOK,
                     "availability": "https://schema.org/InStock"}}, image="img/cover-move-back.jpg")
    # The Roots Assessment: standalone audit-style quiz page (saves to Firestore leads, source "roots-assessment").
    shutil.copy(os.path.join(ROOT, "quiz.html"), OUT)
    # The calculator page is frozen during the Facebook ad test: same HTML and its own copy of the old stylesheet.
    shutil.copy(os.path.join(ROOT, "frozen", "cost-of-living-in-africa.html"), OUT)
    shutil.copy(os.path.join(ROOT, "calc-legacy.css"), OUT)
    # Private leads dashboard (noindex, not linked anywhere).
    shutil.copy(os.path.join(ROOT, "admin.html"), OUT)
    # Ad landing page (Sam Stoffel-style start page for the calculator).
    shutil.copy(os.path.join(ROOT, "start.html"), OUT)
    # 1:1 offer page ($997 30-day plan, free fit-call form).
    shutil.copy(os.path.join(ROOT, "work-with-ada.html"), OUT)
    page("guides/index.html", "Guides for Moving Back to Africa | Move Back to Africa",
         "Free, honest guides for the African diaspora planning a move or investment back home.",
         read("guides.html"), "guides/index.html")

    faq = [
        ("How much money do I need to move back to Africa?",
         "Plan for at least 12 months of living costs at today's local prices, separate from any building or business money, plus a fund to return abroad if you need to. Build the budget from what people who live there now pay, not prices from your last visit."),
        ("What is the biggest mistake people make when moving back home?",
         "Moving on emotion without an income plan. The second is trusting relatives or caretakers with money and property without independent checks. Many of the biggest losses come from people the returnee trusted, not strangers."),
        ("Should I buy or build a house before I move back?",
         "Not necessarily. Renting first lets you test the city, the commute and daily life before you commit your savings. Put your money into something that earns income first, and build later."),
        ("How do I check land before I buy it from abroad?",
         "Confirm the title at the land registry yourself, not only through the seller or a relative. Use a lawyer and surveyor who are not family, see the land in person or on a live video call you control, and never pay the next stage until you have verified the last one."),
        ("How long should I visit before I move back for good?",
         "Aim for a trial stay of at least three months within the two years before your move, living on a local budget and solving everyday problems yourself, not on holiday."),
        ("Is moving back to Africa a failure?",
         "No. Moving back is a decision, not a retreat. Set a review date six or twelve months in to decide whether to stay, adjust or go back without shame."),
    ]
    article = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": "Moving Back to Africa: The 2026 Checklist",
         "author": {"@type": "Person", "name": "Ada Eguzouwa"}, "datePublished": "2026-11-22",
         "publisher": {"@type": "Organization", "name": "Move Back to Africa"}},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
    faq_html = "".join(f"<dt>{q}</dt><dd>{a}</dd>" for q, a in faq)
    page("guides/moving-back-to-africa-checklist.html",
         "Moving Back to Africa: The 2026 Checklist",
         "An honest checklist for the African diaspora moving back home: income, budget, land and trust, family, health, schooling, papers and your first 30 days.",
         read("article-checklist.html").replace("{FAQ}", faq_html), "guides/index.html", article)

    def guide(slug, headline, description, template, faq, image, date="2026-11-24"):
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "Article", "headline": headline,
             "author": {"@type": "Person", "name": "Ada Eguzouwa"}, "datePublished": date,
             "publisher": {"@type": "Organization", "name": "Move Back to Africa"}},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
        html = read(template).replace("{FAQ}", "".join(f"<dt>{q}</dt><dd>{a}</dd>" for q, a in faq))
        ld["@graph"][0]["image"] = DOMAIN + "/" + image
        page("guides/" + slug, headline, description, html, "guides/index.html", ld, image)

    guide("how-much-does-it-cost-to-move-back-to-africa.html",
          "How Much Does It Really Cost to Move Back to Africa?",
          "How much money do you need to move back to Africa? The four money buckets, the hidden costs and how to work out your own number, by Ada Eguzouwa.",
          "article-cost.html", [
              ("How much money do I need to move back to Africa?",
               "It depends on the city, your family and your income, so there is no single number. Plan for four buckets: the cost of the move, your first 90 days, your monthly living costs, and a safety net of at least 12 months of living costs plus a fund to return abroad if you need to."),
              ("Is it cheaper to live in Africa than in the US, UK or Canada?",
               "Some things are cheaper, such as local food and household help. Others can cost more, such as imported goods, private schools, backup power, cars and private health care. Rents in areas popular with returnees can be high and are often paid one or two years upfront."),
              ("Can I move to Africa with no money?",
               "It is very risky. Without savings or income that continues after you move, any emergency can force you back abroad. Build an income that works from Africa and a 12-month safety net first."),
              ("Should I ship my things or buy them there?",
               "Get shipping quotes that include customs duty and clearing fees, then compare them with local prices. Many returnees find it is cheaper to ship only what matters most and buy the rest locally."),
          ], "img/empty-wallet.jpg")
    guide("are-you-ready-to-move-back-to-africa.html",
          "Are You Ready to Move Back to Africa? 10 Questions to Ask Yourself First",
          "Wanting to move back home is not the same as being ready. Answer these 10 honest questions before you book a one-way ticket to Africa.",
          "article-ready.html", [
              ("How do I know if I am ready to move back to Africa?",
               "You are close to ready when you have income that continues after you move, a budget based on today's local prices, at least 12 months of savings, your family's agreement, a health care plan, the right documents, and a trial stay of at least three months behind you."),
              ("Should I move back to Africa?",
               "Only you can decide, but decide with a plan rather than emotion alone. Answer the 10 questions in this guide honestly and take the free readiness quiz to see which areas need work first."),
              ("How long should I prepare before moving back?",
               "Most people need 12 to 24 months to build income, save a safety net, sort documents and do a trial stay. Moving faster is possible, but the gaps usually show up as stress and lost money later."),
          ], "img/couple-moving-boxes.jpg")
    guide("where-should-i-move-in-africa.html",
          "Where Should I Move in Africa? How to Choose Your Country",
          "How to choose where to live in Africa: 8 things to compare, countries with diaspora citizenship and residency routes, and how to test your choice.",
          "article-where.html", [
              ("Where are Black Americans moving to in Africa?",
               "Ghana is the best-known destination, followed by countries such as Nigeria, Kenya, South Africa, Senegal, Rwanda, Sierra Leone and Benin. The right choice depends on your legal right to stay, income, cost of living, safety, health care, schools, language and community."),
              ("Which African countries offer citizenship to the diaspora?",
               "As of November 2026, Ghana, Sierra Leone, Benin and Guinea-Bissau have special citizenship or return programmes for people of African descent. Ghana also offers the Right of Abode residency status. Ghana paused new diaspora citizenship applications in February 2026 to overhaul the process. Rules change often, so check official government sources before you apply."),
              ("Can an American just move to Africa?",
               "You can visit many African countries easily, but living there long-term needs a residency permit, work permit, Right of Abode or citizenship, depending on the country. Check the immigration rules of the specific country before you plan your move."),
          ], "img/yaounde-monument.jpg")

    guide("moving-back-to-africa-questions-2026.html",
          "Moving Back to Africa in 2026: Your Most-Asked Questions, Answered",
          "Straight answers to the 12 questions people ask most about moving back to Africa in 2026: visas, Ghana citizenship, cost, banking, health care, safety and income.",
          "article-faq-2026.html", [
              ("Can I just move to Africa?",
               "You can visit most African countries easily, but living there long-term needs a legal right to stay: citizenship, a residence or work permit, or a diaspora status such as Ghana's Right of Abode. If you or a parent were born in the country, you may already be a citizen."),
              ("Do Africans need a visa to visit Ghana or Kenya in 2026?",
               "Ghana started a free visa regime for all African passport holders on 25 May 2026; you still apply online for an e-visa but pay no fee. Kenya dropped its eTA for most African countries in July 2025, allowing stays of up to two months, except for Somalia and Libya. These rules are for visits, not for living or working."),
              ("Can I still get Ghanaian citizenship in 2026?",
               "Ghana paused citizenship applications from the historic diaspora in February 2026 to simplify the process and gave no date for reopening. As of November 2026 we found no official notice that applications had resumed. The separate Right of Abode status lets people of African descent live and work in Ghana permanently."),
              ("Which African countries offer citizenship to the diaspora?",
               "Ghana, Sierra Leone, Benin and Guinea-Bissau have special citizenship routes for the historic African diaspora. About 1,213 people received citizenship through them between 2016 and 2026, most in Ghana."),
              ("How can Nigerians abroad open a Nigerian bank account?",
               "Since May 2025, the Non-Resident Bank Verification Number (NRBVN) lets Nigerians abroad, and people who are Nigerian by descent, get a BVN online and open naira and domiciliary accounts with partner banks without travelling home."),
              ("Is it cheaper to live in Nigeria now?",
               "Not necessarily. Food prices and rents have risen sharply, and the naira strengthened by about 10 percent against the dollar between June 2025 and June 2026, so foreign currency buys fewer naira than a year earlier. Budget with today's prices and exchange rate."),
          ], "img/market-aerial.jpg")

    guide("trust-family-with-money-back-home.html",
          "Should You Trust Family to Manage Your Money Back Home?",
          "Investing back home from abroad? Why family money arrangements go wrong, 7 rules to protect your money, and how to say no without breaking the family.",
          "article-family-money.html", [
              ("Should I trust family to manage my money back home?",
               "Trust your family with your love, but don't give anyone, family or not, unchecked control of your money. Give relatives a role such as being your eyes on the ground, and keep payments in a system you control: pay suppliers directly, pay in verified stages and keep documents in your name."),
              ("Why do diaspora projects managed by family fail?",
               "Usually because of the arrangement, not because relatives are bad people: nothing is written down, emergencies put pressure on the money, the relative may not be experienced at managing large sums, and photos are accepted as proof without independent checks."),
              ("How can I invest back home safely from abroad?",
               "Pay suppliers directly from your own account, pay in stages and verify each stage with receipts and a live video call you control, keep land titles and accounts in your name, use at least one independent professional, and visit regularly."),
              ("How do I tell my family I don't want them handling my money?",
               "Make the system the reason, not the person. Explain that you run every project the same way, paying suppliers directly and keeping paperwork in your name, and invite them to be your eyes on the ground. Agree the rules before any money moves."),
          ], "img/ada-laptop.jpg")

    guide("how-will-i-earn-a-living-after-moving-back-to-africa.html",
          "How Will I Earn a Living After I Move Back to Africa?",
          "A nurse-turned-farmer on earning a living after moving back to Africa: your cost of living, six ways to earn remotely, how long your savings last, and what to build long term.",
          "article-earn.html", [
              ("How can I earn money after moving back to Africa?",
               "Six common ways are keeping your current job remotely, applying for a remote role, freelancing for clients abroad, consulting in your field, teaching or training online, and creating a digital product. Choose one and test it while you are still abroad."),
              ("How much income do I need before moving back to Africa?",
               "Start with your monthly cost of living in the city you choose, including family commitments and any bills you will still pay abroad. That total is the income you need to cover."),
              ("How long can I live on savings while I build a business back home?",
               "Set aside moving costs and business money, then divide what is left by your monthly shortfall, which is your costs minus income you can count on. Decide in advance what you will do if you reach the halfway point and income is still below target."),
              ("How do I test a business idea in Africa before moving?",
               "Ask who will buy, at what price and how often. Find out what customers pay today, what it costs to serve them and who will manage the day-to-day work, and use a trial stay to meet customers and test the idea."),
          ], "img/training-audience.jpg")

    guide("safest-african-countries-for-women-over-60.html",
          "Safety and Comfort in 17 African Cities: A Comparison for Women Over 60",
          "Accra, Dakar, Saly, Kigali, Nairobi, Arusha, Zanzibar and 10 more African cities compared on safety, hospitals, calm, residency and English for women over 60. Checked December 2026.",
          "article-safety-60.html", [
              ("What is the safest African city for a woman over 60 to live?",
               "Of the 17 cities compared here, Saly and Dakar in Senegal have the lowest U.S. travel advisory (Level 1), and Kumasi and Accra in Ghana are the easiest all-round choices for English speakers. Safety also depends on the neighbourhood you choose, so visit first."),
              ("Which African city has the best hospitals for retirees?",
               "Of these 17, Nairobi has the strongest private hospitals, led by Aga Khan University Hospital. Kigali, Accra and Lagos also have good private care. Calmer towns usually send serious cases to the capital, so check the drive to the nearest good hospital."),
              ("Is it safe for a single woman to retire in Africa?",
               "Many single women live safely and comfortably in Africa. Choose a city with a low travel advisory, start in a secure building, use a driver you trust, find a community early and do a 2 to 3 month trial stay before you move for good."),
              ("Why are Rubavu, Port Harcourt, Kampala and Jinja at the bottom?",
               "Each scores 1 for safety right now. Rubavu sits on the Congo border, where the U.S. advises against all travel within 10 km. The rest of Rivers State around Port Harcourt is U.S. Level 4. Uganda has been Level 4 since May 2026 because of Ebola, even though its outbreak ended in July. These can change, so check the official advisories."),
          ], "img/city-aerial.jpg", date="2026-12-23")

    # Job board + free email-gated checklist. Short URL for live streams: movebacktoafrica.com/jobs
    board, jobdata = job_board()
    page("jobs/index.html", "Thinking of Moving Back? Explore International Development Jobs in Africa and Remote Jobs",
         "Recent international development jobs in Africa and remote jobs you can do while living in Africa, updated December 2026, plus a free Job Offer Checklist.",
         read("job-pay-guide.html").replace("{JOBBOARD}", board).replace("Updated December 6, 2026", "Updated " + jobdata["checked_on"]), "guides/index.html",
         {"@context": "https://schema.org", "@type": "Article", "headline": "Thinking of Moving Back? Explore International Development Jobs in Africa and Remote Jobs",
          "datePublished": "2026-12-04", "publisher": {"@type": "Organization", "name": "Move Back to Africa"},
          "image": DOMAIN + "/img/share-job-pay-guide.jpg"}, image="img/share-job-pay-guide.jpg")

    with open(os.path.join(OUT, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n")
    urls = ["", "about.html", "shop.html", "quiz.html", "cost-of-living-in-africa.html", "guides/index.html",
            "guides/moving-back-to-africa-checklist.html",
            "guides/how-much-does-it-cost-to-move-back-to-africa.html",
            "guides/are-you-ready-to-move-back-to-africa.html",
            "guides/where-should-i-move-in-africa.html",
            "guides/moving-back-to-africa-questions-2026.html",
            "guides/trust-family-with-money-back-home.html",
            "guides/how-will-i-earn-a-living-after-moving-back-to-africa.html", "guides/safest-african-countries-for-women-over-60.html", "jobs/"]
    with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u in urls:
            mod = jobdata["checked_on_iso"] if u == "jobs/" else "2026-12-23" if u.startswith("guides/safest") else "2026-11-27" if u == "cost-of-living-in-africa.html" else "2026-11-24" if u in ("guides/index.html",) or u.startswith(("guides/how", "guides/are", "guides/where", "guides/moving-back-to-africa-questions", "guides/trust-family")) else "2026-11-22"
            f.write(f"  <url><loc>{DOMAIN}/{u}</loc><lastmod>{mod}</lastmod></url>\n")
        f.write("</urlset>\n")
    with open(os.path.join(OUT, "CNAME"), "w") as f:
        f.write("movebacktoafrica.com\n")
    with open(os.path.join(OUT, "llms.txt"), "w") as f:
        f.write(read("llms.txt"))


if __name__ == "__main__":
    main()
