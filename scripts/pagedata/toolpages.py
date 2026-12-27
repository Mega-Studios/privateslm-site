"""Lays out the pages in the site's workspace style: /tools/ and its pages, the use-case
pages, /pricing.html, /download.html and /brand.html. The words of the tools are in tools.py.
"""

import html
import re

import layout  # used only when a page is built: layout imports pagedata.tools itself

from .common import (APP_STORE, CHECKED, CHECKED_TEXT, CREDITS_LINE, FINE_EN, FREE_MODELS, SITE, table)
from .tools import BY_SLUG, GROUPS, TOOLS, href
from .usecases import USE_CASES

CASES = {u["slug"]: u for u in USE_CASES}

# What a tool costs, as a question in its FAQ. "chat": the free plan covers it.
FREE = {
    "chat": ("Is it free?", "Yes, to start. The free plan has a few messages a day with cloud models and unlimited Apple "
             "Intelligence on supported devices. Omnimo Pro has every model and hundreds of messages a day."),
    "device": ("Is it free?", "Yes. These actions run on your device, so there is no daily limit."),
}
WEB = ("Can I use it in the browser?", "No, Omnimo has no web version. It is an app for iPhone, iPad and Mac. The box at the "
       "top of this page copies your text so you can paste it into the app.")

SHOTS = {
    "files": ("The Omnimo app saving an answer as a file", 1043), "meeting": ("Meeting notes in the Omnimo app", 1043),
    "slides": ("A presentation made in the Omnimo app", 1102), "research": ("A deep research report in the Omnimo app", 824),
    "documents": ("Document templates in the Omnimo app", 827), "my-files": ("My files in the Omnimo app", 749),
    "photo-filters": ("Photo filters in the Omnimo app", 1102), "snap": ("A question about a photo in the Omnimo app", 606),
    "images": ("Images made in the Omnimo app", 1043), "web": ("An answer with web sources in the Omnimo app", 486),
    "pdf": ("A PDF summary in the Omnimo app", 630),
}
WIDE = {"mac-models": "The list of models in Omnimo on a Mac", "mac-video": "A video made in Omnimo on a Mac",
        "mac-pdf": "A PDF summary in Omnimo on a Mac"}
LOOKS = {"watercolor": "Watercolor", "pencil": "Pencil sketch", "oil": "Oil painting", "anime": "Anime", "comic": "Comic book",
         "pixel": "Pixel art", "clay": "Clay figure", "sticker": "Sticker", "cinematic": "Film still",
         "vintage": "Vintage film", "studio": "Studio portrait", "golden": "Golden hour"}

_LINES = "<i></i><i></i><i></i>"
PAPERS = {
    "sheet": "<b>March budget</b><table><tr><th>Item</th><th>Plan</th><th>Actual</th></tr><tr><td>Rent</td><td>1,200</td><td>1,200</td></tr>"
             "<tr><td>Food</td><td>650</td><td>702</td></tr><tr><td>Transport</td><td>180</td><td>154</td></tr><tr><td>School</td><td>90</td><td>90</td></tr>"
             "<tr><td>Other</td><td>200</td><td>236</td></tr><tr><th>Total</th><th>2,320</th><th>2,382</th></tr></table>",
    "report": f"<b>Office move: status report</b><table><tr><th>Area</th><th>Status</th></tr><tr><td>Lease</td><td>Signed</td></tr><tr><td>Network</td>"
              f"<td>Ordered</td></tr><tr><td>Furniture</td><td>Late</td></tr></table><em>Summary</em>{_LINES}<em>Next steps</em>{_LINES}",
    "proposal": f"<b>Proposal: a five-page website</b><em>Scope</em>{_LINES}<em>Price</em><table><tr><th>Item</th><th>USD</th></tr><tr><td>Design</td>"
                f"<td>900</td></tr><tr><td>Build</td><td>1,200</td></tr><tr><td>Texts</td><td>300</td></tr><tr><th>Total</th><th>2,400</th></tr></table>",
    "agenda": "<b>Project kick-off · 45 min</b><table><tr><th>Time</th><th>Item</th></tr><tr><td>5 min</td><td>Who is who</td></tr><tr><td>10 min</td>"
              "<td>Goal and limits</td></tr><tr><td>15 min</td><td>Plan for the first month</td></tr><tr><td>10 min</td><td>Risks</td></tr><tr><td>5 min</td>"
              f"<td>Who does what</td></tr></table><em>Prepare before</em>{_LINES}",
    "resume": f"<b>Alex Sample</b>{_LINES}<em>Experience</em>{_LINES}{_LINES}<em>Education</em>{_LINES}<em>Skills</em>{_LINES}",
    "letter": f"<b>Dear Ms. Sample,</b>{_LINES}{_LINES}<em></em>{_LINES}{_LINES}<em></em>{_LINES}",
    "compare": "<b>Two robot vacuums</b><table><tr><th></th><th>Model A</th><th>Model B</th></tr><tr><td>Noise</td><td>Quieter</td><td>Louder</td></tr>"
               "<tr><td>Pet hair</td><td>Good</td><td>Very good</td></tr><tr><td>Mop</td><td>Yes</td><td>No</td></tr><tr><td>Bin</td><td>Small</td><td>Large</td></tr></table>"
               f"<em>In short</em>{_LINES}<em>Sources</em>{_LINES}",
    "trip": f"<b>Lisbon in three days</b><em>Day 1 · Alfama on foot</em>{_LINES}<em>Day 2 · Belém</em>{_LINES}<em>Day 3 · Market and sea</em>{_LINES}",
}


