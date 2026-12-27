"""The frame every page shares: the top bar, the home page's side rail, the big footer,
and the prompt box that hands a question over to the app.

There is no web version of Omnimo. The prompt box copies what was typed and opens a
dialog with the App Store links (assets/app.js); nothing typed is sent anywhere.

promo.apply() puts the bar and the footer into the hand-written pages (blog posts,
support, privacy, the home page); gen_pages.py uses the same functions for the
generated ones. Links here are root links ("/tools/"); the callers make them relative.
"""

import re

from pagedata.common import APP_STORE, LANGS
from pagedata.tools import GROUPS, footer_links

IPHONE = APP_STORE + "?platform=iphone"
MAC = APP_STORE + "?platform=mac"

HOMES = {"index.html": "en", "es/index.html": "es", "de/index.html": "de", "fr/index.html": "fr",
         "pt-br/index.html": "pt-BR", "ja/index.html": "ja"}

# The words of the frame. Tools, guides and the blog are in English only, so the other
# languages get the short menu and a footer without the list of tools.
WORDS = {
    "en": {"tools": "Tools", "models": "Models", "compare": "Compare", "pricing": "Pricing", "blog": "Blog",
           "home": "Home", "more": "More", "get": "Get the app", "mac": "For Mac", "iphone": "For iPhone and iPad",
           "tagline": "Every top AI model in one app for iPhone, iPad and Mac", "product": "Product",
           "company": "Company", "download": "Download", "lang": "Languages", "menu": "Menu",
           "ph": "Ask anything, create anything", "send": "Continue in the app", "model": "Model",
           "dlg": "Continue in the Omnimo app",
           "dlg_text": "Omnimo works on your iPhone, iPad and Mac, not in the browser. Your text is copied: open the "
                       "app and paste it into a chat.",
           "dlg_empty": "Omnimo works on your iPhone, iPad and Mac, not in the browser.",
           "qr": "Scan with your iPhone or iPad", "close": "Close", "skip": "Skip to content"},
    "es": {"compare": "Comparativas", "pricing": "Precios", "home": "Inicio", "models": "Modelos",
           "get": "Descargar la app", "mac": "Para Mac", "iphone": "Para iPhone y iPad",
           "tagline": "Los mejores modelos de IA en una sola app para iPhone, iPad y Mac", "product": "Producto",
           "company": "Omnimo", "download": "Descargar", "lang": "Idiomas", "menu": "Menú",
           "support": "Soporte", "privacy": "Privacidad", "facts": "Datos",
           "ph": "Pregunta o crea lo que quieras", "send": "Continuar en la app", "model": "Modelo",
           "dlg": "Continúa en la app Omnimo",
           "dlg_text": "Omnimo funciona en tu iPhone, iPad y Mac, no en el navegador. Hemos copiado tu texto: abre la "
                       "app y pégalo en un chat.",
           "dlg_empty": "Omnimo funciona en tu iPhone, iPad y Mac, no en el navegador.",
           "qr": "Escanéalo con tu iPhone o iPad", "close": "Cerrar", "skip": "Ir al contenido"},
    "de": {"compare": "Vergleiche", "pricing": "Preise", "home": "Start", "models": "Modelle",
           "get": "App laden", "mac": "Für den Mac", "iphone": "Für iPhone und iPad",
           "tagline": "Alle führenden KI-Modelle in einer App für iPhone, iPad und Mac", "product": "Produkt",
           "company": "Omnimo", "download": "Laden", "lang": "Sprachen", "menu": "Menü",
           "support": "Support", "privacy": "Datenschutz", "facts": "Fakten",
           "ph": "Frag oder erstelle, was du willst", "send": "In der App weitermachen", "model": "Modell",
           "dlg": "In der Omnimo-App weitermachen",
           "dlg_text": "Omnimo läuft auf iPhone, iPad und Mac, nicht im Browser. Dein Text ist kopiert: Öffne die App "
                       "und füge ihn in einen Chat ein.",
           "dlg_empty": "Omnimo läuft auf iPhone, iPad und Mac, nicht im Browser.",
           "qr": "Mit iPhone oder iPad scannen", "close": "Schließen", "skip": "Zum Inhalt"},
    "fr": {"compare": "Comparatifs", "pricing": "Tarifs", "home": "Accueil", "models": "Modèles",
           "get": "Télécharger l’app", "mac": "Pour Mac", "iphone": "Pour iPhone et iPad",
           "tagline": "Les meilleurs modèles d’IA dans une seule app pour iPhone, iPad et Mac", "product": "Produit",
           "company": "Omnimo", "download": "Télécharger", "lang": "Langues", "menu": "Menu",
           "support": "Assistance", "privacy": "Confidentialité", "facts": "Fiche",
           "ph": "Demandez ou créez ce que vous voulez", "send": "Continuer dans l’app", "model": "Modèle",
           "dlg": "Continuez dans l’app Omnimo",
           "dlg_text": "Omnimo fonctionne sur iPhone, iPad et Mac, pas dans le navigateur. Votre texte est copié : "
                       "ouvrez l’app et collez-le dans une discussion.",
           "dlg_empty": "Omnimo fonctionne sur iPhone, iPad et Mac, pas dans le navigateur.",
           "qr": "À scanner avec votre iPhone ou iPad", "close": "Fermer", "skip": "Aller au contenu"},
    "pt-BR": {"compare": "Comparações", "pricing": "Preços", "home": "Início", "models": "Modelos",
              "get": "Baixar o app", "mac": "Para Mac", "iphone": "Para iPhone e iPad",
              "tagline": "Os melhores modelos de IA em um só app para iPhone, iPad e Mac", "product": "Produto",
              "company": "Omnimo", "download": "Baixar", "lang": "Idiomas", "menu": "Menu",
              "support": "Suporte", "privacy": "Privacidade", "facts": "Ficha",
              "ph": "Pergunte ou crie o que quiser", "send": "Continuar no app", "model": "Modelo",
              "dlg": "Continue no app Omnimo",
              "dlg_text": "O Omnimo funciona no iPhone, iPad e Mac, não no navegador. Seu texto foi copiado: abra o app "
                          "e cole em um chat.",
              "dlg_empty": "O Omnimo funciona no iPhone, iPad e Mac, não no navegador.",
              "qr": "Escaneie com seu iPhone ou iPad", "close": "Fechar", "skip": "Ir para o conteúdo"},
    "ja": {"compare": "比較", "pricing": "料金", "home": "ホーム", "models": "モデル",
           "get": "アプリを入手", "mac": "Mac版", "iphone": "iPhone・iPad版",
           "tagline": "主要なAIモデルを1つのアプリで。iPhone、iPad、Macに対応", "product": "製品",
           "company": "Omnimo", "download": "ダウンロード", "lang": "言語", "menu": "メニュー",
           "support": "サポート", "privacy": "プライバシー", "facts": "基本情報",
           "ph": "何でも質問、何でも作成", "send": "アプリで続ける", "model": "モデル",
           "dlg": "Omnimoアプリで続ける",
           "dlg_text": "OmnimoはiPhone、iPad、Macで使えるアプリで、ブラウザ版はありません。入力した文章をコピーしました。"
                       "アプリを開いてチャットに貼り付けてください。",
           "dlg_empty": "OmnimoはiPhone、iPad、Macで使えるアプリで、ブラウザ版はありません。",
           "qr": "iPhoneまたはiPadで読み取る", "close": "閉じる", "skip": "本文へ"},
}

