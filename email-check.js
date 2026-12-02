// Shared email check for every sign-up form. Stops junk emails (keyboard mashing, fake/test
// addresses, throwaway inboxes, domains that cannot receive mail) BEFORE anything is saved to
// Firebase or counted as a Meta "Lead". Returns "" when the email is fine, or a message to show.

const FAKE_USER = /^(test|testing|tester|asdf\w*|qwert\w*|fake|none|no|noemail|nomail|nope|abc|abc123|aaa+|xxx+|zzz+|example|sample|user|email|mail|null|na|n\/a|123+|1234\w*)$/i;
const FAKE_DOMAIN = /^(example\.\w+|test\.\w+|fake\.\w+|email\.email|domain\.com|mail\.mail|abc\.com|asdf\.\w+|qwerty\.\w+|xxx\.\w+|localhost)$/i;
const THROWAWAY = new Set(["mailinator.com", "guerrillamail.com", "guerrillamail.net", "sharklasers.com", "10minutemail.com",
  "yopmail.com", "tempmail.com", "temp-mail.org", "trashmail.com", "getnada.com", "dispostable.com", "maildrop.cc",
  "throwawaymail.com", "fakeinbox.com", "mailnesia.com", "tempail.com", "emailondeck.com", "moakt.com", "mohmal.com"]);
const TYPOS = {
  "gmial.com": "gmail.com", "gmai.com": "gmail.com", "gamil.com": "gmail.com", "gmal.com": "gmail.com", "gnail.com": "gmail.com",
  "gmail.co": "gmail.com", "gmail.con": "gmail.com", "gmail.cm": "gmail.com", "gmail.om": "gmail.com", "gmaill.com": "gmail.com",
  "yahoo.co": "yahoo.com", "yahoo.con": "yahoo.com", "yaho.com": "yahoo.com", "yahooo.com": "yahoo.com",
  "hotmial.com": "hotmail.com", "hotmai.com": "hotmail.com", "hotmail.con": "hotmail.com", "hotmal.com": "hotmail.com",
  "outlok.com": "outlook.com", "outlook.con": "outlook.com", "iclod.com": "icloud.com", "icloud.con": "icloud.com"
};
const BAD = "Please enter your real email address so I can send you your results.";

// Asks Google's public DNS whether the domain can receive email. Answers true/false, or null if
// the lookup itself failed (slow phone, blocked network): then we let the person through.
async function domainReceivesMail(domain) {
  const ask = async (type) => {
    const ctl = new AbortController(), t = setTimeout(() => ctl.abort(), 4000);
    try {
      const r = await fetch(`https://dns.google/resolve?name=${encodeURIComponent(domain)}&type=${type}`, { signal: ctl.signal });
      if (!r.ok) return null;
      const j = await r.json();
      if (j.Status === 3) return false;              // domain does not exist
      if (j.Status !== 0) return null;
      return (j.Answer || []).some((a) => a.type === (type === "MX" ? 15 : 1));
    } catch (e) { return null; } finally { clearTimeout(t); }
  };
  const mx = await ask("MX");
  if (mx !== false) return mx;                       // true, or unknown
  return await ask("A");                             // no MX: mail can still go to the A record
}

export async function checkEmail(raw) {
  const email = (raw || "").trim().toLowerCase();
  if (!/^[^\s@]+@[^\s@]+\.[a-z]{2,}$/.test(email) || email.includes("..")) return "Please enter a valid email address.";
  const [user, domain] = email.split("@");
  if (TYPOS[domain]) return `Did you mean ${user}@${TYPOS[domain]}? Please check your email.`;
  if (FAKE_USER.test(user) || FAKE_DOMAIN.test(domain) || !/[a-z]/.test(user)) return BAD;
  if (THROWAWAY.has(domain)) return "Please use your everyday email, not a temporary one.";
  if (await domainReceivesMail(domain) === false) return BAD;
  return "";
}