def esc(text: str) -> str:
    return html.escape(text, quote=False)


def visual(show: str) -> str:
    """The picture beside a tool's title: our own app, or a drawn example."""
    kind, _, what = show.partition(":")
    if kind == "screen":
        alt, height = SHOTS[what]
        return f'<figure><img class="screen" src="/assets/app/{what}.webp" alt="{alt}" width="620" height="{height}"></figure>'
    if kind == "wide":
        return (f'<figure class="wide"><img class="screen" src="/assets/app/{what}.webp" alt="{WIDE[what]}" width="1240" '
                'height="858"></figure>')
    if kind == "look":
        if what == "corgi":
            return ('<figure><img class="look" src="/assets/app/corgi.webp" alt="An AI-generated picture of a corgi" width="760" '
                    'height="760"><figcaption>Made with an image model in Omnimo</figcaption></figure>')
        return (f'<figure><img class="look" src="/assets/app/look-{what}.webp" alt="An example of the {LOOKS[what]} filter" '
                f'width="420" height="562"><figcaption>The {LOOKS[what]} filter</figcaption></figure>')
    if kind == "looks":
        pics = "".join(f'<img class="look" src="/assets/app/look-{k}.webp" alt="{LOOKS[k]}" width="420" height="562">'
                       for k in what.split(","))
        return f'<figure><div class="looks">{pics}</div><figcaption>Four of the twelve looks</figcaption></figure>'
    if kind == "paper":
        return f'<figure><div class="paper" aria-hidden="true">{PAPERS[what]}</div><figcaption>An example, not a real document</figcaption></figure>'
    ask, answer = what.split("|", 1)
    return (f'<figure class="talk"><p class="you">{esc(ask)}</p><p class="ai">{esc(answer)}</p>'
            '<figcaption>An example</figcaption></figure>')


def demo(items) -> str:
    parts = [f"<q>{esc(i[2:])}</q>" if i.startswith("q:") else f"<span>{esc(i)}</span>" for i in items]
    return f'<div class="demo" aria-hidden="true">{"".join(parts)}</div>'


def trail(crumbs) -> str:
    out = []
    for name, path in crumbs[:-1]:
        link = "/" if path == "index.html" else "/" + re.sub(r"index\.html$", "", path)
        out.append(f'<a href="{link}">{name}</a> › ')
    return f'  <nav class="trail" aria-label="Breadcrumbs">{"".join(out)}<span>{crumbs[-1][0]}</span></nav>'


def faq_block(faq, title="Questions") -> str:
    rows = "".join(f"\n        <div><h3>{q}</h3><p>{a}</p></div>" for q, a in faq)
    return f'    <section class="band"><h2>{title}</h2>\n      <div class="faq">{rows}\n      </div></section>'


def byline() -> str:
    return (f'    <p class="byline">Published by the Omnimo team · Last updated {CHECKED_TEXT} · Checked against version 2.8.0 '
            f'of the app · <a href="/facts.html">Fact sheet</a><br>{FINE_EN}</p>')


def shell(path: str, main: str) -> str:
    return "\n".join([layout.header(path), "  <main>", main, "  </main>", layout.footer(path), layout.dialog()])


