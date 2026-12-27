"""Copy the CMS editor (admin/) into dist/admin, set for this deployment.

Runs after build.py on Vercel (see vercel.json). It fills in:
- branch: the Git branch Vercel is building, so a preview of another branch edits that branch.
- Sign in with GitHub: only when GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET are set in Vercel.
  Without them the editor offers sign-in with a GitHub token only.
"""
import os, pathlib, re, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "admin", ROOT / "dist" / "admin"


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT)
    cfg = (SRC / "config.yml").read_text(encoding="utf-8")
    branch = os.environ.get("VERCEL_GIT_COMMIT_REF") or "main"
    if not re.fullmatch(r"[A-Za-z0-9._/-]+", branch):
        branch = "main"
    cfg = cfg.replace("  branch: main\n", f"  branch: {branch}\n", 1)
    site = (os.environ.get("CMS_SITE_URL") or "").rstrip("/")
    if not site and os.environ.get("VERCEL_PROJECT_PRODUCTION_URL"):
        site = "https://" + os.environ["VERCEL_PROJECT_PRODUCTION_URL"]
    if site and not re.fullmatch(r"https://[A-Za-z0-9.-]+(:\d+)?", site):
        site = ""
    if site and os.environ.get("GITHUB_CLIENT_ID") and os.environ.get("GITHUB_CLIENT_SECRET"):
        cfg = cfg.replace("  auth_methods: [token]\n", f"  auth_methods: [oauth, token]\n  base_url: {site}\n  auth_endpoint: api/auth\n", 1)
    if site:
        cfg = cfg.replace("app_title:", f"site_url: {site}\napp_title:", 1)
    (OUT / "config.yml").write_text(cfg, encoding="utf-8")
    print("CMS editor in", OUT, "| branch", branch, "| GitHub sign-in", "on" if "oauth" in cfg else "off")


if __name__ == "__main__":
    main()
