---
name: update-demo-page
description: Change, fix or restyle an existing web-demos page without breaking the BrowserStack accessibility and Central Scanner tests that drive it. Use when asked to "update", "change", "fix", "restyle", "reword" or "redesign" an existing demo page, its home-page card or its card picture.
---

# Update an existing demo page

These pages are test fixtures. The `a11y/` and `central_scanner/` suites in BStackAutomation (and
seeding in bstackautomation-helper) reach them by URL, `#id`, CSS path, button text and focus
order. A change that looks cosmetic can fail a nightly regression. `CLAUDE.md` holds the full rules;
read it first.

## Never change

- **URLs and routes**, including query params (`?redirect=`, `?error=`, `?delay=`) and `href`s.
- **`id`s, `name`s, classes used as selectors**, and **form structure**: the submit button stays a
  direct child of its form (`form > button`), inputs keep their ids (`#username`, `#password`,
  `#otp-1`, `#login-btn`, `#generate-link-btn`, ...).
- **Button and link text** and **focus order**. Do not add, remove or reorder links, buttons or
  other focusable elements, even for looks. Screen-reader tests read focus order and look for
  markers such as `Logout`.
- **`<title>`** of any page.
- **Credentials and codes**: the `users`, `multiPageUsers`, `simplePasswords` maps,
  `OTP_CODE`, `DLINK_CODE`, `STATIC_OTP_CODE`, the header `x-demo-auth: header-pass` and cookie
  `demo_auth=cookie-pass`.
- **Deliberate a11y issues**: the `#authed-*` elements in `authedPage` and the labelled `Password:`
  field and missing Logout in `authWallPage` (`server.js`); the missing `/favicon.ico` they point
  at. Do not add a `favicon.ico`. These pages get their look only via `demoHead()` in `<head>`.
- **Home-page structure**: `body > div > div.demos-grid > div.demo-card.{form,simple,multipage} > a`
  must resolve; the launch `<a class="demo-btn">` stays each card's first direct `<a>`.
- **Sitemaps** (`sitemaps/`, `sitemap-index.xml`, `SCENARIO_GROUPS`) unless the task is about them.

If the request needs one of these changed, stop and tell the user which tests depend on it.

## Find who depends on what you touch

If a BStackAutomation checkout exists at `~/gitHubRepos/BStackAutomation`, grep it before editing:

```bash
BSA=~/gitHubRepos/BStackAutomation
# the page's route, ids and visible text
grep -rn --exclude-dir=node_modules -e '/otp-auth' -e 'otp-input' "$BSA/a11y" "$BSA/central_scanner"
# any reference to the site at all
grep -rln --exclude-dir=node_modules 'web-demos' "$BSA/a11y" "$BSA/central_scanner"
```

Also check `~/gitHubRepos/bstackautomation-helper` if it is cloned. Every hit is a contract: keep
it working. If the
checkout is not there, treat every id, path, text and title as used.

## Making the change

- **Style changes** go in `css/demos.css` (shared by every child page) or the `<style>` in
  `index.html`. A page's own `<style>` is for layout and JS state only.
- Keep the current design (details in `CLAUDE.md`):
  - Page background is the graffiti wall `img/wall.webp` under a 35% ink veil.
  - Posters and cards are black-tinted glass: `linear-gradient(rgb(13 12 16 / .85))` over the sharp
    `img/wall.webp`, lined up by `js/frost.js` via `--frost: 1`; 3px ink border, 4px corners,
    neon offset shadow.
  - Text: `#fff` headings, `#e4e0ec` body, no text-shadow; no drop shadows on chips, buttons,
    inputs or `code` (only the poster's neon offset). Panels `rgb(255 255 255 / .06)` with a dashed light border. `code`
    chips white with ink text.
  - One neon per demo; the page `--accent`, the card `--c` and `ACCENT` in
    `tools/make-images.py` must stay the same colour.
  - No `backdrop-filter`, no `position: fixed` wall, no transforms on links or buttons, no new
    colours, fonts, gradients or emoji. Keep focus rings and AA contrast.
- **Card picture**: edit that demo's entry in `objects()` in `tools/make-images.py` (comic icon on
  black, `burst()` / `sparkle()` sparingly, sound words only where they fit), then run
  `python3 -I tools/make-images.py` and ship the WebP.
- **Copy changes**: reword descriptions and hints freely, but not button/link text, labels a test
  reads, or titles.

## Keep the home card in sync

If the page's route, credentials, codes, selectors or purpose text changed meaning, update its
card in `index.html` (`.info` description, `.route`, `dl.detail`) so the card matches the page.

## Verify locally

```bash
PORT=4123 node server.js        # any free port; default is 2991
```

- Run the flow end to end with the documented credentials; every id you were told to keep still
  exists (`document.querySelector('#...')` in DevTools) and `form > button` still matches.
- Load `/` and the changed page; check readability on the dark glass, focus rings, and that the
  tab order is the same as before.
- 60fps check on `/` and the changed page for any visual change: trace a top-to-bottom scroll,
  no frame over 33ms.
- `git diff` and confirm no id, name, href, title, button text or credential changed unless asked.
- Stop the server you started.

## Update `README.md`

If routes, credentials, codes, selectors or the design summary changed, update `README.md` to match.

## Pre-finish checklist

- [ ] Grepped BStackAutomation (`a11y/`, `central_scanner/`) for the page's route, ids and text
- [ ] No change to URLs, ids, names, `form > button`, button text, focus order, `<title>`,
      credentials, `#authed-*`, missing `/favicon.ico`
- [ ] Style lives in `css/demos.css` / `index.html`, follows the black-glass rules
- [ ] Home card still matches the page
- [ ] Checked in a browser; 60fps scroll check passed for visual changes
- [ ] `README.md` updated if anything it lists changed
- [ ] No Jira keys anywhere