def from_use_case(tool) -> dict:
    """The older use-case pages: the same words, in the new layout."""
    u = CASES[tool["slug"]]
    steps = list(zip(tool["names"], u["steps"], tool["demos"]))
    links = ", ".join(f'<a href="{h}">{label.lower() if label != "What is this?" else label}</a>' for h, label in u["prompts"])
    return {**tool, "h1": u["h1"], "title": u["title"], "desc": u["desc"], "lead": u["intro"], "steps": steps,
            "diff": [("Which model to pick", u["model"]), ("Where your data goes", u["privacy"]),
                     ("Prompts to start with", f"From the prompt library: {links}.")],
            "faq": u["faq"], "free": None}


def tool_page(tool) -> dict:
    t = from_use_case(tool) if tool.get("use") else tool
    path = href(tool)[1:]
    crumbs = ([("Home", "index.html"), ("Use cases", "use-cases/index.html")] if tool.get("use")
              else [("Home", "index.html"), ("Tools", "tools/index.html")]) + [(t["name"], path)]
    faq = list(t["faq"])
    if t.get("free"):
        faq.insert(0, FREE[t["free"]])
    if t["slug"] != "ai-chat":
        faq.append(WEB)
    steps = "".join(f"\n        <li>{demo(d)}<h3><b>{i}</b>{name}</h3><p>{text}</p></li>"
                    for i, (name, text, d) in enumerate(t["steps"], start=1))
    diff = "".join(f"\n        <div><h3>{name}</h3><p>{text}</p></div>" for name, text in t["diff"])
    odd = " odd" if len(t["diff"]) % 2 else ""
    more = "".join(f'<a href="{href(BY_SLUG[s])}">{BY_SLUG[s]["name"]}</a>' for s in t["more"])
    wide = " broad" if t["show"].startswith("wide:") else ""
    main = f"""{trail(crumbs)}
    <section class="hero{wide}">
      <div>
        <h1>{t['h1']}</h1>
        <p class="lead">{t['lead']}</p>
{layout.composer("en", t["ph"], t["chips"])}
        <p class="small">You finish in the app. <a href="{APP_STORE}">Get Omnimo for iPhone, iPad and Mac</a></p>
      </div>
      {visual(t["show"])}
    </section>
    <section class="band"><h2>How it works</h2>
      <ol class="steps">{steps}
      </ol></section>
    <section class="band"><h2>Good to know</h2>
      <div class="cards{odd}">{diff}
      </div></section>
{faq_block(faq)}
    <section class="band"><h2>More tools</h2>
      <div class="pills">{more}</div>
      <p class="all"><a href="/tools/">All tools</a></p></section>
{byline()}"""
    return {
        "path": path, "title": t["title"], "description": t["desc"], "h1": t["h1"], "schema": "WebPage", "updated": CHECKED,
        "raw": shell(path, main), "script": True, "faq": faq, "md": True, "crumbs": crumbs,
        "llms": "Use cases" if tool.get("use") else "Tools", "og_type": "website",
    }


def tools_index() -> dict:
    path = "tools/index.html"
    crumbs = [("Home", "index.html"), ("Tools", path)]
    shelves = "\n".join(
        f'    <section class="shelf"{" id=" + chr(34) + "files" + chr(34) if g == GROUPS[1] else ""}><h2>{g}</h2>\n      <div class="toolgrid">'
        + "".join(f'<a href="{href(t)}">{t["name"]}</a>' for t in TOOLS if t["group"] == g) + "</div></section>"
        for g in GROUPS)
    models = "".join(f'<a href="{h}">{n}</a>' for n, h in dict(layout.footer_links())["AI models"])
    main = f"""{trail(crumbs)}
    <section class="mast"><h1>Everything you can do in Omnimo</h1>
      <p>{len(TOOLS)} tools for writing, files, research, study, pictures and sound, all in one app for iPhone, iPad and Mac.</p></section>
{shelves}
    <section class="shelf"><h2>AI models</h2>
      <div class="toolgrid">{models}</div></section>
{byline()}"""
    return {
        "path": path, "title": "All AI tools in Omnimo: chat, files, writing, images, video — iPhone, iPad and Mac",
        "description": f"{len(TOOLS)} things to do with AI in one app: chat with GPT-6, Claude and Gemini, make files, write, "
                       "research, translate, transcribe, and create images and video.",
        "h1": "Everything you can do in Omnimo", "schema": "CollectionPage", "updated": CHECKED, "raw": shell(path, main),
        "script": True, "crumbs": crumbs, "llms": "Tools", "og_type": "website",
        "extra_ld": [{"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": t["name"], "url": SITE + href(t)} for i, t in enumerate(TOOLS, 1)]}],
    }