# One-stroke icons, drawn for this site.
ICONS = {
    "tools": '<rect x="4" y="4" width="6.5" height="6.5" rx="1.6"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.6"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.6"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.6"/>',
    "home": '<path d="M4 11.2 12 4.5l8 6.7V19a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 19z"/><path d="M9.5 20.5v-5h5v5"/>',
    "models": '<circle cx="12" cy="12" r="3"/><circle cx="12" cy="12" r="8.2"/><path d="M12 3.8V9M12 15v5.2"/>',
    "more": '<path d="M5.5 12h.01M12 12h.01M18.5 12h.01" stroke-width="2.6"/>',
    "app": '<rect x="7" y="3.5" width="10" height="17" rx="2.4"/><path d="M11 17.7h2"/>',
    "slides": '<rect x="3.8" y="5" width="16.4" height="11" rx="1.8"/><path d="M12 16v3.5M8.5 19.5h7M8 12.4V10M12 12.4V8.4M16 12.4v-1.6"/>',
    "sheets": '<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M4 9.3h16M4 14.6h16M9.5 4v16"/>',
    "docs": '<path d="M6.5 3.8h7.7l4.3 4.3v12.1h-12z"/><path d="M9.3 12h6M9.3 15.6h6"/>',
    "pdf": '<path d="M6.5 3.8h7.7l4.3 4.3v12.1h-12z"/><path d="M14 4v4.3h4.3M9.3 16.6l2.7-4.8 2.7 4.8z"/>',
    "image": '<rect x="3.8" y="4.8" width="16.4" height="14.4" rx="2.2"/><circle cx="9" cy="10" r="1.6"/><path d="m5 17 4.6-3.9 2.9 2.3 3-3 3.6 3.7"/>',
    "video": '<rect x="3.8" y="6" width="11.4" height="12" rx="2.2"/><path d="m15.2 10.8 5-2.6v7.6l-5-2.6z"/>',
    "photo": '<path d="m5 19 9.2-9.2M12.6 8.2l3.2 3.2"/><path d="M17.5 3.8v3.6M15.7 5.6h3.6M8 4.8v2.4M6.8 6h2.4M18.6 14.8v2.4M17.4 16h2.4"/>',
    "chat": '<path d="M12 4.2c4.7 0 8.2 3.1 8.2 7.1s-3.5 7.1-8.2 7.1c-.9 0-1.8-.1-2.6-.3l-4 1.9.9-3.5a6.6 6.6 0 0 1-2.500-5.200c0-4 3.500-7.100 8.200-7.100z"/>',
    "notes": '<rect x="9.200" y="3.800" width="5.600" height="10" rx="2.800"/><path d="M6 11.500a6 6 0 0 0 12 0M12 17.500v2.800"/>',
    "globe": '<circle cx="12" cy="12" r="8.200"/><path d="M3.800 12h16.400M12 3.800c2.300 2.300 3.400 5 3.400 8.200s-1.100 5.900-3.400 8.200c-2.300-2.300-3.400-5-3.400-8.200s1.100-5.900 3.400-8.200z"/>',
    "plus": '<path d="M12 5.500v13M5.500 12h13"/>',
    "enter": '<path d="M19 6v5.500a2 2 0 0 1-2 2H6M9.500 9.700 5.700 13.500l3.800 3.800"/>',
}


