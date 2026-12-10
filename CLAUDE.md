# web-demos

Test fixtures for BrowserStack's Central Scanner and Accessibility automation: login flows, gated
pages, slow pages, sitemaps and PDFs. One Express server (`server.js`) on Render at
`https://web-demos-9iun.onrender.com`.

## Tests depend on this site: do not break them

The `BStackAutomation` (`a11y/`, `central_scanner/`) and `bstackautomation-helper` repos point at
these pages by URL, `#id` and CSS path. Before renaming or restructuring anything, grep those repos.

- **Never change** an existing route, `href`, `#id`, `name`, form structure or button text.
  Payloads use selectors such as `#username`, `#password`, `#otp-1`, `#login-btn`,
  `body > div > form > button`.
- **Landing page structure is a contract:** dynamic-login payloads click
  `body > div > div.demos-grid > div.demo-card.{form,simple,multipage} > a`. The first direct `<a>`
  in a `.demo-card` must stay that demo's launch link, and the `.demos-grid` must stay a direct
  child of the body's first `<div>`.
- **Do not add or remove links on `index.html`** without saying so in the PR: the crawler and
  "scan linked PDFs" tests start from `/`.
- **Do not change the body of `authedPage` / `authWallPage`** in `server.js` (header and cookie auth).
  Their `#authed-*` elements are deliberate a11y issues the tests assert on, and the wall must keep its
  labelled `Password:` field and no Logout. They get the shared look through `demoHead()` in `<head>` only.
- **Never add a link, button or other focusable element for looks.** The screen-reader tests read a
  page's focus order and look for markers such as `Logout`; styling goes in CSS only.
- **Do not edit `sitemaps/` or `sitemap-index.xml`** unless the task is about sitemaps: sitemap-mode
  tests depend on their exact URL sets.

## Adding a new demo page

Every new page needs all of these, in one PR:

1. **Route** in `server.js`, next to the related demo.
2. **Page** in `public/`, with these five lines placed after the page's own `<style>`, just before
   `</head>`. Pick the neon the page's card uses (see the table below). Server-rendered pages call
   `demoHead('<neon>')` instead.
   ```html
   <link rel="icon" href="/img/favicon.svg" type="image/svg+xml">
   <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bangers&family=Poppins:wght@400;500;600&display=swap">
   <link rel="stylesheet" href="/css/demos.css">
   <script src="/js/frost.js" defer></script>
   <style>:root { --accent: var(--mint); }</style>
   ```
3. **Card on the home page** (`index.html`), in the matching section (`#logins`, `#codes`,
   `#gates`, `#behaviour`, `#files`), copying an existing card's markup exactly:
   `.media` image → `.info` (title, one-line description, `.route`) → `dl.detail` (credentials
   table / selectors / codes) → launch `<a class="demo-btn">Open demo</a>` → optional `.alt-actions`.
   Add a `data-health` status dot only if the route has a `/health` endpoint. Give the card its neon:
   `<div class="demo-card …" style="--c: var(--mint)">`.
4. **Card image** `img/<name>.webp`: add the name and neon to `ACCENT` and its object to `objects()` in
   `tools/make-images.py`, then run `python3 -I tools/make-images.py` (needs Google Chrome and
   `brew install webp`). It paints the graffiti wall behind one paper-and-ink object on a dark floor
   with a neon edge. Ship WebP, never SVG: the SVG filters take about half a second to paint per image.
   Decorative, so `alt=""`. The same run rebuilds `img/wall.webp` and `img/wall-frost.webp`; always
   ship all three together, or the cards' frost stops matching the wall.

## Design rules (follow strictly)

The look is a graffiti wall: a dense, painted brick wall edge to edge (`img/wall.webp`), with the content
on frosted-glass posters taped over it. Ink outlines, hard offset shadows, one neon per page. Reuse the
tokens; do not introduce new colours, fonts, gradients or emoji.

