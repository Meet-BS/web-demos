# web-demos

Login flows, gated pages, slow pages, sitemaps and PDFs used as test targets by BrowserStack's
Accessibility and Central Scanner automation. One Express server (`server.js`) serves everything;
it runs on Render at `https://web-demos-9iun.onrender.com`.

The automation suites reach these pages by URL, `#id`, CSS path and button text, so treat routes,
ids, form structure, titles and credentials as fixed. See `CLAUDE.md` for the full rules.

## Run locally

```bash
npm install
npm start               # http://localhost:2991
PORT=3000 npm start     # any other port
```

`NODE_ENV=production` switches sessions to a SQLite store (`sessions.db`). `SITEMAP_AUTH_MODE`
(`none` by default, or `both`, `root-only`, `children-only`) puts basic auth on the static sitemaps.

## Demos

Shared accounts (`users` in `server.js`) for the username/password demos; the home page lists the
first four:

| Username | Password |
|---|---|
| `admin` | `admin` |
| `test@meet.com` | `Meet@123` |
| `meetUser#` | `meetPass` |
| `Meet` | ``(^ O^)!"#$%&'*+,-./:;<=>?@[\]_`{|}~`` |
| `user@example.com` | `mypassword` |
| `john` | `secret456` |
| `jane.doe@email.com` | `jane123` |

### Logins

| Demo | Route | How it works | Credentials | Selectors |
|---|---|---|---|---|
| Basic auth | `/basic-auth/` | Browser's native HTTP Basic dialog, with retry and logout | shared accounts | - |
| Form auth | `/form-auth` | Login form backed by a session; secure pages `/form-auth/secure`, `/secure-1`, `/secure-2`, `/secure-3` | shared accounts | `#username` `#password` `form > button` |
| Simple password | `/simple-password-auth` | Password only, no username | `admin`, `Meet@123`, `meetPass`, the special-character password | `#password` `form > button` |
| Multi-page login | `/multi-page-auth` | Email on one page, password on the next, then `/multi-page-auth/dashboard` | first four shared accounts, plus `admin@example.com` / `password123`, `user@demo.com` / `testpass`, `john.doe@email.com` / `secret456` | `#email`, then `#password` |

Each login also serves a PDF after login: `/pdfs/behind_auth/basic_auth.pdf`, `form_auth.pdf`,
`simplepass_auth.pdf`, `multipage_auth.pdf`.

### One-time codes

| Demo | Route | How it works | Credentials | Selectors |
|---|---|---|---|---|
| OTP | `/otp-auth` | Credentials, then a one-time password on a second page with a 5-minute timer | shared accounts, OTP `123456` | `#otp-input` `#otp-submit` |
| Dynamic link | `/dlink-auth` | Five steps: generate a link, submit credentials, request a code, enter it, continue | shared accounts, code `654321` | `#generate-link-btn` `#creds-submit` `#send-code-btn` `#code-input` `#code-submit` `#continue-btn` |
| Static OTP, multi-page | `/static-otp-auth` | Credentials, choose email or SMS, then six digit boxes that auto-advance and submit; secure pages `/dashboard`, `/secure-1`, `/secure-2` | shared accounts, code `123456` | `#username` `#password` `#login-btn`, then `#channel-email` `#continue-btn`, then `#otp-1` |

### Header and cookie gates

Both return 401 with a login wall unless the request carries the credential. Each also has
`/page-1` and `/page-2`, and every authed page has the same deliberate a11y issues on `#authed-*`
elements.

| Demo | Route | Credential |
|---|---|---|
| Request header | `/header-auth` | header `x-demo-auth: header-pass` |
| Cookie | `/cookie-auth` | cookie `demo_auth=cookie-pass` |

### Page behaviour

| Demo | Route | How it works |
|---|---|---|
| Blocking overlay | `/blocking-ui` | First-visit overlay until the `existingUser` cookie is set (7 days) |
| Slow page | `/slow` | Responds after `?delay=<ms>`, default 30 s |
| Viewport echo | `/viewport-echo` | Writes the window size to `html[data-viewport-width]` / `[data-viewport-height]`; `#viewport-img` has no alt on purpose |
| Iframe | `/iframe-demo.html?url=<page>` | Loads a demo inside an iframe |

### Sitemaps and PDFs

- `/public/sitemap-testing.html`: sitemaps behind basic auth in four modes, served at
  `/sitemap-scenarios/<both|root-only|children-only|none>/sitemap-index.xml` with groups
  `pages`, `auth-core`, `auth-flows`.
- Static sitemaps: `/sitemap-index.xml`, `/sitemaps/sitemap-pages.xml`,
  `/sitemaps/sitemap-auth-core.xml`, `/sitemaps/sitemap-auth-flows.xml`, and `/robots.txt`.
- Public PDFs: `/pdfs/doc1.pdf` to `/pdfs/doc5.pdf` are files; any other `/pdfs/doc<N>.pdf` up to
  N = 100 is generated on request.

## Design

- The page background is a graffiti wall, `img/wall.webp`, that scrolls with the page under a dark
  veil.
- Cards and page posters are black-tinted glass: a dark tint over the same wall image, lined up
  with the wall by `js/frost.js`. White headings in Bangers, light body text in Poppins, one neon
  accent per demo, thick ink borders and offset shadows.
- Child pages get the look from `css/demos.css` (server-rendered pages through `demoHead()`); the
  home page styles live in `index.html`.
- Card pictures and the wall are drawn in `tools/make-images.py` and shipped as WebP. Regenerate
  with `python3 -I tools/make-images.py` (needs Google Chrome and `brew install webp`).

## Contributing

- Read `CLAUDE.md`: design rules and the test contracts you must not break.
- Adding a demo: follow `.claude/skills/add-demo-page/SKILL.md`.
- Changing an existing demo: follow `.claude/skills/update-demo-page/SKILL.md`.
- No ticket numbers anywhere in the repo, commits or PRs.
