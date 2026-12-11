---
name: add-demo-page
description: Add a new demo page or auth flow to web-demos, end to end - server route, page in the graffiti-wall / black-glass design, card picture in tools/make-images.py, home-page card in index.html, local check, README update. Use when asked to "add a new demo page", "add a new demo", "new auth flow page", "add a login/OTP/gate demo", or to add any new route that should appear on the home page.
---

# Add a demo page

`CLAUDE.md` is the authority on design and test contracts; read it first. This skill is the order
of work. Every new demo ships all of the steps below in one change.

## 1. Decide the shape

- **Route**: lower-case, hyphenated, ending in the flow type, like the existing ones
  (`/form-auth`, `/otp-auth`, `/dlink-auth`, `/static-otp-auth`). Check `server.js` and
  `index.html` so the path is not taken.
- **Short name** for the card and image, e.g. `magic-link`. It becomes `img/<name>.webp` and the
  `ACCENT` key.
- **Neon**: one of `pink cyan mint yellow orange lime purple red`. The page `--accent`, the card
  `--c` and the `ACCENT` hex must be the same colour. Prefer one not already used in the same
  home-page section.
- **Section** on the home page: `#logins` (username/password), `#codes` (second step: OTP, link,
  digit boxes), `#gates` (header / cookie / 401 walls), `#behaviour` (overlays, slow pages),
  `#files` (sitemaps, PDFs).
- **Stable hooks**: give every input and button a clear `id` up front (`#username`, `#password`,
  `#login-btn`, ...). Keep the submit button a direct child of the form (`form > button`) so
  `form > button` selectors work. Tests will pin these later, so pick them once.
- **Credentials**: reuse the `users` map in `server.js` (or `multiPageUsers` / `simplePasswords`)
  rather than inventing new accounts. A fixed code goes in a named constant
  (`OTP_CODE`, `DLINK_CODE`, `STATIC_OTP_CODE` are the pattern).

## 2. Server route(s) in `server.js`

- Add a banner comment block and the routes next to the related demo, following the existing
  session pattern: a `requireXAuth` middleware, `GET` for each page, `POST` for each form step that
  sets a session flag and redirects, errors as `?error=...` on a redirect, and a `POST .../logout`
  that destroys the session.
- Static pages: `res.sendFile(path.join(__dirname, 'public/<page>.html'))`.
- Server-rendered HTML: put `${demoHead('<neon>')}` inside `<head>` after the `<title>`. It adds
  the favicon, fonts, `css/demos.css`, `js/frost.js` and the page accent. Never add body markup
  for looks.
- Do not touch `authedPage` / `authWallPage` bodies or the existing routes.

## 3. The page in `public/`

- Copy the closest existing page (for a login, `public/form-auth-login.html`; for a code step,
  `public/static-otp-verify.html`) and keep its structure: a poster wrapper
  (`.login-container`, `.otp-container`, `.container` or `main`), panels for hints/credentials
  (`.demo-credentials`, `.info`, `main section`), `.error` for errors, one primary submit button.
- Set a unique, descriptive `<title>`.
- Place these five lines after the page's own `<style>`, just before `</head>`:
  ```html
  <link rel="icon" href="/img/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bangers&family=Poppins:wght@400;500;600&display=swap">
  <link rel="stylesheet" href="/css/demos.css">
  <script src="/js/frost.js" defer></script>
  <style>:root { --accent: var(--<neon>); }</style>
  ```
- The page's own `<style>` is for layout and JS state only. The look comes from `css/demos.css`:
  - Posters: black-tinted glass, `linear-gradient(rgb(13 12 16 / .85))` over the sharp
    `img/wall.webp`, lined up by `js/frost.js` (`--frost: 1`), 3px ink border, 4px corners,
    `8px 8px 0 var(--accent)` offset shadow.
  - Text on glass: neon `h1` page title and white `h2`-`h4` (Bangers, no text-shadow), body `#e4e0ec` weight 500, no
    text-shadow. Only the poster keeps a drop shadow (its neon offset); buttons, inputs and chips have none.
  - Panels inside a poster: `rgb(255 255 255 / .06)` with a 2px dashed light border.
  - `code` chips: white background, ink text. Primary button: neon fill, ink text, no shadow.
  - If a class you need is not styled, extend `css/demos.css` (coordinate: it is shared by every
    page) instead of restyling inside the page. No new colours, fonts, gradients or emoji.
