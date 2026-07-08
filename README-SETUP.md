# Gujari Bazaar — Launch Guide

Prepared by: Vineet Diwadkar

This repository is the complete website. Follow the phases in order.
No coding is required; every step is clicking, copying, or pasting.

## What is in here

- `content/` — every page, timeline event, and news item as an editable text file.
  Editors change the site by changing these files (normally through the /admin editor).
- `static/` — photographs (`static/media/`), stylesheet, CNAME.
- `build.py` — turns content into the finished site. Runs automatically on GitHub.
- `admin/` — the Sveltia editor that contributors use in a browser.
- `redirects/cloudflare_bulk_redirects.csv` — 31 rules preserving all old cited URLs.
- `.github/workflows/deploy.yml` — publishes the site on every change.

## Phase 2 — First launch (about 45 minutes)

1. Create a free account at github.com.
2. Install GitHub Desktop (desktop.github.com), sign in.
3. In GitHub Desktop: File > New repository. Name it EXACTLY `YOURUSERNAME.github.io`
   (your GitHub username, then .github.io — e.g. if your username is
   gujariba, the name is gujariba.github.io). This makes GitHub serve
   the site at the root address, which the site's links require.
   Local path: anywhere convenient. Create repository.
4. Copy EVERYTHING in this folder into that new repository folder
   (including hidden files: .github, .gitignore).
5. In GitHub Desktop: write "Initial site" in the Summary box, click
   Commit to main, then click Publish repository. Untick "Keep this code
   private" so GitHub Pages is free. Publish.
6. On github.com open the repository: Settings > Pages >
   under "Build and deployment", set Source to "GitHub Actions".
7. Open the Actions tab. A run named "Build and deploy site" appears;
   wait for the green check (2-3 minutes).
8. CHECKPOINT: the site is live at https://YOURUSERNAME.github.io/
   (exact URL shown under Settings > Pages).

## Phase 3 — Your domain (30 minutes plus DNS wait)

1. Create a free account at cloudflare.com. Add site: gujaribazaar.org.
   Choose the Free plan. Cloudflare shows two nameservers.
2. In the DreamHost panel: Domains > Manage > gujaribazaar.org >
   change nameservers to the two Cloudflare gave you. (Keep the domain
   registered at DreamHost; only nameservers change.)
3. In Cloudflare DNS, add:
   - CNAME | name: gujaribazaar.org | target: YOURUSERNAME.github.io | Proxy: ON
   - CNAME | name: www | target: YOURUSERNAME.github.io | Proxy: ON
4. On github.com: repository Settings > Pages > Custom domain:
   enter gujaribazaar.org, Save. Tick "Enforce HTTPS" once it verifies
   (may take up to 24 hours after nameservers propagate).
5. Cloudflare redirects: Cloudflare dashboard > Bulk Redirects >
   Create a list > upload redirects/cloudflare_bulk_redirects.csv >
   then Create Bulk Redirect Rule using that list, enable.
6. CHECKPOINT: https://gujaribazaar.org loads, and
   https://gujaribazaar.org/?page_id=20 lands on /convergence/.

## Phase 4 — Contributors (30 minutes, one time)

The /admin editor needs a small free sign-in helper.

1. In Cloudflare: Workers & Pages > Create Worker. Deploy the
   Sveltia CMS Auth worker: open
   github.com/sveltia/sveltia-cms-auth and click its
   "Deploy to Cloudflare Workers" button; follow the prompts.
2. On github.com (Settings > Developer settings > OAuth Apps > New):
   - Homepage URL: https://gujaribazaar.org
   - Callback URL: https://YOUR-WORKER.workers.dev/callback
   Copy the Client ID and Client Secret into the worker's variables
   (the sveltia-cms-auth README shows exactly where).
3. Edit `admin/config.yml` (GitHub website > open the file > pencil icon):
   - replace OWNER with your GitHub username
   - replace the base_url with your worker address
   Commit the change.
4. Each contributor creates a free GitHub account. Add them:
   repository Settings > Collaborators > Add people.
5. CHECKPOINT: open https://gujaribazaar.org/admin/ on a phone,
   sign in, edit a page, Save; the change is live in ~2 minutes.

## Everyday editing

- Pages, timeline events, and news are edited at /admin.
- New timeline events: Timeline events > New. Date orders them;
  the label is the year shown on the page.
- Photos uploaded through the editor land in /media/contributed
  and can be inserted into any page.
- Keep uploaded photos under about 500 KB where possible.

## Replacing photos with full-size originals later

Copy the full-size files into `static/media/<year>/<month>/`
using the same filenames as the existing versions, commit, done.