def icon(name: str) -> str:
    return (f'<svg class="i" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>')


def home_href(lang: str) -> str:
    return LANGS[lang]["home"]


def words(lang: str) -> dict:
    return WORDS[lang]


def lang_menu(lang: str, alternates=None) -> str:
    items = []
    for code, info in LANGS.items():
        href = home_href(code)
        if alternates and code in alternates:
            href = "/" + re.sub(r"index\.html$", "", alternates[code])
        current = ' aria-current="true"' if code == lang else ""
        items.append(f'<a href="{href}" hreflang="{code}" lang="{code}"{current}>{info["name"]}</a>')
    return (f'<details class="pick"><summary>{icon("globe")}<span>{LANGS[lang]["name"]}</span></summary>'
            f'<div class="pop">{"".join(items)}</div></details>')


def menu(lang: str) -> list:
    w = WORDS[lang]
    if lang == "en":
        return [(w["tools"], "/tools/"), (w["models"], "/models/"), (w["compare"], "/compare/"),
                (w["pricing"], "/pricing.html"), (w["blog"], "/blog/")]
    home = home_href(lang)
    return [(w["models"], f"{home}#models"), (w["compare"], f"{home}#compare"), (w["pricing"], f"{home}#facts")]


def logo(lang: str) -> str:
    return (f'<a class="logo" href="{home_href(lang)}"><img src="/assets/favicon.png" alt="" width="28" height="28">'
            f"<span>Omnimo</span></a>")


