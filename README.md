# omnimo.ai — site

Static site for **Omnimo** (the iOS/Mac AI chat app, App Store id 6504996891, called
privateSLM until October 2026): the landing page, support, privacy policy and the blog.

The site is at `https://omnimo.ai` (since 27 December 2026; before that, `www.privateslm.dev`).
A push to `main` deploys it to the Vercel project `privateslm-site`. Both domains are
registered with Vercel and attached to that project; `www.omnimo.ai` redirects to
`omnimo.ai`. **Keep `privateslm.dev` renewed and attached**: `vercel.json` forwards every
page of it to the same page here, app builds open `/privacy` and `/support` there, and old
builds read `models.json` there, which is served on both domains and not forwarded.

GitHub Pages still serves a copy at `mega-studios.github.io/privateslm-site/` for old
builds; its canonical links point to `omnimo.ai`.

## The desktop app's requests

The OmniMo app for Mac and Windows talks to this site: people sign in to it at `/device`,
and it asks `/api/…` for its models, its chat and its limits. None of that lives here.
`middleware.js` passes `/api/*` and `/device` on to the gateway (repository
`Mega-Studios/omnimo`, `gateway/`, a Cloudflare Worker) and streams the answers back; the
domain's DNS is at Vercel, so the Worker cannot take those paths itself. Everything else
is the static site, as before.

Set `PROXY_SECRET` in the Vercel project (Production) to the same value as the Worker's
`PROXY_SECRET` secret. With it the gateway believes the visitor's address and country as
Vercel reports them; without it every request looks like it comes from Vercel, and the
gateway's per-address limits on sign-ins count everybody together.

## The look

`assets/style.css` is the whole design. `scripts/layout.py` holds the parts every page
shares: the top bar, the home page's left rail, the prompt box, the "Continue in the app"
window and the footer, in six languages. `gen_pages.py` puts them in the generated pages and
`promo.py` in the hand-written ones (home, support, privacy, blog), so **change them in
`layout.py`, not in the HTML**. `assets/app.js` runs the menus, the prompt box and the blog
search. There is no web version of Omnimo: the prompt box copies the text on the visitor's
own device and shows the App Store links; it sends nothing anywhere.

A tool page may only claim what the released app does. Check a new claim against the app
repo's release commit, not its `main`.

## Visitor counts

`assets/site.js` loads Vercel Web Analytics (no cookies) and sends an "App Store" event
when a link to the App Store is pressed, with the page it was pressed on. It runs only on
`omnimo.ai`. `scripts/promo.py` puts the tag in every page. `privacy.html`, "This website",
describes it: change both together.

## MegaBrain promotion

Every blog post ends with an orange banner for MegaBrain. The bar that ran across the top
of every page was taken off on 27 December 2026, on the owner's word: the site sends people
to the App Store. The banner comes from `scripts/promo.py`:

```
python3 scripts/promo.py
```

The same script puts Safari's Smart App Banner for Omnimo
(`<meta name="apple-itunes-app" content="app-id=6504996891">`) in the `<head>` of every
page. It is idempotent, and `gen_blog_meta.py` calls it when it finishes, so new pages
get all of it without a separate step. The wording and the link are in
that script; the colours are in `assets/style.css` under "MegaBrain promotion".

## Blog posts (SEO)

Every post needs a `<title>`, a meta description, a canonical link and a date in
`<div class="meta">` ("July 20, 2026 · 8 min read"). The rest is generated — run this
after adding or editing a post:

```
python3 scripts/gen_blog_meta.py
```

It writes the Open Graph tags, the Twitter card and the `BlogPosting` structured data
into the post's `<head>` (between the `seo:start` / `seo:end` comments — do not edit
by hand) and adds the post to `sitemap.xml`. The preview image is the first image in
the article, or `assets/og-default.png`. To mark a revision, write
"Updated October 11, 2026" in the meta line.

## Generated pages: compare, models, prompts, guides, translations

```
python3 scripts/gen_pages.py     # write the pages, their .md copies, sitemap and llms.txt
python3 scripts/check_site.py    # links, anchors, markup, JSON-LD, sitemap, hreflang
```

`gen_pages.py` writes these pages from the data in `scripts/pagedata/` (the words live
there; the script only lays them out — do not edit the generated HTML by hand):