def pricing() -> dict:
    path = "pricing.html"
    crumbs = [("Home", "index.html"), ("Pricing", path)]
    faq = [
        ("What do I get without paying?", f"Unlimited Apple Intelligence on supported devices, a few messages a day with {FREE_MODELS}, "
         "one image a day, and saving answers as files."),
        ("How does the free trial work?", "The weekly plan has a 3-day trial and the yearly plan a 1-week trial, for new subscribers. "
         "Apple starts charging when the trial ends unless you cancel at least 24 hours before."),
        ("How do I cancel?", "In your Apple Account settings, under Subscriptions. Pro keeps working until the end of the period you paid for."),
        ("What are credits for?", "Images, videos and photo filters. Each model costs a set number of credits, shown before you start. "
         "Pro includes credits every period, and packs can be bought with or without Pro."),
        ("Does one subscription cover all my devices?", "Yes, your iPhone, iPad and Mac with the same Apple Account."),
        ("Why is the price in my App Store different?", "These are US prices. Apple sets the price for each country, and the app shows yours."),
        ("Can I pay on this site?", "No. Subscriptions and credits are sold by Apple inside the app, and we never see your payment details."),
    ]
    compare = table(["", "Free", "Omnimo Pro"], [
        ["Apple Intelligence on the device", "Unlimited", "Unlimited"],
        ["Cloud models", "Five models", "All 32"],
        ["Cloud messages", "A few a day", "Hundreds a day, fewer for flagships"],
        ["Long documents", "Read in parts", "Read in one go"],
        ["Deep research", "No", "Yes"],
        ["Images", "One a day", "With credits included every period"],
        ["Video", "No", "With credits"],
        ["Save as PDF, Word, Excel, PowerPoint", "Yes", "Yes"],
        ["Your own assistants, voice, Ask Web", "Yes", "Yes"],
    ])
    main = f"""{trail(crumbs)}
    <section class="mast"><h1>Start free. Pay when you need every model.</h1>
      <p>Prices are for the US App Store. The app shows the price for your country.</p></section>
    <section class="band">
      <div class="plans">
        <div class="plan"><h2>Free</h2><p class="price">$0</p><p>For everyday questions</p>
          <ul><li>Apple Intelligence without a limit on supported devices, offline too</li><li>A few messages a day with {FREE_MODELS}</li>
          <li>One image a day</li><li>Answers saved as PDF, Word, Excel and PowerPoint</li><li>No account and no ads</li></ul>
          <a class="btn" href="{APP_STORE}">Get the app</a></div>
        <div class="plan pro"><h2>Omnimo Pro</h2><p class="price">$39.99 a year</p><p>or $9.99 a month, or $6.99 a week</p>
          <ul><li>All 32 cloud models, flagships included</li><li>Hundreds of messages a day</li><li>Long documents read in one go</li>
          <li>Deep research with sources</li><li>Images and video, with credits included every period</li></ul>
          <a class="btn solid" href="{APP_STORE}">Get the app</a>
          <p class="fine">Free trial: 1 week with the yearly plan, 3 days with the weekly plan. Renews automatically until cancelled.</p></div>
      </div>
      <p class="under">Credits: {CREDITS_LINE}</p></section>
    <section class="band"><h2>What each plan has</h2>
      <article>{compare}</article></section>
{faq_block(faq)}
{byline()}"""
    return {
        "path": path, "title": "Omnimo pricing: free plan, Pro at $9.99 a month, credits",
        "description": "Omnimo is free to start. Omnimo Pro is $6.99 a week, $9.99 a month or $39.99 a year in the US and opens all 32 "
                       "cloud models. What each plan includes, and how credits work.",
        "h1": "Omnimo pricing", "schema": "WebPage", "updated": CHECKED, "raw": shell(path, main), "script": True, "faq": faq,
        "md": True, "crumbs": crumbs, "llms": "Facts", "og_type": "website",
    }