def header(path: str, lang: str = "en", alternates=None) -> str:
    w = WORDS[lang]
    if path in HOMES:
        return home_header(lang, alternates)
    links = "".join(f'<a href="{href}">{label}</a>' for label, href in menu(lang))
    download = "/download.html" if lang == "en" else APP_STORE
    return f"""  <header class="top">
    <div class="bar">
      {logo(lang)}
      <nav class="menu" aria-label="{w['menu']}">{links}</nav>
      <div class="right">{lang_menu(lang, alternates)}<a class="get" href="{download}">{w['get']}</a></div>
    </div>
  </header>"""


def home_header(lang: str, alternates) -> str:
    """The home page: a rail of icons on the left, the two apps at the top right."""
    w = WORDS[lang]
    home = home_href(lang)
    rail = [("home", w["home"], home, True)]
    if lang == "en":
        rail = [("tools", w["tools"], "/tools/", False)] + rail + [("models", w["models"], "/models/", False)]
        more = [("Prompts", "/prompts/"), ("Use cases", "/use-cases/"), ("Compare", "/compare/"),
                ("Alternatives", "/alternatives/"), ("Pricing", "/pricing.html"), ("Blog", "/blog/"),
                ("AI status pages", "/status/"), ("Support", "/support.html")]
    else:
        rail += [("models", w["models"], f"{home}#models", False)]
        more = [(w["compare"], f"{home}#compare"), (w["pricing"], f"{home}#facts"), (w["support"], "/support.html"),
                (w["privacy"], "/privacy.html")]
    items = "".join(f'<a href="{href}"{" aria-current=" + chr(34) + "page" + chr(34) if on else ""}>'
                    f'<b>{icon(name)}</b><span>{label}</span></a>' for name, label, href, on in rail)
    pop = "".join(f'<a href="{href}">{label}</a>' for label, href in more)
    more_label = w.get("more", w["menu"])
    return f"""  <header class="top home">
    <nav class="rail" aria-label="{w['menu']}">
      <a class="mark" href="{home}"><img src="/assets/favicon.png" alt="Omnimo" width="32" height="32"></a>
      {items}<details class="pick"><summary><b>{icon("more")}</b><span>{more_label}</span></summary><div class="pop">{pop}</div></details>
      <a class="last" href="{APP_STORE}"><b>{icon("app")}</b><span>{w['download']}</span></a>
    </nav>
    <div class="right">{lang_menu(lang, alternates)}<a class="line" href="{MAC}">{w['mac']}</a><a class="get" href="{IPHONE}">{w['iphone']}</a></div>
  </header>"""


def footer(path: str, lang: str = "en", alternates=None) -> str:
    w = WORDS[lang]
    home = home_href(lang)

    def column(title, links):
        return (f'<div><h2>{title}</h2><ul>'
                + "".join(f'<li><a href="{h}">{t}</a></li>' for t, h in links) + "</ul></div>")

    if lang == "en":
        product = [("All tools", "/tools/"), ("Models", "/models/"), ("Use cases", "/use-cases/"),
                   ("Prompt library", "/prompts/"), ("Pricing", "/pricing.html"), ("Omnimo for Mac", "/download.html#mac"),
                   ("Omnimo for iPhone and iPad", "/download.html#iphone")]
        company = [("Blog", "/blog/"), ("Comparisons", "/compare/"), ("Alternatives", "/alternatives/"),
                   ("Fact sheet", "/facts.html"), ("Help and support", "/support.html"), ("Brand", "/brand.html"),
                   ("AI status pages", "/status/"), ("Privacy", "/privacy.html"),
                   ("Terms", "https://www.apple.com/legal/internet-services/itunes/dev/stdeula/")]
    else:
        product = [(w["home"], home), (w["models"], f"{home}#models"), (w["compare"], f"{home}#compare"),
                   (w["pricing"], f"{home}#facts")]
        company = [(f"{w['facts']} (English)", "/facts.html"), (f"{w['support']} (English)", "/support.html"),
                   (f"{w['privacy']} (English)", "/privacy.html"), ("Blog (English)", "/blog/")]
    langs = []
    for code, info in LANGS.items():
        href = home_href(code)
        if alternates and code in alternates:
            href = "/" + re.sub(r"index\.html$", "", alternates[code])
        langs.append(f'<li><a href="{href}" hreflang="{code}" lang="{code}">Omnimo {info["name"]}</a></li>')
    tools = ""
    if lang == "en":
        blocks = "".join(
            f"<h3>{name}</h3><ul>" + "".join(f'<li><a href="{h}">{t}</a></li>' for t, h in links) + "</ul>"
            for name, links in footer_links())
        tools = (f'\n    <div class="alltools"><div class="head"><h2>Tools</h2><a href="/tools/">Browse all tools</a></div>'
                 f'<div class="columns">{blocks}</div></div>')
    return f"""  <footer class="site">
    <div class="inner">
    <div class="brand">{logo(lang)}<p>{w['tagline']}</p></div>
    <div class="cols">{column(w['product'], product)}<div><h2>{w['lang']}</h2><ul>{''.join(langs)}</ul></div>{column(w['company'], company)}<div><h2>{w['download']}</h2>{badges(lang)}</div></div>{tools}
    <div class="end"><span>© 2026 Omnimo</span>{lang_menu(lang, alternates)}</div>
    </div>
  </footer>"""