| Path | What | Data |
|---|---|---|
| `/tools/` | the list of tools and a page for each one | `tools.py`, laid out by `toolpages.py` |
| `/pricing.html`, `/download.html`, `/brand.html` | plans, App Store links, name and icon | `toolpages.py` |
| `/facts.html` | the fact sheet: models, prices, limits, privacy, changes | `guides.py` |
| `/compare/` | Omnimo vs ChatGPT, Perplexity, Poe, ChatOn, Genie, Nova, ChatNow, Fello AI, AllChat, TypingMind | `compare.py`, `competitors.py` |
| `/alternatives/` | alternatives to ChatGPT Plus, Poe, ChatOn, the Claude app, Private LLM | `compare.py` |
| `/models/` | every cloud model Omnimo offers, by family, and model-vs-model pages | `models.py` |
| `/use-cases/` | summarize a PDF, homework, translate, email, photo questions, images | `usecases.py` (words), `toolpages.py` (layout) |
| `/prompts/` | the prompt library: 8 categories, 64 prompts | `prompts.py` |
| `/status/` | "Is ChatGPT / Claude / Gemini down?": links to the official status pages, no live status | `status.py` |
| `/best/`, `/guides/` | the best AI chat apps for iPhone; Apple Intelligence with GPT, Claude and Gemini; free offline AI | `guides.py` |
| `/es/ /de/ /fr/ /pt-br/ /ja/` | the home page with its FAQ and five compare pages, with hreflang | `i18n*.py` |

Facts about Omnimo come from the app repo (`appstore/metadata/en-US/`,
`docs/monetization.md`, `gateway/src/catalog.ts`); `models.py` copies the catalog, so
**when the gateway's catalog changes, change `CATALOG` there**. Facts about other apps
are in `competitors.py`, read from their US App Store listings and in-app purchase lists
with the date; re-read them before changing a price. Message counts are never given as
numbers ("a few a day", "hundreds a day"): they change with a gateway deploy. The fact
sheet's JSON-LD is copied from the home page's, so the two can't disagree.

Pages marked `md` also get a Markdown copy next to them (`/facts.md`,
`/compare/omnimo-vs-chatgpt.md`...), as do the home page (`/index.md`) and the rename
post; `llms.txt` lists them in a generated block between `pages:start` and `pages:end`.
`vercel.json` serves `.md` as `text/markdown`.

The prompt pages copy the prompt and link to the App Store. They do not deep-link into
the app: Omnimo declares a `privateslm://` scheme, but only the widget uses it and the
app's `onOpenURL` handles files only, so a link could not carry a prompt.

## The old model pages

The GGUF model pages privateSLM had under `/models/` went with the rename; `vercel.json`
sends each of the 22 old addresses (`/models/*-q4.html`) to
`blog/privateslm-is-now-omnimo.html` with a 301, and `/models/` is now Omnimo's model
list. **`models.json` stays:** privateSLM builds from before the rename fetch it from
`https://www.privateslm.dev/models.json`, and `bench/build_posts.py` reads it.

The four hand-written privateSLM-era compare pages (`compare/*-vs-privateslm.html`,
`offline-ai-chat-iphone.html`, `private-llm-alternatives.html`) compare privateSLM, the
offline app; each carries an archive note, and `llms.txt` lists them under its archive
heading.

## Search engines and assistants

ChatGPT's web search reads Bing's index, so a page Bing has not crawled does not
exist for it.

- `llms.txt` is the site in one text file for assistants, written by hand. Its
  summary, "Facts" and "Questions" must match the app and the App Store (the app
  repo's `appstore/metadata/en-US/` and `docs/monetization.md`): when a price, a
  model family or a minimum OS changes, change it there, in the home page's facts
  table and FAQ, and in the home page's JSON-LD (`SoftwareApplication` and
  `FAQPage`), all four together.
- IndexNow: the key is served at `/b554a11595e2c5a99c976126fb9e55bb.txt`. After a
  deploy, `python3 scripts/indexnow.py` sends the whole sitemap to Bing and the
  other IndexNow engines; `python3 scripts/indexnow.py /compare/x.html` sends one
  page.
- `vercel.json` sends `/circuitai/` to circuitapp.app: CircuitAI became Circuit, an
  app blocker, in September 2026. `circuitai/index.html` does the same for hosts
  without that rule (GitHub Pages).
- `privateslm.app` is not ours. It was registered at GoDaddy on 2026-02-23 by
  someone else and shows a parking page; every domain we own is in Vercel. Never
  link to it — the site is `omnimo.ai`.
