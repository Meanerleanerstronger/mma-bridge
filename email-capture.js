// MMA Bridge email capture — homepage + event pages.
// Self-injecting section, no markup changes needed beyond the script tag.
// Posts to backend /api/email/subscribe (double opt-in; sends paused
// unless MMA_BRIDGE_EMAILS=on on Render). Hides itself for 30 days after
// a successful signup or dismissal.
(function () {
  var API = 'https://mmabridge-backend.onrender.com';
  var KEY = 'mb-email-capture-hide-until';
  try {
    if (Date.now() < (+localStorage.getItem(KEY) || 0)) return;
  } catch (e) {}
  var source = (document.currentScript && document.currentScript.dataset.source) || 'site';

  var wrap = document.createElement('section');
  wrap.setAttribute('aria-label', 'Email signup');
  wrap.style.cssText = 'max-width:720px;margin:48px auto;padding:28px 24px;text-align:center;' +
    'background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.09);border-radius:14px';
  wrap.innerHTML =
    '<h2 style="margin:0 0 8px;font-size:1.35rem">Fight week, in your inbox</h2>' +
    '<p style="margin:0 0 18px;opacity:0.75">Pick reminders before lock, rate-the-card ' +
    'nudges after the main event. No spam, unsubscribe anytime.</p>' +
    '<form style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap">' +
    '<input type="email" required placeholder="you@example.com" aria-label="Email address" ' +
    'style="flex:1;min-width:220px;max-width:340px;padding:12px 14px;border-radius:8px;' +
    'border:1px solid rgba(255,255,255,0.2);background:#111;color:#fff;font-size:1rem">' +
    '<input type="text" name="website" tabindex="-1" autocomplete="off" ' +
    'style="position:absolute;left:-9999px" aria-hidden="true">' +
    '<button type="submit" style="padding:12px 22px;border:none;border-radius:8px;' +
    'background:#f2600f;color:#000;font-weight:700;cursor:pointer;font-size:1rem">Join free</button>' +
    '</form>' +
    '<p class="mb-ec-status" style="margin:12px 0 0;font-size:0.9rem;min-height:1.2em"></p>' +
    '<button class="mb-ec-dismiss" style="margin-top:6px;background:none;border:none;' +
    'opacity:0.5;cursor:pointer;color:inherit;font-size:0.85rem">No thanks</button>';

  function hide(days) {
    try { localStorage.setItem(KEY, String(Date.now() + days * 864e5)); } catch (e) {}
    wrap.remove();
  }
  wrap.querySelector('.mb-ec-dismiss').addEventListener('click', function () { hide(30); });

  wrap.querySelector('form').addEventListener('submit', function (ev) {
    ev.preventDefault();
    var status = wrap.querySelector('.mb-ec-status');
    var email = wrap.querySelector('input[type=email]').value.trim();
    var honeypot = wrap.querySelector('input[name=website]').value;
    status.textContent = 'Joining…';
    fetch(API + '/api/email/subscribe', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: email, source: source, website: honeypot })
    }).then(function (r) { return r.json().then(function (d) { return { ok: r.ok, d: d }; }); })
      .then(function (res) {
        if (res.ok) {
          status.textContent = "You're in — check your inbox to confirm. 🥊";
          setTimeout(function () { hide(365); }, 2500);
        } else {
          status.textContent = res.d.error || 'Something went wrong — try again.';
        }
      })
      .catch(function () { status.textContent = 'Network hiccup — try again in a minute.'; });
  });

  var footer = document.querySelector('footer');
  if (footer && footer.parentNode) footer.parentNode.insertBefore(wrap, footer);
  else document.body.appendChild(wrap);
})();