def badges(lang: str = "en") -> str:
    w = WORDS[lang]
    return (f'<div class="badges"><a class="badge" href="{IPHONE}"><small>App Store</small>{w["iphone"]}</a>'
            f'<a class="badge" href="{MAC}"><small>Mac App Store</small>{w["mac"]}</a></div>')


def composer(lang: str = "en", placeholder: str = None, chips=(), models=()) -> str:
    """The prompt box. Without JavaScript it is a link to the App Store."""
    w = WORDS[lang]
    ph = (placeholder or w["ph"]).replace('"', "&quot;")
    pick = ""
    if models:
        options = "".join(f"<option>{m}</option>" for m in models)
        pick = f'<select name="model" aria-label="{w["model"]}">{options}</select>'
    chip_html = ""
    if chips:
        chip_html = '\n    <div class="chips">' + "".join(
            f'<button type="button" data-prompt="{p.replace(chr(34), "&quot;")}">{label}</button>'
            for label, p in chips) + "</div>"
    return f"""    <form class="composer" action="{APP_STORE}" method="get" data-composer>
      <textarea rows="2" maxlength="4000" aria-label="{ph}" placeholder="{ph}"></textarea>
      <div class="row">{pick}<button class="send" type="submit" aria-label="{w['send']}" title="{w['send']}">{icon("enter")}</button></div>
    </form>{chip_html}"""


# The four groups of icons under the prompt box: (caption, [(icon, colour, label, tool page)]).
# Tool pages are in English only, so the other languages link to the App Store.
SUITES = {
    "en": ("AI models", "AI office", "AI creation", "More",
           ("Slides", "Sheets", "Docs", "PDF", "Image", "Video", "Photo filters", "AI chat", "Meeting notes", "All tools")),
    "es": ("Modelos de IA", "Oficina con IA", "Creación con IA", "Más",
           ("Diapositivas", "Tablas", "Textos", "PDF", "Imagen", "Vídeo", "Filtros", "Chat", "Reuniones", "App Store")),
    "de": ("KI-Modelle", "Büro mit KI", "Kreativ mit KI", "Mehr",
           ("Folien", "Tabellen", "Texte", "PDF", "Bild", "Video", "Filter", "Chat", "Meetings", "App Store")),
    "fr": ("Modèles d’IA", "Bureau avec IA", "Création avec IA", "Plus",
           ("Diapos", "Tableaux", "Textes", "PDF", "Image", "Vidéo", "Filtres", "Chat", "Réunions", "App Store")),
    "pt-BR": ("Modelos de IA", "Escritório com IA", "Criação com IA", "Mais",
              ("Slides", "Tabelas", "Textos", "PDF", "Imagem", "Vídeo", "Filtros", "Chat", "Reuniões", "App Store")),
    "ja": ("AIモデル", "AIオフィス", "AIクリエイティブ", "その他",
           ("スライド", "表", "文書", "PDF", "画像", "動画", "フィルター", "チャット", "議事録", "App Store")),
}
_APPS = [("slides", "or", "/use-cases/presentations.html"), ("sheets", "gr", "/tools/ai-sheets.html"),
         ("docs", "bl", "/tools/ai-docs.html"), ("pdf", "re", "/use-cases/summarize-pdf.html"),
         ("image", "pi", "/use-cases/image-generator.html"), ("video", "vi", "/tools/video-generator.html"),
         ("photo", "te", "/tools/photo-filters.html"), ("chat", "gy", "/tools/ai-chat.html"),
         ("notes", "or", "/use-cases/meeting-notes.html"), ("tools", "gy", "/tools/")]