| Token | Value | Use |
|---|---|---|
| `--ink` | `#0d0c10` | text, 3px borders, header and footer bars, shadow outlines |
| `--paper` | `#fffdf7` | the glass tint on posters (30%) and panels (40%); solid only for inputs |
| `--wall` | `#1b1a20` | page background behind the wall image |
| `--muted` | `#4a4652` | not on glass: body text on a poster is `#2a2730`, weight 500 |
| `--pink` `--cyan` `--mint` `--yellow` `--orange` `--lime` `--purple` `--red` | `#ff2e93` `#00e0ff` `#19f5a8` `#ffd60a` `#ff8a00` `#b8ff1f` `#a46bff` `#ff4d5e` | `--accent` / `--c`: primary buttons, offset shadows, heading shadows. Always ink text on neon, never white |

Neon per demo: form mint, simple password cyan, multi-page lime, OTP pink, deep link orange, static OTP
purple, basic auth red, blocking UI yellow, sitemap cyan, iframe pink, slow orange, header lime,
cookie yellow, PDFs pink.

- Fonts: Bangers for headings, buttons and labels on stickers; Poppins for body text; `ui-monospace`
  for selectors, codes and credentials.
- **The wall** (`html` background in `index.html` and `css/demos.css`): `img/wall.webp`, a tall
  1280×3840 image that scrolls with the page (`top center / max(100%, 1200px) auto repeat-y`) under a
  35% ink veil. Its words come from `WORDS` in `tools/make-images.py`; `FEATURED` and `SPOTLIGHT` each get
  one clear, fully readable spot per 1000px. A leading `~` crosses a word out. Never `position: fixed`.
- **Posters are frosted glass**: 30% `--paper` over the pre-blurred wall, 3px `--ink` border,
  `box-shadow: 8px 8px 0 var(--accent), 8px 8px 0 3px var(--ink)`. A poster opts in with `--frost: 1`
  and paints `img/wall-frost.webp`; `js/frost.js` lines that image up with the wall behind it. Copy the
  existing poster rule in `css/demos.css` (or `.demo-card` in `index.html`) rather than writing a new one.
  Panels inside a poster: 40% accent tint (`color-mix`) with a 2px dashed ink border.
- **Never use `backdrop-filter`.** A live blur over the scrolling wall drops scrolling to ~35fps; the
  baked frost looks the same at 60fps. Keep animations and transitions off the wall.
- **Text on glass** gets a soft white glow (`text-shadow: 0 0 1px #fff, 0 0 3px rgb(255 255 255 / .9),
  0 0 6px rgb(255 255 255 / .6)`), never a hard outline. Buttons, inputs, `code`, route tags, dark bars
  and state badges have solid backgrounds and no glow. Card descriptions are ink, 500, `.95rem`;
  credentials `.92rem` mono.
- Buttons: one neon primary per card or form (ink text, 4px ink shadow); secondary actions are white
  outlined buttons or underlined links. Hover swaps colours. **Never transform or reposition a link or
  button**, the scanner clicks them and the home page's stretched card link breaks.
- Errors `#ffe0e6` / `#7a0021`, success mint with ink text.
- Child pages get their look from `css/demos.css`; extend it rather than restyling inside the page.
  Keep each page's own `<style>` for layout and JS state only.
- Keep visible focus states (3px ink outline plus a yellow ring) and AA contrast. Respect
  `prefers-reduced-motion`.
- Home page hero: the wall plus an ink gradient on the left that fades out at the bottom, no border
  line and no image. Headline "With great pages come great test cases", line under it "You shall not pass… without a password".
- Favicon: `img/favicon.svg` on every page (the WD sticker). There is no `/favicon.ico`: the
  header and cookie authed pages use that missing image as a deliberate a11y issue.
- Before finishing a visual change, check scrolling stays at 60fps on the home page and a child page
  (no frame over 33ms while scrolling top to bottom).

## No ticket numbers

Do not put Jira keys (for example `CN-…` or `A11Y-…`) anywhere in this repo: page text, card titles, code
comments, file names, commit messages, PR titles or PR descriptions. Describe the behaviour instead.

## Run locally

```bash
npm install
PORT=3000 npm start   # http://localhost:3000
```
