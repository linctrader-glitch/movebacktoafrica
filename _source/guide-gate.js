import { checkEmail } from "./email-check.js?v=20261201";
// Email gate for free PDF guides: saves name + email to Firestore "leads", then shows the download.
// The form's page sets the lead source (data-source on #gate-form, default "africa-job-pay-guide").
const $ = (id) => document.getElementById(id);
const form = $("gate-form");
const SOURCE = (form && form.dataset.source) || "africa-job-pay-guide";
const KEY = "mba-gate-" + SOURCE;
function unlock() {
  form.classList.add("hidden");
  $("gate-done").classList.remove("hidden");
}
try { if (localStorage.getItem(KEY) === "1") unlock(); } catch (e) {}
async function save(name, email) {
  const cfg = window.MBA_FIREBASE;
  if (!cfg || !cfg.apiKey) throw new Error("Firebase not configured");
  const V = "10.12.2";
  const { initializeApp } = await import(`https://www.gstatic.com/firebasejs/${V}/firebase-app.js`);
  const { getFirestore, collection, addDoc, serverTimestamp } = await import(`https://www.gstatic.com/firebasejs/${V}/firebase-firestore.js`);
  const db = getFirestore(initializeApp(cfg, "guide-gate"));
  await addDoc(collection(db, "leads"), {
    name: name.slice(0, 80), email: email.slice(0, 200), source: SOURCE,
    consent: true, page: location.pathname.slice(0, 200), createdAt: serverTimestamp()
  });
}
form && form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const name = $("gate-name").value.trim(), email = $("gate-email").value.trim(), msg = $("gate-msg");
  if (!$("gate-consent").checked) { msg.textContent = "Please tick the box so I can send you the checklist."; return; }
  const btn = $("gate-submit"); btn.disabled = true; msg.textContent = "Checking your email...";
  const problem = await checkEmail(email);
  if (problem) { msg.textContent = problem; btn.disabled = false; $("gate-email").focus(); return; }
  msg.textContent = "Getting your checklist...";
  try { await save(name, email); }
  catch (err) { console.error(err); msg.textContent = "Something went wrong. Please try again."; btn.disabled = false; return; }
  try { localStorage.setItem(KEY, "1"); } catch (e2) {}
  if (window.fbq) window.fbq("track", "Lead", { content_name: "Job Offer Checklist" });
  unlock();
});