- Never `backdrop-filter`, never `position: fixed` on the wall, never transform or move links and
  buttons. Keep visible focus states and AA contrast on the dark glass.

## 4. Card picture in `tools/make-images.py`

- Add `"<name>": "<neon hex>"` to `ACCENT`.
- Add `O["<name>"] = (...)` to `objects()`: one playful comic icon for the flow (a key, a
  phone, a letter...) drawn in the same style as the others. It sits on plain black with the dark
  floor and neon edge that the loop adds. Use `ACC` for the neon, `CREAM` / `LIGHT` / `DARK` /
  `MID` for the rest, `field()` for input bars, `sparkle()` for a couple of glints.
- A `burst()` starburst with a short word (font `BANG`) is optional. Use a sound word only where it
  fits the flow (`401`, `OK!`); skip it rather than force one. Avoid pushed words like `CLICK`,
  `GO`, `NEXT`.
- Run `python3 -I tools/make-images.py` (needs Google Chrome and `brew install webp`). It rewrites
  every `img/*.webp`, including `wall.webp`. Ship WebP only, never SVG.
  If the other images changed only by re-encoding noise, keep just your new image and the files the
  change needs, and say so.

## 5. Home-page card in `index.html`

Add the card to the right section's `.demos-grid`, copying a sibling's markup exactly:

```html
<div class="demo-card <name>" style="--c: var(--<neon>)">
    <div class="media"><img src="/img/<name>.webp" alt="" width="400" height="300" loading="lazy"></div>
    <div class="info">
        <h3>Title</h3>
        <p>One line on what the flow does.</p>
        <p class="route">/route</p>
    </div>
    <dl class="detail">
        <dt>Credentials</dt>
        <dd><code>admin / admin</code>, code <code>123456</code></dd>
        <dt>Selectors</dt>
        <dd><code>#username</code> <code>#password</code> <code>form &gt; button</code></dd>
    </dl>
    <a href="/route" class="demo-btn">Open demo</a>
    <!-- optional -->
    <div class="alt-actions">...</div>
</div>
```

- The launch `<a class="demo-btn">` must be the card's first direct `<a>`.
- Do not reorder or restyle the existing cards: payloads click
  `body > div > div.demos-grid > div.demo-card.{form,simple,multipage} > a`.
- No status or health dots. Adding a link to `/` affects crawler tests; say so in the PR.

## 6. Sitemaps (only if relevant)

Leave `sitemaps/*.xml`, `sitemap-index.xml` and `SCENARIO_GROUPS` in `server.js` alone unless the
task asks for the new page to be in sitemap mode. Their exact URL sets are test inputs.

## 7. Verify locally

```bash
PORT=4123 node server.js        # any free port; default is 2991
```

- Walk the flow end to end: wrong credentials show `.error`, right ones reach the secure page,
  logout returns to the start, a direct hit on the secure URL redirects to login.
- Load `/` and the new page(s). Check headings, body text, panels and `code` chips are readable
  on the dark glass (AA contrast), the neon matches across page, card and picture, the frost
  lines up with the wall, and focus rings show when tabbing.
- 60fps check on `/` and the new page: record a performance trace while scrolling top to bottom;
  no frame over 33ms.
- Stop the server you started.

## 8. Update `README.md`

Add the demo to the demos table (route, what it does, credentials / code, selectors), matching the
values in `server.js` and `index.html`.

## Pre-finish checklist

- [ ] Route(s) in `server.js`; secure pages behind a `require...` middleware; logout works
- [ ] Page has the five head lines (or `demoHead('<neon>')`), a unique `<title>`, stable ids,
      `form > button`
- [ ] Neon identical in page `--accent`, card `--c` and `ACCENT`
- [ ] `ACCENT` + `objects()` entry added, `python3 -I tools/make-images.py` run, `img/<name>.webp` present
- [ ] Card in the right `index.html` section with the exact markup; existing cards untouched
- [ ] Sitemaps untouched unless asked
- [ ] Flow, readability and focus checked in a browser; 60fps scroll check passed
- [ ] `README.md` updated
- [ ] No Jira keys anywhere (text, comments, file names, commits, PR)
- [ ] No `backdrop-filter`, no new colours/fonts/emoji, no decorative links or buttons