def download() -> dict:
    path = "download.html"
    crumbs = [("Home", "index.html"), ("Download", path)]
    faq = [
        ("Is it one app or two?", "One. Omnimo is a single App Store app for iPhone, iPad and Mac, so Pro works on all of them with the same Apple Account."),
        ("Is there an Android or Windows version?", "No. Omnimo runs on iPhone, iPad and Mac."),
        ("Is there a web version?", "No. This site describes the app; the chat itself is in the app."),
        ("Do I need to sign up?", "No. There is no account. Open the app and ask."),
        ("How do I know it's the right app?", "The name is “Omnimo: AI Chat, Image &amp; Video” and the App Store id is 6504996891. It was called privateSLM until October 2026."),
    ]
    main = f"""{trail(crumbs)}
    <section class="mast"><h1>Get Omnimo for your iPhone, iPad and Mac</h1>
      <p>One App Store app for all three. It is free to download, and there is no account to create.</p></section>
    <section class="band" id="mac"><div class="duo">
      <div><h2>Omnimo for Mac</h2><p>A window of its own, a menu in the menu bar, and your PDFs, Word files and spreadsheets read on the Mac.</p>
        <p>macOS 14 or later. Apple Intelligence needs macOS 26 and an M1 chip or later.</p>
        <a class="btn solid" href="{layout.MAC}">Open the Mac App Store</a></div>
      <img class="screen wide" src="/assets/app/mac-models.webp" alt="Omnimo on a Mac" width="1240" height="858"></div></section>
    <section class="band" id="iphone"><div class="duo flip">
      <div><h2>Omnimo for iPhone and iPad</h2><p>Photograph something and ask about it, record a meeting, speak instead of typing, and add the widget to your Home Screen.</p>
        <p>iOS or iPadOS 17 or later. Apple Intelligence needs iOS or iPadOS 26 on a supported device.</p>
        <a class="btn solid" href="{layout.IPHONE}">Open the App Store</a>
        <p class="qrline"><img src="/assets/app-store-qr.png" alt="QR code: Omnimo on the App Store" width="112" height="112"> <span>Reading this on a computer? Scan the code with your iPhone or iPad.</span></p></div>
      <img class="screen" src="/assets/app/images.webp" alt="Omnimo on an iPhone" width="620" height="1043" loading="lazy"></div></section>
{faq_block(faq)}
{byline()}"""
    return {
        "path": path, "title": "Download Omnimo for Mac, iPhone and iPad",
        "description": "Get Omnimo from the App Store: one AI chat app for iPhone, iPad and Mac with GPT-6, Claude, Gemini and more. "
                       "System requirements and links.",
        "h1": "Get Omnimo", "schema": "WebPage", "updated": CHECKED, "raw": shell(path, main), "script": True, "faq": faq, "md": True,
        "crumbs": crumbs, "llms": "Facts", "og_type": "website",
    }


def brand() -> dict:
    path = "brand.html"
    crumbs = [("Home", "index.html"), ("Brand", path)]
    main = f"""{trail(crumbs)}
    <section class="mast"><h1>Writing about Omnimo</h1>
      <p>The name, the icon and a description you can copy.</p></section>
    <section class="band"><div class="duo">
      <div><h2>The icon</h2><p>Use it as it is: don't recolour it, stretch it or put it on a busy picture.</p>
        <a class="btn" href="/assets/app/omnimo-icon.png" download>Download the PNG, 512 × 512</a></div>
      <img src="/assets/app/omnimo-icon.png" alt="The Omnimo icon" width="220" height="220"></div></section>
    <section class="band"><h2>In words</h2>
      <div class="cards">
        <div><h3>The name</h3><p>Omnimo, with one capital letter. On the App Store: “Omnimo: AI Chat, Image &amp; Video”. Until October 2026 the app was called privateSLM.</p></div>
        <div><h3>In one sentence</h3><p>Omnimo is an AI chat app for iPhone, iPad and Mac that puts GPT-6, Claude, Gemini, Grok, DeepSeek and other models in one chat, with Apple Intelligence on the device.</p></div>
        <div><h3>What it is not</h3><p>Omnimo doesn't make the cloud models and is not affiliated with their makers. It is not related to Omni AI, Omnia or OMNI AI.</p></div>
        <div><h3>Facts and contact</h3><p>Models, prices and limits are on the <a href="/facts.html">fact sheet</a>. Questions: <a href="mailto:team@getmegabrain.com">team@getmegabrain.com</a>.</p></div>
      </div></section>
{byline()}"""
    return {
        "path": path, "title": "Omnimo brand: name, icon and description",
        "description": "How to write the name Omnimo, the app icon to download, and a one-sentence description to copy.",
        "h1": "Writing about Omnimo", "schema": "WebPage", "updated": CHECKED, "raw": shell(path, main), "script": True,
        "crumbs": crumbs, "llms": "Facts", "og_type": "website",
    }


def pages():
    return [tools_index(), *[tool_page(t) for t in TOOLS], pricing(), download(), brand()]
