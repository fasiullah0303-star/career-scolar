# Error pages and failure handling

Two different things can fail, and only one of them can be branded from this repository.

| Where the failure happens | Who produces the page | Can the Flask app brand it? |
|---|---|---|
| Inside the app (bug, bad request, missing page, locked database, maintenance) | The app: `app/errors.py` | **Yes**: done |
| Before the app is reached (process crashed, still starting, worker killed at the 60 s timeout, deploy in progress, Railway outage) | Railway's edge: "Application failed to respond" | **No.** The app is not running, so it cannot answer. Needs an edge layer (below) |

## 1. In the app (`app/errors.py`, `app/templates/errors/page.html`)
* Status pages: 400, 403, 404, 405, 408, 413, 429, 500, 502, 503, 504. 404 keeps the search box, quick links and Scholar Buddy.
* The page is **standalone**: no database, settings, session, analytics or ads, so it still renders when the database is the problem. If rendering fails, a hardcoded page is sent.
* **Nothing technical is shown.** Tracebacks go only to the private log (and the admin System page) with a reference `SC-XXXXXXXX`; the visitor sees the same reference to quote.
* A locked/unreachable SQLite database returns **503** (`Retry-After: 30`), not 500.
* API paths (`/api/` anywhere in the path) and clients that ask for JSON get `{"error", "code", "reference"}`.
* Error responses are `no-store` and `noindex`, and carry `X-App-Error: 1` so an edge layer can tell them from a platform failure.
* **Maintenance mode:** set `MAINTENANCE_MODE=1` (variable, needs a restart) or create an empty file named `maintenance` next to the database (`/data/maintenance`; remove it to end). Visitors get the 503 page that re-checks every 30 s. `/healthz`, `/readyz`, `/static/` and `/admin` stay reachable.
* `/healthz` (process is up, no database) and `/readyz` (database answers) for monitoring.

## 2. Platform failures (Railway's page): edge fallback
Railway's page cannot be replaced from Flask or from the Railway dashboard. The domain has to pass through something that can notice a 502/503/504 from Railway and answer with our page.

**Question to settle first: is the domain's DNS on Cloudflare?** Nothing in the repository says. If not, the choices are to move DNS (the free plan is enough to start) or to keep Railway's page.

### Option A (recommended): Cloudflare proxy + Custom Error Rules
Branded static page for origin 502/503/504, no code per request.
1. Put `scholarcareer.com` (and `www`) on Cloudflare with the records **proxied** (orange cloud), SSL/TLS mode **Full (strict)**. Check Railway's custom-domain guidance for Cloudflare proxying.
2. Cloudflare → Rules → *Custom Error Rules* (name may differ by plan): match response status 502, 503, 504 → serve the content of `docs/edge/error-fallback.html` with the same status.
3. Set `PROXY_HOPS=2` on Railway (see section 3).
4. **Verify before relying on it** (not confirmed here): that your plan includes custom error responses for *origin* errors, and the size limit for the page (the file is about 11 KB).

### Option B: Cloudflare Worker (`docs/edge/cloudflare-worker.js`)
Passes every request to Railway; on a 502/503/504 that the app did not produce (no `X-App-Error` header), or when Railway cannot be reached, returns the branded page. More precise, but every request goes through the Worker (free plan: 100,000 requests a day), it is one more thing to deploy, and it adds a failure point. Use only if Option A's rules are not available on your plan.

### Option C: nothing
Visitors keep seeing Railway's page during platform failures.

Not recommended as a substitute: "Always Online" cache copies (limited and unpredictable).

### Test the edge layer
Briefly point the Cloudflare origin at a dead port (or stop the Railway service in a staging project) and load the site: you should see "Scholar Career is taking a short break". Railway's own page cannot be triggered from the repository.

## 3. Settings and files (nothing here is active until you apply it)
| Item | What it does |
|---|---|
| `PROXY_HOPS` (default `1`) | Number of proxies in front of the app. Set `2` when Cloudflare is in front of Railway so per-IP rate limits see the visitor instead of a proxy. Without this, every visitor would share a few Cloudflare addresses. |
| `docs/edge/railway.json.example` | Copy to `railway.json` to add a `/healthz` health check (a deploy only switches over once the app answers) and a restart-on-failure policy. Kept as an example so merging this change does not alter deploy behaviour. |
| `docs/edge/error-fallback.html` | Self-contained page (no external files) for Cloudflare. |
| `docs/edge/cloudflare-worker.js` | Option B Worker, generated from the file above. |

## 4. Why users may see Railway's page today (to check in the Railway logs)
* The app is restarting or deploying (migrations and seeding run at start under `--preload`); a health check helps here.
* A request ran past the 60 s gunicorn `--timeout`, so the worker was killed.
* The process crashed or the container was out of memory.
Look at Railway → Deployments → logs around the time; the app's own errors are logged with `ref=SC-...`.
