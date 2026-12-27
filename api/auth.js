// "Sign in with GitHub" for the CMS at /admin, step 1: send the editor to GitHub.
// Needs GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET in the Vercel project (see CMS.md).
const crypto = require("crypto");

function siteOrigin(req) {
  if (process.env.CMS_SITE_URL) return process.env.CMS_SITE_URL.replace(/\/+$/, "");
  if (process.env.VERCEL_PROJECT_PRODUCTION_URL) return "https://" + process.env.VERCEL_PROJECT_PRODUCTION_URL;
  return "https://" + req.headers.host;
}

module.exports = (req, res) => {
  const id = process.env.GITHUB_CLIENT_ID;
  res.setHeader("Cache-Control", "no-store");
  if (!id || !process.env.GITHUB_CLIENT_SECRET) {
    res.statusCode = 501;
    res.setHeader("Content-Type", "text/plain; charset=utf-8");
    res.end("Sign in with GitHub isn't set up on this site yet. Sign in with a GitHub token instead, or see CMS.md.");
    return;
  }
  const q = new URL(req.url, "https://x").searchParams;
  const scope = q.get("scope") === "public_repo" ? "public_repo" : "repo";
  const state = crypto.randomBytes(16).toString("hex");
  res.setHeader("Set-Cookie", `cms_oauth_state=${state}; Path=/api; HttpOnly; Secure; SameSite=Lax; Max-Age=600`);
  res.statusCode = 302;
  res.setHeader("Location", "https://github.com/login/oauth/authorize?" + new URLSearchParams({
    client_id: id, redirect_uri: siteOrigin(req) + "/api/callback", scope, state,
  }));
  res.end();
};
