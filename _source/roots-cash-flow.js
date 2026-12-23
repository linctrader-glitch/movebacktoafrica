import { checkEmail } from "./email-check.js?v=20261201";
// Roots Cash Flow waitlist: saves to Firestore "leads" with source "roots-cash-flow-waitlist".
const $ = (id) => document.getElementById(id);
const form = $("rcf"), msg = $("r-msg"), btn = $("r-go"), KEY = "mba-rcf-joined";
function done(focus) {
  form.classList.add("hidden"); $("r-done").classList.remove("hidden");
  if (focus) $("r-done").focus();
}
try { if (localStorage.getItem(KEY) === "1") done(false); } catch (e) {}
try { $("r-zone").value = (Intl.DateTimeFormat().resolvedOptions().timeZone || "").replace(/_/g, " ").slice(0, 60); } catch (e) {}
async function save(lead) {
  const V = "10.12.2";
  const { initializeApp } = await import(`https://www.gstatic.com/firebasejs/${V}/firebase-app.js`);
  const { getFirestore, collection, addDoc, serverTimestamp } = await import(`https://www.gstatic.com/firebasejs/${V}/firebase-firestore.js`);
  const db = getFirestore(initializeApp(window.MBA_FIREBASE, "rcf"));
  const base = { name: lead.name, email: lead.email, source: "roots-cash-flow-waitlist", consent: true,
    page: location.pathname.slice(0, 200), createdAt: serverTimestamp() };
  try { await addDoc(collection(db, "leads"), lead.answers.length ? { ...base, answers: lead.answers } : base); }
  catch (e) {
    // If the published rules are older and refuse the extra answers, still keep the name and email.
    if (e.code !== "permission-denied" || !lead.answers.length) throw e;
    await addDoc(collection(db, "leads"), base);
  }
}
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const name = $("r-name").value.trim(), email = $("r-email").value.trim();
  if (!name) { msg.textContent = "Please add your first name."; $("r-name").focus(); return; }
  if (!$("r-ok").checked) { msg.textContent = "Please tick the box so I can email you."; $("r-ok").focus(); return; }
  btn.disabled = true; btn.textContent = "Adding you..."; msg.textContent = "";
  const again = (m) => { msg.textContent = m; btn.disabled = false; btn.textContent = "Join the free waitlist"; };
  const problem = await checkEmail(email);
  if (problem) { again(problem.replace(" so I can send you your results", "")); $("r-email").focus(); return; }
  const skill = $("r-skill").value.trim(), zone = $("r-zone").value.trim();
  const times = [...form.querySelectorAll("input[name=t]:checked")].map((x) => x.value).join(", ");
  const answers = [];
  if (skill) answers.push("Could earn from: " + skill);
  if (times) answers.push("Class times: " + times);
  if (zone) answers.push("City or time zone: " + zone);
  try { await save({ name: name.slice(0, 80), email: email.slice(0, 200), answers }); }
  catch (err) { console.error(err); again("That didn't go through. Please check your internet and try again."); return; }
  try { localStorage.setItem(KEY, "1"); } catch (e2) {}
  if (window.fbq) window.fbq("track", "Lead", { content_name: "Roots Cash Flow waitlist" });
  done(true);
});