PICK = ["GPT-6 Luna", "Claude Haiku 5.5", "Gemini 3.1 Flash-Lite", "DeepSeek V4 Flash", "Qwen 3.8 Flash", "GPT-6 Sol",
        "Claude Sonnet 5.5", "Claude Opus 5.5", "Gemini 3.1 Pro", "Grok 4.7", "Kimi K3", "Apple Intelligence"]


def suites(lang: str = "en") -> str:
    models, office, create, more, names = SUITES[lang]
    apps = []
    for (name, colour, link), label in zip(_APPS, names):
        link = link if lang == "en" else APP_STORE
        apps.append(f'<a class="app" href="{link}"><span class="c-{colour}">{icon(name)}</span>{label}</a>')
    team = "/models/" if lang == "en" else "#models"
    return f"""      <div class="suites">
        <div><h2>{models}</h2><p><a class="team" href="{team}"><span aria-hidden="true"><i class="t1">G</i><i class="t2">C</i><i class="t3">G</i><i class="t4">X</i></span>GPT · Claude · Gemini · Grok</a></p></div>
        <div><h2>{office}</h2><p>{"".join(apps[:4])}</p></div>
        <div><h2>{create}</h2><p>{"".join(apps[4:7])}</p></div>
        <div><h2>{more}</h2><p>{"".join(apps[7:])}</p></div>
      </div>"""


def first_screen(lang: str, h1: str, sub: str, note: str) -> str:
    """The home page's first screen: the title, the prompt box and the icons."""
    return f"""    <section class="first">
      <h1>{h1}</h1>
      <p class="sub">{sub}</p>
{composer(lang, models=PICK)}
{suites(lang)}
      <p class="note">{note}</p>
    </section>"""


def dialog(lang: str = "en") -> str:
    w = WORDS[lang]
    return f"""  <dialog id="get-app" aria-labelledby="get-app-title">
    <form method="dialog"><button class="x" aria-label="{w['close']}">×</button></form>
    <img src="/assets/favicon.png" alt="" width="56" height="56">
    <h2 id="get-app-title">{w['dlg']}</h2>
    <p class="copied">{w['dlg_text']}</p>
    <p class="empty">{w['dlg_empty']}</p>
    <p class="choice" data-label="{w['model']}"></p>
    {badges(lang)}
    <div class="qr"><img src="/assets/app-store-qr.png" alt="QR code: Omnimo on the App Store" width="124" height="124" loading="lazy"><span>{w['qr']}</span></div>
  </dialog>"""


_HEADER = re.compile(r'[ \t]*(?:<nav>.*?</nav>|<header class="top.*?</header>)', re.S)
_FOOTER = re.compile(r'[ \t]*<footer.*?</footer>', re.S)


def frame(text: str, path: str, relative) -> str:
    """Give a hand-written page the current bar and footer."""
    lang = HOMES.get(path, "en")
    alternates = {code: p for p, code in HOMES.items()} if path in HOMES else None
    text = _HEADER.sub(lambda _: relative(path, header(path, lang, alternates)), text, count=1)
    parts = list(_FOOTER.finditer(text))
    if parts:
        last = parts[-1]
        text = text[:last.start()] + relative(path, footer(path, lang, alternates)) + text[last.end():]
    return text


__all__ = ["GROUPS", "header", "footer", "composer", "dialog", "badges", "icon", "frame", "words", "first_screen"]
