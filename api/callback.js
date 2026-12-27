// "Sign in with GitHub" for the CMS at /admin, step 2: GitHub sends the editor back here.
// The token goes only to the CMS window on this site (or an origin listed in CMS_ALLOWED_ORIGINS).

function siteOrigin(req) {
  if (process.env.CMS_SITE_URL) return process.env.CMS_SITE_URL.replace(/\/+$/, "");
  if (process.env.VERCEL_PROJECT_PRODUCTION_URL) return "https://" + process.env.VERCEL_PROJECT_PRODUCTION_URL;
  return "https://" + req.headers.host;
}

function page(message, origins) {
  const data = JSON.stringify({ message, origins }).replace(/</g, "\\u003c");
  return `<!doctype html><meta charset="utf-8"><title>Signing in</title><p>Signing in to the 4700 Enterprises CMS. You can close this window if it stays open.</p>
<script>
(function () {
  var d = ${data};
  if (!window.opener) return;
  window.addEventListener("message", function (e) {
    if (d.origins.indexOf(e.origin) === -1 || e.data !== "authorizing:github") return;
    window.opener.postMessage(d.message, e.origin);
  });
  window.opener.postMessage("authorizing:github", "*");
})();
</script>`;
}

module.exports = async (req, res) => {
  res.setHeader("Cache-Control", "no-store");
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  res.setHeader("Set-Cookie", "cms_oauth_state=; Path=/api; HttpOnly; Secure; SameSite=Lax; Max-Age=0");
  const origin = siteOrigin(req);
  const origins = [origin].concat((process.env.CMS_ALLOWED_ORIGINS || "").split(",").map((s) => s.trim().replace(/\/+$/, "")).filter(Boolean));
  const fail = (msg) => res.end(page("authorization:github:error:" + JSON.stringify({ error: msg }), origins));

  const q = new URL(req.url, "https://x").searchParams;
  const cookie = (req.headers.cookie || "").split(/;\s*/).find((c) => c.startsWith("cms_oauth_state="));
  const state = cookie ? cookie.slice("cms_oauth_state=".length) : "";
  if (!q.get("code") || !state || q.get("state") !== state) return fail("The sign-in link expired. Please try again.");
  try {
    const r = await fetch("https://github.com/login/oauth/access_token", {
      method: "POST",
      headers: { Accept: "application/json", "Content-Type": "application/json" },
      body: JSON.stringify({
        client_id: process.env.GITHUB_CLIENT_ID,
        client_secret: process.env.GITHUB_CLIENT_SECRET,
        code: q.get("code"),
        redirect_uri: origin + "/api/callback",
      }),
    });
    const data = await r.json();
    if (!data.access_token) return fail(data.error_description || "GitHub didn't accept the sign-in.");
    res.end(page("authorization:github:success:" + JSON.stringify({ token: data.access_token, provider: "github" }), origins));
  } catch (err) {
    fail("Couldn't reach GitHub. Please try again.");
  }
};
