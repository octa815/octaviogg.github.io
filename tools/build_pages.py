#!/usr/bin/env python3
"""Generates the static pages of the portfolio into the repo root.

The HTML files are committed, so GitHub Pages needs no build step. Edit copy or
the shared header/footer here, then run:  python3 tools/build_pages.py
"""
import json, os, html, re

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://octa815.github.io/octaviogg.github.io/"
EMAIL = "octavio.ogg+pf@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/octagg"
GITHUB = "https://github.com/octa815"
ITCH = "https://pocketboy-games.itch.io/towerhero"
PHONE_WA = "34694455979"
V = "20261202b"  # cache-busting for css/js

from urllib.parse import quote
MSG_ES = "Hola Octavio, he visto tu portfolio y me encantaría contratarte ;)"
MSG_EN = "Hi Octavio, I've seen your portfolio and I'd love to hire you ;)"
MSG_ZH = "你好 Octavio，我看過你的作品集，很想聘請你 ;)"
WA_ES, WA_EN, WA_ZH = quote(MSG_ES), quote(MSG_EN), quote(MSG_ZH)
MAIL_ES = f"mailto:{EMAIL}?subject={quote('Te he visto en tu portfolio')}&amp;body={quote(MSG_ES)}"
MAIL_EN = f"mailto:{EMAIL}?subject={quote('Found you through your portfolio')}&amp;body={quote(MSG_EN)}"
MAIL_ZH = f"mailto:{EMAIL}?subject={quote('從你的作品集找到你')}&amp;body={quote(MSG_ZH)}"


# Simplified Chinese: tools/zh_hans.json maps the exact Spanish string to its
# translation. Missing keys fall back to English and are listed after a build.
ZH_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "zh_hans.json")
ZH = json.load(open(ZH_PATH, encoding="utf-8")) if os.path.exists(ZH_PATH) else {}
ZH_MISSING = {}


def zh(es, en):
    if es in ZH:
        return ZH[es]
    ZH_MISSING[es] = en
    return en


def L(es, en, tag="span", cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<{tag}{c} lang="es">{es}</{tag}><{tag}{c} lang="en">{en}</{tag}>'
            f'<{tag}{c} lang="zh-Hans">{zh(es, en)}</{tag}>')


_TAG = re.compile(r"<[a-zA-Z][^<>]*\bdata-es-[^<>]*>")
_ATTR = re.compile(r'data-es-([a-z-]+)="([^"]*)"')


_EN_ONLY = re.compile(r"<[a-zA-Z][^<>]*\bdata-en-[^<>]*>")


def add_es_attrs(markup):
    """A tag with data-en-X but no data-es-X gets data-es-X from its current X."""
    def fix(m):
        tag = m.group(0)
        extra = []
        for attr in re.findall(r'data-en-([a-z-]+)="', tag):
            if f"data-es-{attr}=" in tag:
                continue
            cur = re.search(rf'(?<![\w-]){attr}="([^"]*)"', tag)
            if cur:
                extra.append(f'data-es-{attr}="{cur.group(1)}"')
        if not extra:
            return tag
        end = -2 if tag.endswith("/>") else -1
        return tag[:end] + " " + " ".join(extra) + tag[end:]
    return _EN_ONLY.sub(fix, markup)


def add_zh_attrs(markup):
    """Every data-es-X gets a data-zh-X sibling (translated or English fallback)."""
    markup = add_es_attrs(markup)
    def fix(m):
        tag = m.group(0)
        extra = []
        for attr, val in _ATTR.findall(tag):
            if f"data-zh-{attr}=" in tag:
                continue
            en = re.search(rf'data-en-{attr}="([^"]*)"', tag)
            en_val = html.unescape(en.group(1)) if en else html.unescape(val)
            extra.append(f'data-zh-{attr}="{html.escape(zh(html.unescape(val), en_val))}"')
        if not extra:
            return tag
        end = -2 if tag.endswith("/>") else -1
        return tag[:end] + " " + " ".join(extra) + tag[end:]
    return _TAG.sub(fix, markup)


# ---------- icons ----------
def icon(name, cls=""):
    p = {
        "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/>',
        "moon": '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
        "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
        "arrow-left": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
        "arrow-up": '<path d="M12 19V5M6 11l6-6 6 6"/>',
        "ext": '<path d="M7 17 17 7M8 7h9v9"/>',
        "download": '<path d="M12 3v12M7 10l5 5 5-5M5 21h14"/>',
        "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        "check": '<path d="m5 12 5 5L20 7"/>',
        "alert": '<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16h.01"/>',
        "close": '<path d="M6 6l12 12M18 6 6 18"/>',
        "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
        "home": '<path d="M4 11 12 4l8 7v8a1 1 0 0 1-1 1h-4v-6h-6v6H5a1 1 0 0 1-1-1z"/>',
        "grid": '<rect x="4" y="4" width="7" height="7"/><rect x="13" y="4" width="7" height="7"/><rect x="4" y="13" width="7" height="7"/><rect x="13" y="13" width="7" height="7"/>',
        "spark": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6.5 6.5l2.5 2.5M15 15l2.5 2.5M17.5 6.5 15 9M9 15l-2.5 2.5"/>',
        "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/>',
        "play": '<path d="M8 5v14l11-7z" fill="currentColor" stroke="none"/>',
    }
    brands = {
        "github": '<path fill="currentColor" d="M12 .5a11.5 11.5 0 0 0-3.64 22.41c.58.1.79-.25.79-.56v-2c-3.2.7-3.88-1.37-3.88-1.37-.52-1.33-1.28-1.69-1.28-1.69-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.7 1.26 3.36.96.1-.75.4-1.26.73-1.55-2.55-.29-5.24-1.28-5.24-5.69 0-1.26.45-2.29 1.19-3.1-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.77 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.81 1.19 1.84 1.19 3.1 0 4.42-2.7 5.4-5.26 5.68.41.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.56A11.5 11.5 0 0 0 12 .5z"/>',
        "linkedin": '<path fill="currentColor" d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.34V9h3.42v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/>',
        "itch": '<path fill="currentColor" d="M3.13 1.34C2.08 1.96.02 4.33 0 4.95v1.03c0 1.3 1.22 2.45 2.33 2.45 1.33 0 2.44-1.1 2.44-2.4 0 1.3 1.07 2.4 2.4 2.4 1.33 0 2.36-1.1 2.36-2.4 0 1.3 1.14 2.4 2.47 2.4h.02c1.33 0 2.47-1.1 2.47-2.4 0 1.3 1.03 2.4 2.36 2.4 1.33 0 2.4-1.1 2.4-2.4 0 1.3 1.11 2.4 2.44 2.4C22.78 8.43 24 7.28 24 5.98V4.95c-.02-.62-2.08-2.99-3.13-3.61-3.27-.11-5.53-.13-8.87-.13-3.34 0-7.9.05-8.87.13zm6.35 6.45a2.78 2.78 0 0 1-4.74 0 2.8 2.8 0 0 1-2.4 1.3c-.3 0-.62-.08-.87-.17-.36 3.83-.26 6.55.3 7.8 1.64 1.9 9.04 1.83 10.23 1.83 1.2 0 8.6.07 10.23-1.83.56-1.25.66-3.97.3-7.8-.25.09-.57.17-.87.17-1 0-1.9-.5-2.4-1.3a2.78 2.78 0 0 1-4.74 0 2.8 2.8 0 0 1-2.43 1.3 2.8 2.8 0 0 1-2.43-1.3h-.01l-.17-.02zM8.3 10.26c.8 0 1.52 0 2.4.97a19.6 19.6 0 0 1 2.6 0c.88-.97 1.6-.97 2.4-.97 2.4 0 3 3.54 3.84 6.53.78 2.78-.25 2.85-1.53 2.85-1.9-.07-2.95-1.45-2.95-2.83-1.05.17-2.27.26-3.06.26s-2.01-.09-3.06-.26c0 1.38-1.05 2.76-2.95 2.83-1.28 0-2.31-.07-1.53-2.85.84-3 1.43-6.53 3.84-6.53zM12 12.78s-2.28 2.1-2.7 2.84l1.5-.06v1.3c0 .07.6.04 1.2.01.6.03 1.2.06 1.2-.01v-1.3l1.5.06c-.42-.75-2.7-2.84-2.7-2.84z"/>',
        "whatsapp": '<path fill="currentColor" d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.26-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.5h-.57c-.2 0-.52.07-.8.37-.27.3-1.04 1.02-1.04 2.48s1.07 2.88 1.21 3.07c.15.2 2.1 3.2 5.08 4.49.71.3 1.26.49 1.7.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2-1.41.25-.7.25-1.29.18-1.41-.07-.13-.27-.2-.57-.35zM12.05 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26c0-5.45 4.44-9.88 9.9-9.88a9.83 9.83 0 0 1 9.88 9.89c0 5.45-4.44 9.88-9.89 9.88zm8.41-18.3A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.88 11.88 0 0 0 5.68 1.45h.01c6.55 0 11.89-5.34 11.89-11.89 0-3.18-1.24-6.16-3.48-8.41z"/>',
    }
    if name in brands:
        return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{brands[name]}</svg>'
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p[name]}</svg>'


# ---------- structured data ----------
PERSON = {
    "@type": "Person",
    "@id": BASE + "#person",
    "name": "Octavio Gregorio Guerrero",
    "alternateName": "Octavio GG",
    "url": BASE,
    "image": BASE + "assets/img/octavio-800.jpg",
    "email": "mailto:" + EMAIL,
    "jobTitle": "Ingeniero Multimedia · Game Developer · Project Manager",
    "address": {"@type": "PostalAddress", "addressLocality": "Elda", "addressRegion": "Alicante", "addressCountry": "ES"},
    "homeLocation": {"@type": "Place", "name": "Elda, Alicante, España"},
    "alumniOf": {"@type": "CollegeOrUniversity", "name": "Universidad de Alicante", "url": "https://www.ua.es"},
    "knowsLanguage": ["es", "en"],
    "knowsAbout": ["Desarrollo de videojuegos", "C++", "OpenGL", "Ensamblador Z80", "Gestión de proyectos", "React", "Node.js", "Blender", "Superresolución con IA", "Ingeniería de IA", "Impresión 3D", "Autodesk Fusion"],
    "hasCredential": {"@type": "EducationalOccupationalCredential", "name": "AI Engineer for Developers Associate", "credentialCategory": "certification", "recognizedBy": {"@type": "Organization", "name": "DataCamp"}, "url": "https://www.datacamp.com/certificate/AIEDA0019761862659"},
    "sameAs": [LINKEDIN, GITHUB, ITCH],
}


def crumbs_ld(items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate(items)],
    }


def ld(*nodes):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": list(nodes)}, ensure_ascii=False) + "</script>"


# ---------- chrome ----------
def head(*, path, title_es, title_en, desc_es, desc_en, ld_json="", robots="index,follow", og_type="website", base="", og_image="assets/img/og.jpg"):
    canonical = BASE + (path if path != "index.html" else "")
    base_tag = f'<base href="{base}">' if base else ""
    return f"""<!DOCTYPE html>
<html lang="es" data-es-title="{html.escape(title_es)}" data-en-title="{html.escape(title_en)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{base_tag}
<title>{html.escape(title_es)}</title>
<meta name="description" content="{html.escape(desc_es)}" data-es-content="{html.escape(desc_es)}" data-en-content="{html.escape(desc_en)}">
<meta name="robots" content="{robots}">
<meta name="author" content="Octavio Gregorio Guerrero">
<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#f4f1ea">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Octavio Gregorio">
<meta property="og:locale" content="es_ES">
<meta property="og:locale:alternate" content="en_GB">
<meta property="og:locale:alternate" content="zh_CN">
<meta property="og:title" content="{html.escape(title_es)}">
<meta property="og:description" content="{html.escape(desc_es)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{BASE}{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<script>(function(){{var r=document.documentElement,s;try{{s=localStorage}}catch(e){{}}var t=s&&s.getItem('theme'),l=s&&s.getItem('lang');r.dataset.theme=t||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');if(l==='en')r.lang='en';if(l==='zh')r.lang='zh-Hans';r.classList.add('js');setTimeout(function(){{if(!r.hasAttribute('data-ready'))r.classList.remove('js')}},4000)}})()</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300..700;1,9..144,300..400&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=Noto+Sans+SC:wght@400;500;700&family=Noto+Serif+SC:wght@600&display=swap">
<link rel="stylesheet" href="assets/css/site.css?v={V}">
<script src="assets/js/site.js?v={V}" defer></script>
{ld_json}
</head>
<body>
<a class="skip-link" href="#main">{L("Saltar al contenido", "Skip to content")}</a>
"""


def header(active=""):
    def nav(href, es, en, key):
        cur = ' aria-current="page"' if key == active else ""
        return f'<li><a href="{href}"{cur}>{L(es, en)}</a></li>'

    items = [
        ("index.html#trabajo", "Proyectos", "Work", "work"),
        ("index.html#ia", "IA", "AI", "ai"),
        ("index.html#sobre-mi", "Sobre mí", "About", "about"),
        ("index.html#formacion", "Formación", "Education", "edu"),
        ("index.html#faq", "FAQ", "FAQ", "faq"),
        ("elements.html", "Archivo", "Archive", "archive"),
        ("index.html#contacto", "Contacto", "Contact", "contact"),
    ]
    nav_html = "\n".join(nav(*i) for i in items)
    mob = "\n".join(f'<li><a href="{h}">{L(es, en)}{icon("arrow")}</a></li>'.replace("<svg ", '<svg width="18" ') for h, es, en, _ in items)
    return f"""<header class="site-header">
  <div class="wrap">
    <a class="brand" href="index.html" aria-label="Octavio Gregorio — inicio" data-es-aria-label="Octavio Gregorio — inicio" data-en-aria-label="Octavio Gregorio — home">
      <img src="assets/img/logo-96.webp" alt="" width="34" height="34">
      <span>Octavio GG <small>/ multimedia</small></span>
    </a>
    <nav class="site-nav" aria-label="{'Principal'}" data-en-aria-label="Main" data-es-aria-label="Principal">
      <ul>
{nav_html}
      </ul>
    </nav>
    <div class="tools">
      <div class="lang-switch" role="group" aria-label="Idioma" data-es-aria-label="Idioma" data-en-aria-label="Language"><button type="button" data-set-lang="es" lang="es" aria-label="Español">ES</button><button type="button" data-set-lang="en" lang="en" aria-label="English">EN</button><button type="button" data-set-lang="zh" lang="zh-Hans" aria-label="简体中文">中</button></div>
      <button class="icon-btn theme-toggle" type="button" aria-label="Activar modo oscuro" aria-pressed="false">{icon("moon", "i-moon")}{icon("sun", "i-sun")}</button>
      <a class="btn btn--sm btn--ink header-cv" href="cv_octavio_gregorio.pdf" download>{L("Descargar CV", "Download CV")}</a>
      <button class="icon-btn menu-btn" type="button" aria-expanded="false" aria-controls="mobile-menu" aria-label="Abrir menú"><span class="bars"><span class="bar"></span><span class="bar"></span></span></button>
    </div>
  </div>
</header>
<div class="mobile-menu" id="mobile-menu">
  <ul>
{mob}
  </ul>
  <a class="btn btn--primary" href="cv_octavio_gregorio.pdf" download>{icon("download")}{L("Descargar CV (PDF)", "Download CV (PDF)")}</a>
</div>
"""


def footer(mobile_cta=True):
    cta = f"""<nav class="tabbar" aria-label="Navegación rápida" data-es-aria-label="Navegación rápida" data-en-aria-label="Quick navigation">
  <a href="index.html#inicio">{icon("home")}<span>{L("Inicio", "Home")}</span></a>
  <a href="index.html#trabajo">{icon("grid")}<span>{L("Proyectos", "Work")}</span></a>
  <a href="index.html#ia">{icon("spark")}<span>{L("IA", "AI")}</span></a>
  <a href="index.html#sobre-mi">{icon("user")}<span>{L("Sobre mí", "About")}</span></a>
  <a class="tab-cta" href="index.html#contacto">{icon("mail")}<span>{L("Contacto", "Contact")}</span></a>
</nav>"""
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <a class="brand" href="index.html"><img src="assets/img/logo-96.webp" alt="" width="34" height="34" loading="lazy"><span>Octavio GG</span></a>
        <p>{L("Ingeniero Multimedia en Elda, Alicante. Videojuegos, desarrollo y coordinación de proyectos.", "Multimedia engineer based in Elda, Alicante. Games, development and project coordination.")}</p>
      </div>
      <nav aria-label="Proyectos" data-en-aria-label="Projects" data-es-aria-label="Proyectos">
        <h2>{L("Proyectos", "Work")}</h2>
        <ul>
          <li><a href="tfg-superresolucion.html">{L("TFG: superresolución con IA", "Thesis: AI super-resolution")}</a></li>
          <li><a href="castle-of-shadows.html">Castle of Shadows</a></li>
          <li><a href="tower-hero.html">Tower Hero</a></li>
          <li><a href="ia.html">{L("Cómo trabajo con IA", "How I work with AI")}</a></li>
          <li><a href="elements.html">{L("Archivo de ficheros", "File archive")}</a></li>
        </ul>
      </nav>
      <nav aria-label="Contacto" data-en-aria-label="Contact" data-es-aria-label="Contacto">
        <h2>{L("Contacto", "Contact")}</h2>
        <ul>
          <li><a href="{MAIL_ES}" data-es-href="{MAIL_ES}" data-en-href="{MAIL_EN}" data-zh-href="{MAIL_ZH}">Email</a></li>
          <li><a href="{LINKEDIN}" rel="me noopener" target="_blank">LinkedIn</a></li>
          <li><a href="{GITHUB}" rel="me noopener" target="_blank">GitHub</a></li>
          <li><a href="https://pocketboy-games.itch.io" rel="noopener" target="_blank">itch.io</a></li>
        </ul>
      </nav>
      <nav aria-label="Legal">
        <h2>{L("Sitio", "Site")}</h2>
        <ul>
          <li><a href="privacidad.html">{L("Privacidad", "Privacy")}</a></li>
          <li><a href="cv_octavio_gregorio.pdf" download>{L("CV en PDF", "CV (PDF)")}</a></li>
        </ul>
      </nav>
    </div>
    <div class="footer-bottom">
      <span>© 2026 Octavio Gregorio Guerrero</span>
      <span>Elda, Alicante · {L("España", "Spain")}</span>
    </div>
  </div>
</footer>
<button class="to-top" type="button" aria-label="Volver arriba" data-es-aria-label="Volver arriba" data-en-aria-label="Back to top">{icon("arrow-up")}</button>
{cta}
</body>
</html>
"""


def breadcrumbs(items):
    lis = []
    for i, (es, en, href) in enumerate(items):
        if i == len(items) - 1:
            lis.append(f'<li><span aria-current="page">{L(es, en) if es != en else es}</span></li>')
        else:
            lis.append(f'<li><a href="{href}">{L(es, en) if es != en else es}</a></li>')
    return f'<nav class="crumbs wrap" aria-label="Migas de pan" data-es-aria-label="Migas de pan" data-en-aria-label="Breadcrumb"><ol>{"".join(lis)}</ol></nav>'


def img(src, alt, w, h, cls="", eager=False, sizes=None, srcset=None):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    ss = f' srcset="{srcset}"' if srcset else ""
    sz = f' sizes="{sizes}"' if sizes else ""
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="{src}"{ss}{sz} alt="{html.escape(alt)}" width="{w}" height="{h}" {load} decoding="async">'


def work(name):
    return f"assets/img/work/{name}-800.webp 800w, assets/img/work/{name}-1600.webp 1600w"


def gallery_item(name, alt, w=800, h=450, full_cls=""):
    return f"""<figure class="{full_cls}"><button type="button" data-full="assets/img/work/{name}-1600.webp" aria-label="{html.escape(alt)} — ampliar"><span class="skel" style="display:block">{img(f"assets/img/work/{name}-800.webp", alt, w, h)}</span></button></figure>"""


def lightbox():
    return f"""<dialog class="lightbox" id="lightbox" aria-label="Imagen ampliada">
  <button class="close" type="button" aria-label="Cerrar" data-en-aria-label="Close" data-es-aria-label="Cerrar">{icon("close")}</button>
  <img src="data:," alt="">
  <p></p>
</dialog>"""


def yt(vid, title_es, title_en, label_es="Ver vídeo", label_en="Watch video"):
    return f"""<div class="yt" data-id="{vid}" data-title="{html.escape(title_es)}">
  <button type="button" aria-label="{html.escape(label_es)}: {html.escape(title_es)}" data-es-aria-label="{html.escape(label_es)}: {html.escape(title_es)}" data-en-aria-label="{html.escape(label_en)}: {html.escape(title_en)}">
    <img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async">
    <span class="play">{icon("play")}{L(label_es, label_en)}</span>
  </button>
</div>"""


def cta_band():
    return f"""<section class="wrap" aria-label="Contacto" data-es-aria-label="Contacto" data-en-aria-label="Contact">
  <div class="cta-band" data-reveal>
    <div>
      <h2>{L("¿Buscas a alguien para un equipo así?", "Looking for someone for a team like this?")}</h2>
      <p>{L("Disponible para incorporación inmediata. Suelo responder en menos de 24 h.", "Available to start now. I usually reply within 24 h.")}</p>
    </div>
    <a class="btn" href="index.html#contacto">{L("Escríbeme", "Get in touch")}</a>
  </div>
</section>"""


def next_case(prev, nxt):
    return f"""<nav class="wrap next-case" aria-label="Más proyectos" data-es-aria-label="Más proyectos" data-en-aria-label="More work">
  <a href="{prev[0]}"><small>{L("Anterior", "Previous")}</small><b>{prev[1]}</b></a>
  <a href="{nxt[0]}"><small>{L("Siguiente", "Next")}</small><b>{nxt[1]}</b></a>
</nav>"""


def write(name, content):
    content = add_zh_attrs(content)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", name, len(content))


# =====================================================================
# INDEX
# =====================================================================
DATACAMP = "https://www.datacamp.com/certificate/AIEDA0019761862659"
WEB_PELU = "https://peluqueriaoctavio.netlify.app"
WEB_3DOCNA = "https://3docna.netlify.app"
WEB_ZIROS = "https://zirosweb.netlify.app"

FAQ = [
    ("¿Cuándo podrías empezar?", "When could you start?",
     "YA. Acabo de terminar el grado en 2026 y estoy disponible para incorporarme de inmediato.",
     "NOW. I just finished my degree in 2026 and I'm available to start immediately."),
    ("¿Qué tipo de puesto buscas?", "What kind of role are you after?",
     "Gestión de proyectos tecnológicos (project manager, producer, coordinación técnica) o desarrollo en cualquier entorno tecnológico. Donde mejor encajo es en un sitio en el que pueda organizar el trabajo del equipo sin perder el contacto con el código ni con las personas.",
     "Tech project management (project manager, producer, technical coordination) or development in any tech environment. I fit best where I can organise a team's work without losing touch with the code or with the people."),
    ("¿Has coordinado equipos de verdad?", "Have you actually led teams?",
     "En la carrera, sí, y de forma continuada. En Castle of Shadows (Zero Studios) y en Tower Hero (PocketBoy) coordiné al equipo durante todo el curso: reparto de tareas, prioridades y seguimiento de entregas. En casi todos los proyectos en grupo acabé haciendo ese papel. Aún no lo he hecho en una empresa, y es justo lo que busco.",
     "At university, yes, consistently. On Castle of Shadows (Zero Studios) and Tower Hero (PocketBoy) I coordinated the team for the whole year: task split, priorities and delivery tracking. I ended up in that role in almost every group project. I haven't done it inside a company yet, and that's exactly what I'm looking for."),
    ("¿Cómo usas la IA en tu trabajo?", "How do you use AI in your work?",
     'Como a un compañero muy rápido al que hay que explicarle bien las cosas. Yo decido qué hay que hacer y cuándo está terminado; la IA modela, escribe scripts o monta la web, y yo lo reviso todo con medidas y pruebas antes de fiarme. También tengo la certificación AI Engineer for Developers Associate de DataCamp, por si alguien pide papeles. <a class="link" href="ia.html">Aquí hay ejemplos</a>.',
     'Like a very fast teammate who needs things explained properly. I decide what has to be done and when it is finished; the AI models, writes scripts or builds the website, and I review all of it with measurements and tests before I trust it. I also hold DataCamp\'s AI Engineer for Developers Associate certification, in case anyone asks for paperwork. <a class="link" href="ia.html">Examples here</a>.'),
    ("¿De qué va tu TFG?", "What was your thesis about?",
     'Casi todos los ordenadores modernos tienen una GPU dedicada y otra integrada que no se usa. Construí un sistema que le pasa cada frame a la integrada para reescalarlo con IA en tiempo real, sin tocar el juego. Obtuve una nota de 10 con mención a Matrícula de Honor. <a class="link" href="tfg-superresolucion.html">Aquí lo cuento entero</a>.',
     'Almost every modern computer has a dedicated GPU plus an integrated one that sits idle. I built a system that hands every frame to the integrated GPU to upscale it with AI in real time, without touching the game. It got a 10/10 with honours. <a class="link" href="tfg-superresolucion.html">Full write-up here</a>.'),
    ("¿Qué idiomas hablas?", "Which languages do you speak?",
     "Español nativo desde el lanzamiento del Grand Theft Auto: Vice City e inglés avanzado: tengo el B2 oficial de la EOI y completé el curso de C1. Puedo trabajar, documentar y hacer reuniones en inglés.",
     "Native Spanish since Grand Theft Auto: Vice City came out, and advanced English: I hold the official B2 (EOI) and completed the C1 course. I can work, write docs and run meetings in English."),
]

# Formación y cursos. Para añadir un curso: una entrada más en esta lista.
#   when        año o periodo
#   name        (es, en)
#   org         (es, en)
#   note        (es, en) opcional
#   url         enlace de verificación, opcional
#   cred        ID de credencial, opcional
#   featured    True = tarjeta grande (certificaciones verificables)
CERTS = [
    dict(when="2026", featured=True,
         name=("AI Engineer for Developers Associate", "AI Engineer for Developers Associate"),
         org=("DataCamp", "DataCamp"),
         note=("Expedida en noviembre de 2026 · válida hasta noviembre de 2028", "Issued November 2026 · valid until November 2028"),
         cred="AIEDA0019761862659", url=DATACAMP),
    dict(when="2026",
         name=("Grado en Ingeniería Multimedia", "BSc Multimedia Engineering"),
         org=("Universidad de Alicante · Escuela Politécnica Superior", "University of Alicante · Polytechnic School")),
    dict(when="2025–26",
         name=("Prácticas y TFG en la EPS", "Internship & thesis at the EPS"),
         org=("Superresolución con IA en GPU híbrida · 10, Matrícula de Honor", "AI super-resolution on hybrid GPUs · 10/10 with honours"),
         href="tfg-superresolucion.html"),
    dict(when="2020",
         name=("B2 de inglés", "English B2"),
         org=("EOI Elda · curso de C1 completado", "EOI Elda · C1 course completed")),
    dict(when="2018–20",
         name=("Bachillerato Tecnológico", "High school, technology track"),
         org=("Colegio Sagrada Familia, Elda", "Colegio Sagrada Familia, Elda")),
]


def pic(name, alt_es, alt_en, w, h, sizes, eager=False, cls=""):
    """<img> from assets/img/work/<name>-800/-1600.webp with ES/EN alt."""
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    return (f'<img{c} src="assets/img/work/{name}-800.webp" srcset="{work(name)}" sizes="{sizes}" '
            f'alt="{html.escape(alt_es)}" data-es-alt="{html.escape(alt_es)}" data-en-alt="{html.escape(alt_en)}" '
            f'width="{w}" height="{h}" {load} decoding="async">')


def web_card(*, i, name, host, url, shot, alt_es, alt_en, kick, desc):
    """A live website: browser-framed screenshot + what it is + two links."""
    return f"""<article class="ai-card" data-reveal style="--i:{i}">
        <a class="browser" href="{url}" target="_blank" rel="noopener" aria-label="{name}: abrir la web" data-es-aria-label="{name}: abrir la web" data-en-aria-label="{name}: open the website">
          <span class="browser-bar" aria-hidden="true"><i></i><i></i><i></i><b>{host}</b></span>
          <span class="browser-shot skel">{pic(shot, alt_es, alt_en, 800, 500, "(max-width: 760px) 82vw, 360px")}</span>
        </a>
        <div class="ai-body">
          <p class="case-kicker">{kick}</p>
          <h4 class="ai-title">{name}</h4>
          <p class="case-desc">{desc}</p>
          <p class="ai-links"><a class="link" href="{url}" target="_blank" rel="noopener">{L("Ver la web", "Visit the site")}{icon("ext", "go")}</a><a class="link" href="ia.html#webs">{L("Cómo se hizo", "How it was made")}</a></p>
        </div>
      </article>"""


def certs_html():
    feat, rows = [], []
    for c in CERTS:
        if c.get("featured"):
            cred = f'<p class="cert-id"><span>{L("ID de credencial", "Credential ID")}</span> <code>{c["cred"]}</code></p>' if c.get("cred") else ""
            btn = f'<a class="btn btn--ink" href="{c["url"]}" target="_blank" rel="noopener">{L("Verificar credencial", "Verify credential")}{icon("ext", "arrow")}</a>' if c.get("url") else ""
            note = f'<p class="cert-note">{L(*c["note"])}</p>' if c.get("note") else ""
            feat.append(f"""<article class="cert-card" data-reveal>
        <div class="cert-top"><span class="cert-kind">{L("Certificación", "Certification")}</span><span class="cert-year">{c["when"]}</span></div>
        <h3 class="cert-name">{L(*c["name"]) if c["name"][0] != c["name"][1] else c["name"][0]}</h3>
        <p class="cert-org">{L(*c["org"]) if c["org"][0] != c["org"][1] else c["org"][0]}</p>
        {note}
        <div class="cert-foot">{cred}{btn}</div>
        <span class="cert-seal" aria-hidden="true">{icon("check")}</span>
      </article>""")
        else:
            name = L(*c["name"])
            if c.get("href"):
                name = f'<a class="link" href="{c["href"]}">{name}</a>'
            org = L(*c["org"]) if c["org"][0] != c["org"][1] else f'<span>{c["org"][0]}</span>'
            rows.append(f'<li data-reveal><span class="when">{c["when"]}</span><div><b>{name}</b>{org}</div></li>')
    return "\n".join(feat), "\n".join(rows)


SECTIONS = [
    ("inicio", "00", "Inicio", "Home"),
    ("trabajo", "01", "Proyectos", "Work"),
    ("ia", "02", "IA", "AI"),
    ("sobre-mi", "03", "Sobre mí", "About"),
    ("formacion", "04", "Formación", "Education"),
    ("faq", "05", "FAQ", "FAQ"),
    ("contacto", "06", "Contacto", "Contact"),
]


def index():
    faq_ld = {
        "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": html.unescape(a.split("<a")[0]).strip()}} for q, _, a, _ in FAQ],
    }
    site_ld = {"@type": "WebSite", "@id": BASE + "#website", "url": BASE, "name": "Octavio Gregorio — Portfolio", "inLanguage": ["es", "en", "zh-Hans"], "publisher": {"@id": BASE + "#person"}}
    out = head(
        path="index.html",
        title_es="Octavio Gregorio · Ingeniero Multimedia, Game Dev y Project Manager",
        title_en="Octavio Gregorio · Multimedia Engineer, Game Dev & Project Manager",
        desc_es="Portfolio de Octavio Gregorio Guerrero, ingeniero multimedia en Elda (Alicante). Videojuegos en C++ y Z80, TFG de superresolución con IA (10, MH), coordinación de equipos e IA aplicada a modelado, impresión 3D y web.",
        desc_en="Portfolio of Octavio Gregorio Guerrero, multimedia engineer in Elda (Alicante, Spain). Games in C++ and Z80, AI super-resolution thesis (10/10), team coordination and AI applied to 3D modelling, printing and web.",
        ld_json=ld(PERSON, site_ld, faq_ld),
        og_type="profile",
    )
    out += header()
    faq_html = "\n".join(
        f"""<details data-reveal style="--i:{i}"><summary>{L(qe, qn)}<span class="plus" aria-hidden="true"></span></summary><div class="answer">{L(ae, an, "p")}</div></details>"""
        for i, (qe, qn, ae, an) in enumerate(FAQ)
    )
    cert_feat, cert_rows = certs_html()
    rail = "".join(f'<li><a href="#{sid}"><span class="rail-t">{L(es, en)}</span></a></li>' for sid, _, es, en in SECTIONS)
    tick_items = [("Gestión de proyectos", "Project management"), ("C++", "C++"), ("Ensamblador Z80", "Z80 assembly"), ("OpenGL", "OpenGL"),
                  ("IA aplicada", "Applied AI"), ("Impresión 3D", "3D printing"), ("Python", "Python"), ("React", "React"),
                  ("Autodesk Fusion", "Autodesk Fusion"), ("Blender", "Blender"), ("Game Boy", "Game Boy"), ("Coordinación de equipos", "Team coordination")]
    tick = "".join(f'<span>{L(a, b) if a != b else a}</span>' for a, b in tick_items)

    webs = "\n".join([
        web_card(i=0, name="3DOCNA", host="3docna.netlify.app", url=WEB_3DOCNA, shot="web-3docna",
                 alt_es="Portada de la web de 3DOCNA: «Impreso capa a capa en Elda», con la mascota del negocio",
                 alt_en="3DOCNA website home: “Printed layer by layer in Elda”, with the shop's mascot",
                 kick=f'<span>2026</span><span>{L("Negocio propio", "Own business")}</span><span>{L("Web y producción", "Web & production")}</span>',
                 desc=L("Natalia y yo imprimimos en 3D en Elda: adornos, pendientes, llaveros y encargos a medida. Yo me ocupo del diseño, de la impresora, de los clientes y de la web.",
                        "Natalia and I do 3D printing in Elda: ornaments, earrings, keyrings and custom orders. I look after the design, the printer, the customers and the website.")),
        web_card(i=1, name="Peluquería Octavio", host="peluqueriaoctavio.netlify.app", url=WEB_PELU, shot="web-peluqueria",
                 alt_es="Portada de la web de Peluquería Octavio: el logo en un círculo de pincel, rodeado de fotos de trabajos",
                 alt_en="Peluquería Octavio website home: the logo inside a brush-stroke circle, surrounded by photos of their work",
                 kick=f'<span>2026</span><span>{L("Negocio local", "Local business")}</span><span>Web</span>',
                 desc=L("Una peluquería de Elda que necesitaba algo sencillo: que veas sus trabajos, elijas un tono y pidas cita por WhatsApp sin dar vueltas.",
                        "A hair salon in Elda that needed something simple: see their work, pick a shade and book over WhatsApp without going round in circles.")),
        web_card(i=2, name="Ziros · La Alkazaba", host="zirosweb.netlify.app", url=WEB_ZIROS, shot="web-ziros",
                 alt_es="Pantalla de bienvenida de la web de Ziros, La Alkazaba: Moros y Cristianos, Elda 2026",
                 alt_en="Welcome screen of the Ziros (La Alkazaba) website: Moors and Christians festival, Elda 2026",
                 kick=f'<span>2026</span><span>{L("Fiestas de Elda", "Elda festival")}</span><span>Web app</span>',
                 desc=L("En fiestas nadie quiere buscar un PDF. Hice una web para el cuartelillo Ziros con el menú de cada día, el programa, las comparsas y el mapa.",
                        "Nobody wants to hunt for a PDF during the festival. I built a website for the Ziros festival house with each day's menu, the programme, the troupes and the map.")),
    ])

    out += f"""<main id="main" tabindex="-1">

<nav class="rail" aria-label="Secciones" data-es-aria-label="Secciones" data-en-aria-label="Sections"><ol>{rail}</ol></nav>

<!-- HERO -->
<section class="hero" id="inicio" aria-labelledby="hero-title">
  <div class="hero-pixels" aria-hidden="true"></div>
  <div class="wrap hero-inner">
    <p class="status" data-enter style="--i:0">{L("Disponible ahora · Elda, Alicante", "Available now · Elda, Alicante")}</p>
    <h1 id="hero-title" class="display hero-name" data-enter style="--i:1"><span class="hn hn-1">Octavio</span> <span class="hn hn-2">Gregorio</span> <span class="hn hn-3 light">Guerrero</span></h1>
    <figure class="portrait" data-enter>
      <div class="photo">
      <div class="frame">
        <picture>
          <source type="image/webp" srcset="assets/img/octavio-480.webp 480w, assets/img/octavio-800.webp 800w" sizes="(max-width: 760px) 150px, (max-width: 1100px) 300px, 360px">
          <img src="assets/img/octavio-800.jpg" alt="Retrato de Octavio Gregorio sonriendo, con gafas y camisa blanca" data-es-alt="Retrato de Octavio Gregorio sonriendo, con gafas y camisa blanca" data-en-alt="Portrait of Octavio Gregorio smiling, wearing glasses and a white shirt" width="800" height="1000" fetchpriority="high" decoding="async">
        </picture>
      </div>
      <img class="sticker" src="assets/img/icon-192.png" alt="" width="84" height="84">
      </div>
      <figcaption>{L("¡Hola! Soy yo, el pulpo es mi logo. Porque de Octavio… Octa… Oct… que sale 8… ¿lo pillas?… ¿no?… Bueno, pues soy yo :)", "Hi! That's me, and the octopus is my logo. Because Octavio… Octa… Oct… that's 8… get it?… no?… Well, anyway, that's me :)")}</figcaption>
    </figure>
    <div class="hero-copy">
      <p class="lede" data-enter style="--i:2">{L("Ingeniero multimedia. Programo, coordino equipos, organizo el trabajo y <em>me preocupo por el producto</em>.", "Multimedia engineer. I code, lead teams, organise the work and <em>care about the product</em>.")}</p>
      <p class="hero-sub" data-enter style="--i:3">{L("También trabajo con IA, como con un compañero nuevo: le explico bien qué quiero y luego reviso todo lo que me entrega.", "I also work with AI, the way you would with a new teammate: I explain clearly what I want and then review everything it hands me.")}</p>
      <div class="hero-actions" data-enter style="--i:4" data-cta-trigger>
        <a class="btn btn--primary" href="#contacto">{L("Escríbeme", "Get in touch")}<small class="tiny">{L("porfa :)", "please :)")}</small></a>
        <a class="btn" href="cv_octavio_gregorio.pdf" download>{icon("download", "arrow-down")}{L("Descargar CV", "Download CV")}</a>
      </div>
    </div>
  </div>

  <div class="wrap">
  <ul class="proof" aria-label="Datos destacados" data-es-aria-label="Datos destacados" data-en-aria-label="Highlights">
    <li data-enter style="--i:5"><strong>10 · MH</strong><span>{L("Nota del TFG, con mención a Matrícula de Honor", "Thesis grade, with a distinction (Matrícula de Honor)")}</span></li>
    <li data-enter style="--i:6"><strong>GBRetroDev'25</strong><span>{L("Participante oficial con un juego de Game Boy en Z80", "Official entry with a Game Boy game in Z80")}</span></li>
    <li data-enter style="--i:7"><strong>{L("Motor propio", "Own engine")}</strong><span>{L("Castle of Shadows: C++ y OpenGL, coordinando al equipo", "Castle of Shadows: C++ and OpenGL, leading the team")}</span></li>
    <li data-enter style="--i:8"><strong>AI Engineer</strong><span>{L("Certificación de DataCamp, recién sacada (nov. 2026)", "DataCamp certification, fresh out of the oven (Nov 2026)")}</span></li>
    <li data-enter style="--i:9"><strong>2026</strong><span>{L("Graduado en Ingeniería Multimedia (UA)", "BSc Multimedia Engineering (Univ. of Alicante)")}</span></li>
  </ul>
  </div>

  <div class="ticker" aria-hidden="true"><div class="ticker-track"><div class="ticker-set">{tick}</div><div class="ticker-set">{tick}</div></div></div>
</section>

<!-- WORK -->
<section class="section" id="trabajo" aria-labelledby="work-title">
  <div class="wrap">
    <div class="section-head" data-reveal>
      <h2 id="work-title">{L("Proyectos elegidos", "Selected work")}</h2>
    </div>

    <h3 class="group-head" data-reveal><span class="px" aria-hidden="true"></span>{L("Ingeniería y juegos", "Engineering & games")}</h3>
    <div class="cases">
      <a class="case-card case-card--wide" href="tfg-superresolucion.html" data-reveal>
        <div class="case-media skel">{img("assets/img/work/tfg-fsrcnn-1280.webp", "Minecraft con shaders reconstruido a 1080p por IA en la GPU integrada", 1280, 720, sizes="(max-width: 760px) 100vw, 620px").replace("<img ", "<img data-en-alt=\"Minecraft with shaders rebuilt to 1080p by AI on the integrated GPU\" ")}</div>
        <div class="case-body">
          <p class="case-kicker"><span>2025–26</span><span>TFG · {L("Investigación", "Research")}</span><span>10 · MH</span></p>
          <h3 class="case-title">{L("Reescalar juegos con IA usando la GPU que nadie usa", "Upscaling games with AI on the GPU nobody uses")}</h3>
          <p class="case-desc">{L("Un sistema que captura cada frame del juego y se lo pasa a la GPU integrada para reconstruirlo a resolución completa en tiempo real.", "A system that grabs every game frame and hands it to the integrated GPU to rebuild it at full resolution in real time.")}</p>
          <span class="case-more">{L("Leer el caso", "Read the case study")}</span>
        </div>
      </a>

      <a class="case-card" href="castle-of-shadows.html" data-reveal style="--i:1">
        <div class="case-media skel">{img("assets/img/work/cos-cover-800.webp", "Arte de Castle of Shadows: caballero con armadura low-poly sobre fondo rojo", 800, 450, srcset=work("cos-cover"), sizes="(max-width: 760px) 100vw, 540px").replace("<img ", "<img data-en-alt=\"Castle of Shadows key art: low-poly armoured knight on a red background\" ")}</div>
        <div class="case-body">
          <p class="case-kicker"><span>2025–26</span><span>Zero Studios</span><span>{L("Coordinador y programador", "Lead & programmer")}</span></p>
          <h3 class="case-title">Castle of Shadows</h3>
          <p class="case-desc">{L("Juego 3D de acción sobre un motor propio. Coordiné al equipo, programé el motor y sacamos el producto adelante.", "3D action game on an in-house engine. I led the team, programmed the engine and we shipped the product.")}</p>
          <span class="case-more">{L("Leer el caso", "Read the case study")}</span>
        </div>
      </a>

      <a class="case-card" href="tower-hero.html" data-reveal style="--i:2">
        <div class="case-media skel" style="background:#95a297">{img("assets/img/work/towerhero-cover.webp", "Portada de Tower Hero: un héroe en lo alto de una torre rodeado de esqueletos y murciélagos, en pixel art", 900, 900, eager=False).replace('<img ', '<img style="object-fit:contain;image-rendering:pixelated" ')}</div>
        <div class="case-body">
          <p class="case-kicker"><span>2025</span><span>PocketBoy</span><span>{L("PM y programador", "PM & programmer")}</span></p>
          <h3 class="case-title">Tower Hero</h3>
          <p class="case-desc">{L("Un tower defense para Game Boy escrito en ensamblador. Entrada oficial de GBRetroDev'25.", "A Game Boy tower defense written in assembly. Official GBRetroDev'25 entry.")}</p>
          <span class="case-more">{L("Leer el caso", "Read the case study")}</span>
        </div>
      </a>
    </div>

    <h3 class="group-head group-head--ai" data-reveal><span class="px" aria-hidden="true"></span>{L("Fabricación y web con IA", "Making & web, with AI")}</h3>

    <a class="case-card case-card--wide case-card--flip" href="ia.html#llavero" data-reveal>
      <div class="case-media skel">{pic("ia-nfc-llavero", "El llavero NFC modular con su frontal naranja y, al lado, un cajón intercambiable", "The modular NFC keyring with its orange front and, next to it, a swappable drawer", 800, 500, "(max-width: 760px) 100vw, 620px")}</div>
      <div class="case-body">
        <p class="case-kicker"><span>2026</span><span>{L("Proyecto propio", "Personal project")}</span><span>{L("Diseño e impresión 3D", "Design & 3D printing")}</span></p>
        <h3 class="case-title">{L("Mi llavero NFC: el proyecto en 3D del que más orgulloso estoy", "My NFC keyring: the 3D project I'm proudest of")}</h3>
        <p class="case-desc">{L("Un llavero con un cajón imantado. Cambias el cajón y el mismo llavero comparte tu contacto o tus redes. Lo diseñé en Fusion con ayuda de IA, se me partió la primera vez que lo imprimí y aquí cuento cómo lo arreglé.", "A keyring with a magnetic drawer. Swap the drawer and the same keyring shares your contact details or your socials. I designed it in Fusion with the help of AI, it snapped the first time I printed it, and here I explain how I fixed it.")}</p>
        <span class="case-more">{L("Ver cómo lo hice", "See how I made it")}</span>
      </div>
    </a>

    <a class="case-card case-card--wide" href="tienda-filamentos.html" data-reveal>
      <div class="case-media skel">{pic("tienda-filamentos-buscador", "Buscador de la tienda de filamentos corrigiendo «sedda plta» y mostrando cinco filamentos de seda plata con precio y stock", "The filament shop's search correcting “sedda plta” and showing five silver silk filaments with price and stock", 800, 500, "(max-width: 760px) 100vw, 620px")}</div>
      <div class="case-body">
        <p class="case-kicker"><span>2026</span><span>{L("Propuesta propia", "Own proposal")}</span><span>{L("Web y datos", "Web & data")}</span></p>
        <h3 class="case-title">{L("Una tienda de filamentos sin esperas", "A filament shop with no waiting")}</h3>
        <p class="case-desc">{L("Rehíce por mi cuenta la web de una tienda de filamento 3D, con su aspecto y su catálogo. Buscar pasa de 2,6–4 s a menos de 15 ms, y entiende las erratas.", "On my own initiative I rebuilt the website of a 3D-filament shop, keeping its look and catalogue. Search goes from 2.6–4 s to under 15 ms, and it understands typos.")}</p>
        <span class="case-more">{L("Leer el caso", "Read the case study")}</span>
      </div>
    </a>

    <div class="ai-grid">
      {webs}
    </div>

    <h3 class="more-head" data-reveal>{L("Más proyectos", "More projects")}</h3>
    <ul class="more-list">
      <li data-reveal><a class="more-row" href="https://github.com/octa815/UA_PixelDepot" target="_blank" rel="noopener">
        <span class="year">2025</span>
        <div><h3>PixelDepot</h3><p>{L("Gestor de assets para estudios de videojuegos, accesible (WCAG 2.1).", "Asset manager for game studios, built to WCAG 2.1.")}</p></div>
        <span class="stack">React · Node · MongoDB</span>{icon("ext", "go")}</a></li>
      <li data-reveal><a class="more-row" href="https://youtu.be/JT4wM71QWTo" target="_blank" rel="noopener">
        <span class="year">2024</span>
        <div><h3>2Dymiros</h3><p>{L("Juego de cartas en C++ sin motor: turnos, IA básica y estados de partida.", "Card game in C++ with no engine: turns, basic AI and game states.")}</p></div>
        <span class="stack">C++</span>{icon("ext", "go")}</a></li>
      <li data-reveal><a class="more-row" href="https://youtu.be/HxZO4kSogeQ" target="_blank" rel="noopener">
        <span class="year">2025</span>
        <div><h3>{L("Cortometraje", "Short film")}</h3><p>{L("Rodaje con cámaras profesionales y postproducción completa: montaje y color.", "Shot on professional cameras, fully post-produced: edit and grade.")}</p></div>
        <span class="stack">DaVinci Resolve</span>{icon("ext", "go")}</a></li>
      <li data-reveal><a class="more-row" href="interiorismo.html">
        <span class="year">2023</span>
        <div><h3>{L("Un interior dentro del Taj Mahal", "An interior inside the Taj Mahal")}</h3><p>{L("Modelado e iluminación de día y de noche.", "Modelling and day/night lighting.")}</p></div>
        <span class="stack">Blender</span>{icon("arrow", "go")}</a></li>
      <li data-reveal><a class="more-row" href="animation.html">
        <span class="year">2023</span>
        <div><h3>{L("O.V.O., un robot en la Luna", "O.V.O., a robot on the Moon")}</h3><p>{L("Modelado, rigging y animación de un robot cuadrúpedo.", "Modelling, rigging and animating a four-legged robot.")}</p></div>
        <span class="stack">Blender</span>{icon("arrow", "go")}</a></li>
      <li data-reveal><a class="more-row" href="scripting.html">
        <span class="year">2023</span>
        <div><h3>{L("Lluvia procedural", "Procedural rain")}</h3><p>{L("Script en Python que genera una escena de lluvia editable.", "Python script that builds an editable rain scene.")}</p></div>
        <span class="stack">Python · Blender</span>{icon("arrow", "go")}</a></li>
    </ul>
  </div>
</section>

<!-- AI -->
<section class="section band" id="ia" aria-labelledby="ia-title">
  <div class="band-pixels" aria-hidden="true"></div>
  <div class="wrap">
    <div class="section-head" data-reveal>
      <h2 id="ia-title" class="band-title">{L("Yo dirijo. La IA ejecuta. <em>Yo verifico.</em>", "I direct. AI executes. <em>I verify.</em>")}</h2>
      <p>{L("No le pido a la IA que piense por mí. Le pido que haga rápido lo que yo ya sé cómo quiero: modelar una pieza, preparar una impresión, montar una web. Las medidas, las decisiones y el «esto ya está» son cosa mía.", "I don't ask AI to think for me. I ask it to do quickly what I already know how I want: model a part, prepare a print, put a website together. The measurements, the decisions and the “this is done” are on me.")}</p>
    </div>

    <ol class="loop">
      <li data-reveal style="--i:0"><span class="loop-n">01</span><b>{L("Dirijo", "I direct")}</b><span>{L("Antes de pedir nada, mido, dibujo y dejo claro qué tiene que salir. Si no sé explicarlo, es que todavía no lo tengo claro.", "Before asking for anything, I measure, sketch and make clear what has to come out. If I can't explain it, I haven't figured it out yet.")}</span></li>
      <li data-reveal style="--i:1"><span class="loop-n">02</span><b>{L("La IA ejecuta", "AI executes")}</b><span>{L("Un asistente conectado a mis programas modela en Fusion, escribe los scripts y me deja los archivos listos.", "An assistant connected to my software models in Fusion, writes the scripts and leaves the files ready for me.")}</span></li>
      <li data-reveal style="--i:2"><span class="loop-n">03</span><b>{L("Verifico", "I verify")}</b><span>{L("No me fío a la primera. Compruebo que las piezas encajan, imprimo una prueba y, si falla, vuelvo atrás con datos.", "I don't trust it first time. I check that the parts fit, print a test and, if it fails, go back with data.")}</span></li>
    </ol>

    <ul class="evidence">
      <li data-reveal style="--i:0"><span class="ev-k">{L("Modelar", "Modelling")}</span><strong>56</strong><p>{L("medidas con nombre en mi llavero NFC. Cambio una y el resto se ajusta solo; lo comprobé con diez pruebas antes de imprimir.", "named dimensions in my NFC keyring. I change one and the rest adjusts itself; I checked that with ten tests before printing.")}</p></li>
      <li data-reveal style="--i:1"><span class="ev-k">{L("Imprimir", "Printing")}</span><strong>17</strong><p>{L("pendientes pixel art. Los dibujo como sprites y un script los convierte en piezas listas para imprimir a cuatro colores.", "pixel-art earrings. I draw them as sprites and a script turns them into parts ready to print in four colours.")}</p></li>
      <li data-reveal style="--i:2"><span class="ev-k">{L("Corregir", "Fixing")}</span><strong>117 → 10,5</strong><p>{L("MPa. Mi dispensador de vasos se rompió a la primera; la segunda versión la rediseñé haciendo números.", "MPa. My cup dispenser broke first time; I redesigned the second version by doing the maths.")}</p></li>
      <li data-reveal style="--i:3"><span class="ev-k">Web</span><strong>3</strong><p>{L("webs funcionando: mi tienda de impresión 3D, una peluquería y la de un cuartelillo en fiestas.", "websites up and running: my 3D-printing shop, a hair salon and a festival house.")}</p></li>
    </ul>

    <div class="band-cta" data-reveal>
      <a class="btn btn--gold" href="ia.html">{L("Ver cómo trabajo con IA", "See how I work with AI")}</a>
      <a class="band-cert" href="#formacion">{icon("check")}<span>AI Engineer for Developers Associate · DataCamp 2026</span></a>
    </div>
  </div>
</section>

<!-- ABOUT -->
<section class="section" id="sobre-mi" aria-labelledby="about-title">
  <div class="wrap">
    <div class="section-head" data-reveal>
      <h2 id="about-title">{L("Sobre mí", "About")}</h2>
    </div>
    <div class="about-grid">
      <div class="about-text" data-reveal>
        {L("Me gradué en Ingeniería Multimedia en la Universidad de Alicante en 2026. Vengo de los videojuegos, pero lo que más disfruto es que un proyecto con mucha gente salga bien.", "I graduated in Multimedia Engineering from the University of Alicante in 2026. I come from games, but what I enjoy most is a project with lots of people going well.", "p")}
        {L("En casi todos los trabajos en grupo de la carrera acabé coordinando: repartir tareas, marcar un ritmo y decidir qué se recorta cuando no llega el tiempo. Por eso busco puestos de <strong>gestión de proyectos tecnológicos</strong> sin dejar de tocar código.", "In almost every group project at university I ended up coordinating: splitting tasks, setting a pace and deciding what gets cut when time runs out. That's why I'm looking for <strong>tech project management</strong> roles where I still touch code.", "p")}
        <ul class="ways">
          <li><div><b>{L("Organizo antes de programar", "I plan before I code")}</b>{L("Tareas repartidas, ritmos claros y todo el mundo sabiendo qué toca esta semana.", "Tasks split, a clear pace, and everyone knowing what this week is for.")}</div></li>
          <li><div><b>{L("Que salga adelante", "Ship it first")}</b>{L("Lo importante es entregar; el detalle se pule sobre algo que ya funciona.", "Delivering comes first; polish happens on something that already works.")}</div></li>
          <li><div><b>{L("Aprendo lo que haga falta", "I learn what the project needs")}</b>{L("De ensamblador Z80 a OpenCL: si el proyecto lo pide, me pongo.", "From Z80 assembly to OpenCL: if the project needs it, I pick it up.")}</div></li>
        </ul>
      </div>
      <div data-reveal style="--i:1">
        <h3 class="sub-h">{L("Herramientas", "Toolbox")}</h3>
        <dl class="stack-list">
          <div><dt>{L("Lenguajes", "Languages")}</dt><dd>C, C++, JavaScript, Python, Java, PHP, ASM Z80, HTML/CSS</dd></div>
          <div><dt>Game dev</dt><dd>OpenGL, raylib, Game Boy ASM, Unreal Engine 5, Unity</dd></div>
          <div><dt>Web</dt><dd>React, Node.js, Express, MongoDB, Angular, Ionic, WordPress</dd></div>
          <div><dt>{L("Datos", "Data")}</dt><dd>MySQL, MongoDB, Oracle DB</dd></div>
          <div><dt>{L("IA", "AI")}</dt><dd>Claude Code, {L("asistentes con acceso a herramientas, scripts de generación y verificación", "tool-using assistants, generation and verification scripts")}</dd></div>
          <div><dt>{L("Entorno", "Tooling")}</dt><dd>Git, GitHub, Docker, CI/CD, VS Code, Visual Studio, Android Studio</dd></div>
          <div><dt>{L("3D y vídeo", "3D & video")}</dt><dd>Blender, Autodesk Fusion, OpenSCAD, {L("impresión FDM (Bambu Lab A1)", "FDM printing (Bambu Lab A1)")}, DaVinci Resolve</dd></div>
          <div><dt>{L("Idiomas", "Languages")}</dt><dd>{L("Español nativo · Inglés avanzado (B2, curso C1)", "Spanish (native) · English (advanced, B2 + C1 course)")}</dd></div>
        </dl>
      </div>
    </div>
  </div>
</section>

<!-- EDUCATION -->
<section class="section" id="formacion" aria-labelledby="edu-title">
  <div class="wrap">
    <div class="section-head" data-reveal>
      <h2 id="edu-title">{L("Formación y cursos", "Education & courses")}</h2>
    </div>
    <div class="edu-grid">
      <div class="cert-stack">
{cert_feat}
      </div>
      <ol class="timeline" aria-label="Formación" data-es-aria-label="Formación" data-en-aria-label="Education">
{cert_rows}
      </ol>
    </div>
  </div>
</section>

<!-- FAQ -->
<section class="section" id="faq" aria-labelledby="faq-title">
  <div class="wrap">
    <div class="section-head" data-reveal>
      <h2 id="faq-title">{L("Lo que me preguntan los entrevistadores en la primera llamada", "What interviewers ask me on the first call")}</h2>
      <p>{L("(Por favor, llamadme.)", "(Please call me.)")}</p>
    </div>
    <div class="faq">
{faq_html}
    </div>
  </div>
</section>

<!-- CONTACT -->
<section class="section section--contact" id="contacto" aria-labelledby="contact-title" data-cta-hide>
  <div class="wrap">
    <div class="section-head" data-reveal>
      <h2 id="contact-title">{L("Hablemos", "Let's talk")}</h2>
      <p>{L("Cuéntame qué buscas: un puesto, un proyecto o una duda sobre algo de aquí.", "Tell me what you're after: a role, a project, or a question about something here.")}</p>
    </div>
    <div class="contact-grid">
      <div class="direct" data-reveal>
        <div class="quick">
          <h3>{L("Escríbeme por email", "Email me")}</h3>
          <p>{L("Es la forma más rápida. Suelo contestar en menos de 24 h.", "It's the fastest way. I usually reply within 24 h.")}</p>
          <button class="copy-email" type="button" data-copy="{EMAIL}">
            <span class="addr">{EMAIL}</span>
            <span class="state"><span class="idle">{L("Copiar", "Copy")}</span><span class="done" role="status">{icon("check").replace('<svg ', '<svg width="14" height="14" style="display:inline;vertical-align:-2px" ')} {L("Copiado", "Copied")}</span></span>
          </button>
          <div class="row" style="margin-top:12px">
            <a class="btn btn--primary" href="{MAIL_ES}" data-es-href="{MAIL_ES}" data-en-href="{MAIL_EN}" data-zh-href="{MAIL_ZH}">{icon("mail")}{L("Abrir email", "Open email")}</a>
            <a class="btn" href="https://wa.me/{PHONE_WA}?text={WA_ES}" data-es-href="https://wa.me/{PHONE_WA}?text={WA_ES}" data-en-href="https://wa.me/{PHONE_WA}?text={WA_EN}" data-zh-href="https://wa.me/{PHONE_WA}?text={WA_ZH}" target="_blank" rel="noopener">{icon("whatsapp")}WhatsApp</a>
          </div>
        </div>
      </div>

      <aside class="direct" data-reveal style="--i:1" aria-label="Redes" data-es-aria-label="Redes" data-en-aria-label="Profiles">
        <ul class="socials">
          <li><a href="{LINKEDIN}" target="_blank" rel="me noopener">{icon("linkedin")}<span>LinkedIn <small>/in/octagg</small></span>{icon("ext", "go").replace('<svg ', '<svg width="16" height="16" ')}</a></li>
          <li><a href="{GITHUB}" target="_blank" rel="me noopener">{icon("github")}<span>GitHub <small>@octa815</small></span>{icon("ext", "go").replace('<svg ', '<svg width="16" height="16" ')}</a></li>
          <li><a href="https://pocketboy-games.itch.io" target="_blank" rel="noopener">{icon("itch")}<span>itch.io <small>PocketBoy</small></span>{icon("ext", "go").replace('<svg ', '<svg width="16" height="16" ')}</a></li>
          <li><a href="cv_octavio_gregorio.pdf" download>{icon("download")}<span>{L("CV en PDF", "CV (PDF)")} <small>2026</small></span>{icon("arrow", "go").replace('<svg ', '<svg width="16" height="16" ')}</a></li>
        </ul>
      </aside>
    </div>
  </div>
</section>
</main>
"""
    out += footer()
    write("index.html", out)


# =====================================================================
# IA: cómo trabajo con IA
# =====================================================================
def ia():
    def shot(name, w, h, alt_es, alt_en, cap_es, cap_en, cls=""):
        return fig(f"assets/img/work/{name}-800.webp", w, h, alt_es, alt_en, cap_es, cap_en, zoom=f"assets/img/work/{name}-1600.webp", cls=cls)

    def visit(url, es="Ver la web", en="Visit the site"):
        return f'<p><a class="btn" href="{url}" target="_blank" rel="noopener">{L(es, en)}{icon("ext", "arrow")}</a></p>'

    body = f"""
<section id="metodo" data-reveal>
  <h2>{L("El método", "The method")}</h2>
  {L("Trabajo con un asistente de IA (Claude Code) que tiene acceso a mis herramientas: puede manejar Fusion, el laminador de la impresora y los archivos del proyecto. Eso significa que hace en una tarde lo que a mí me llevaría una semana. También significa que, si le explico mal lo que quiero, me lo hace mal igual de rápido.", "I work with an AI assistant (Claude Code) that has access to my tools: it can drive Fusion, the printer's slicer and the project files. That means it does in an afternoon what would take me a week. It also means that if I explain badly what I want, it gets it wrong just as fast.", "p")}
  <ol class="pipeline">
    <li><b>{L("Dirijo", "I direct")}</b>{L("Mido con el calibre, decido cómo tiene que funcionar y escribo qué significa «terminado».", "I measure with callipers, decide how it has to work and write down what “done” means.")}</li>
    <li><b>{L("La IA ejecuta", "AI executes")}</b>{L("Modela, programa o genera los archivos. Aquí es donde se gana el tiempo.", "It models, codes or generates the files. This is where the time is saved.")}</li>
    <li><b>{L("Verifico", "I verify")}</b>{L("Lo compruebo con números y luego con las manos: imprimo una prueba o abro la web en el móvil.", "I check it with numbers and then with my hands: I print a test or open the site on my phone.")}</li>
    <li><b>{L("Corrijo", "I fix")}</b>{L("Cuando algo falla, busco por qué y cambio el diseño. Lo descartado lo guardo, por si acaso.", "When something fails, I find out why and change the design. I keep what gets discarded, just in case.")}</li>
  </ol>
  {L("Aquí abajo hay ejemplos de este año. Con lo que salió bien y con lo que no, que es de lo que más se aprende.", "Below are examples from this year. With what went well and what didn't, which is where you learn the most.", "p")}
</section>

<section id="llavero" data-reveal>
  <h2>{L("El llavero NFC: el proyecto en 3D del que más orgulloso estoy", "The NFC keyring: the 3D project I'm proudest of")}</h2>
  {L("Quería un llavero NFC que no sirviera para una sola cosa. La idea: una carcasa con un cajón que se saca. Cada cajón lleva su propia pegatina NFC, así que cambiando el cajón el mismo llavero pasa de compartir mi contacto a compartir mis redes. El cajón se queda en su sitio con un imán.", "I wanted an NFC keyring that wasn't good for just one thing. The idea: a shell with a drawer that slides out. Each drawer carries its own NFC sticker, so by swapping the drawer the same keyring goes from sharing my contact details to sharing my socials. A magnet keeps the drawer in place.", "p")}
  {shot("ia-nfc-abierto", 800, 509, "El llavero NFC con el cajón a medio sacar: se ven la pegatina NFC redonda y el imán", "The NFC keyring with the drawer half out: the round NFC sticker and the magnet are visible", "Por dentro: la pegatina NFC y, al lado, el imán que retiene el cajón.", "Inside: the NFC sticker and, next to it, the magnet that holds the drawer.")}
  {L("Luego se me fue de las manos (para bien). Le añadí una estación de sobremesa para guardar los cajones y dejar el llavero de pie, y un clip para la correa de la mochila.", "Then it got out of hand (in a good way). I added a desk station to store the drawers and stand the keyring up, and a clip for a backpack strap.", "p")}
  {shot("ia-nfc-v3", 800, 500, "Vista en Fusion del llavero NFC modular: estación de sobremesa, llavero con frontal naranja, cajón intercambiable y clip de mochila", "Fusion view of the modular NFC keyring: desk station, keyring with an orange front, swappable drawer and backpack clip", "La familia completa: estación, llavero, cajón y clip.", "The whole family: station, keyring, drawer and clip.")}
  {L("Todo el modelo está en Fusion y depende de 56 medidas con nombre. Si mañana cambio de pegatina o de imán, toco un número y el resto se recoloca. Y todas las alturas son múltiplos de 0,2 mm, que es la altura de capa de mi impresora: lo que dibujo es lo que sale.", "The whole model lives in Fusion and depends on 56 named dimensions. If I switch to a different sticker or magnet tomorrow, I change one number and everything else moves into place. And every height is a multiple of 0.2 mm, my printer's layer height: what I draw is what comes out.", "p")}
  {L("Antes de imprimir, repaso cuatro cosas:", "Before printing, I go through four things:", "p")}
  <ul>
    <li>{L("<strong>Que nada choque con nada.</strong> Cero interferencias, también con los cajones metidos en la estación.", "<strong>Nothing collides with anything.</strong> Zero interferences, including with the drawers sitting in the station.")}</li>
    <li>{L("<strong>Que los imanes queden enfrentados</strong> y tiren lo justo.", "<strong>The magnets face each other</strong> and pull just enough.")}</li>
    <li>{L("<strong>Que no haya voladizos de más de 45°,</strong> para imprimir sin soportes.", "<strong>No overhangs above 45°,</strong> so it prints without supports.")}</li>
    <li>{L("<strong>Que el modelo aguante cambios.</strong> Diez pruebas moviendo medidas. Una pilló un fallo de verdad: con una pegatina de 30 mm, la ranura atravesaba la base. Mejor enterarse en pantalla que con la pieza en la mano.", "<strong>The model survives changes.</strong> Ten tests moving dimensions around. One caught a real bug: with a 30 mm sticker, the slot cut through the base. Better to find out on screen than with the part in my hand.")}</li>
  </ul>
  <h3>{L("Y aun así, se partió", "And it still snapped")}</h3>
  {L("El primer frontal que imprimí se partió al despegarlo de la cama. Ni un golpe ni un tirón: se peló solo. El frontal se desliza por una cola de milano, y esa cola acababa en una arista de 0,02 mm impresa en el aire. No había plástico suficiente para sujetar nada.", "The first front plate I printed snapped as I took it off the bed. No knock, no tug: it just peeled apart. The front slides along a dovetail, and that dovetail ended in a 0.02 mm edge printed in mid-air. There wasn't enough plastic there to hold anything.", "p")}
  {shot("ia-nfc-llavero", 800, 500, "El llavero NFC con su frontal naranja y, al lado, un cajón suelto con el hueco para la pegatina", "The NFC keyring with its orange front and, next to it, a loose drawer with the recess for the sticker", "El frontal naranja es la pieza que se partió. A su lado, un cajón suelto.", "The orange front is the part that snapped. Next to it, a loose drawer.")}
  {L("Podía haber toqueteado los ajustes de la impresora hasta que saliera. Preferí arreglar el diseño: un talón de 0,4 mm bajo la cola de milano y el frontal de 1,2 a 1,6 mm de grosor. Ahora la parte más fina mide 0,42 mm y la placa es unas 2,4 veces más rígida. Está pendiente de reimprimir.", "I could have fiddled with the printer settings until it came out. I chose to fix the design instead: a 0.4 mm heel under the dovetail and the front going from 1.2 to 1.6 mm thick. The thinnest part now measures 0.42 mm and the plate is about 2.4 times stiffer. It's waiting to be reprinted.", "p")}
</section>

<section id="imprimir" data-reveal>
  <h2>{L("Imprimir: del modelo a la placa", "Printing: from model to plate")}</h2>
  {L("Imprimo con una Bambu Lab A1 con AMS Lite, que cambia sola entre cuatro colores. Los archivos no los preparo a mano: un script mío coloca las piezas y le dice a la impresora qué color lleva cada una. Después lamino cada placa desde la consola y miro los números: cuántos gramos de cada color, cuánto tarda y cuántas veces se para.", "I print on a Bambu Lab A1 with an AMS Lite, which switches between four colours on its own. I don't prepare the files by hand: a script of mine lays out the parts and tells the printer which colour each one gets. Then I slice every plate from the command line and look at the numbers: how many grams of each colour, how long it takes and how many times it stops.", "p")}
  {shot("ia-placa", 800, 600, "Placa de impresión con siete pares de pendientes pixel art colocados y numerados", "Print plate with seven pairs of pixel-art earrings laid out and numbered", "Una placa completa: siete pares, cuatro colores y ninguna pausa.", "A full plate: seven pairs, four colours and no pauses.")}
  {L("Lo de mirar las pausas tiene su historia. Las primeras veces, la impresora se paraba y me pedía cambiar el filamento a mano, con el AMS al lado sin hacer nada. El archivo usaba un perfil equivocado. Desde entonces, «cero pausas» va en la lista antes de darle a imprimir.", "There's a story behind checking the pauses. The first few times, the printer stopped and asked me to change the filament by hand, with the AMS sitting right there doing nothing. The file was using the wrong profile. Since then, “zero pauses” is on the checklist before I hit print.", "p")}
</section>

<section id="fallos" data-reveal>
  <h2>{L("El dispensador de vasos: romper para aprender", "The cup dispenser: breaking things to learn")}</h2>
  {L("Me pidieron un dispensador de vasos de cartón para café: bajas una palanca con el pulgar y cae un vaso. Todo impreso en PLA, sin un solo tornillo.", "I was asked for a dispenser for paper coffee cups: push a lever down with your thumb and one cup drops. All printed in PLA, without a single screw.", "p")}
  {L("La primera versión fue un desastre con mucha dignidad. El vaso no pasaba: le había dejado 0,25 mm de holgura por lado. Lo forcé un poco (error) y se rompieron tres piezas, todas por la unión entre capas, que es por donde rompe siempre una pieza impresa.", "The first version was a very dignified disaster. The cup wouldn't go through: I had left it 0.25 mm of clearance per side. I forced it a little (mistake) and three parts broke, all along the layer lines, which is where a printed part always breaks.", "p")}
  <div class="duo">
  {shot("ia-dispensador-v1", 800, 800, "Render de la primera versión del dispensador de vasos", "Render of the first version of the cup dispenser", "v1: se rompió al forzar el vaso.", "v1: broke when the cup was forced.")}
  {shot("ia-dispensador-v2", 800, 800, "Render de la segunda versión del dispensador de vasos, con palanca de pulgar naranja", "Render of the second version of the cup dispenser, with an orange thumb lever", "v2: más holgura y piezas más robustas.", "v2: more clearance and sturdier parts.")}
  </div>
  {L("Para la segunda no fui a ojo. Le di 1 mm de holgura por lado, con unas costillas que centran el vaso, y calculé cuánto aguantan las piezas que se habían roto: empujando la palanca con 100 N, la tensión entre capas baja de 117 a 10,5 MPa. El anillo de prueba ya encaja con el vaso. Me falta probar el mecanismo entero, así que todavía no canto victoria.", "For the second one I didn't eyeball it. I gave it 1 mm of clearance per side, with ribs that centre the cup, and calculated how much the broken parts can take: pushing the lever with 100 N, the stress between layers drops from 117 to 10.5 MPa. The test ring already fits the cup. I still have to try the whole mechanism, so I'm not celebrating yet.", "p")}
</section>

<section id="series" data-reveal>
  <h2>{L("Pendientes pixel art: dibujar con texto", "Pixel-art earrings: drawing with text")}</h2>
  {L("Para 3DOCNA hice una colección de pendientes de Halloween en pixel art. Cada pendiente es un dibujo hecho con letras en un archivo de texto: una letra, un píxel, un color. Un script comprueba que el dibujo se puede imprimir (que no queden piezas sueltas, que el pendiente cuelgue recto) y lo convierte en un modelo 3D con una pieza por color.", "For 3DOCNA I made a collection of pixel-art Halloween earrings. Each earring is a drawing made of letters in a text file: one letter, one pixel, one colour. A script checks that the drawing can be printed (no loose parts, the earring hangs straight) and turns it into a 3D model with one part per colour.", "p")}
  {shot("ia-pendientes", 800, 600, "Siete pendientes pixel art de Halloween con sus medidas: calavera, murciélago, fantasma, ojo sangrante, corazón atravesado, boca de vampiro y cuchillo", "Seven pixel-art Halloween earrings with their sizes: skull, bat, ghost, bleeding eye, dagger heart, vampire mouth and cleaver", "Uno de los tres juegos, con sus medidas.", "One of the three sets, with their sizes.")}
  <ul class="numbers">
    <li><b>17</b>{L("diseños en tres juegos, cada uno con su pareja en espejo.", "designs in three sets, each with its mirrored twin.")}</li>
    <li><b>1,2&nbsp;mm</b>{L("mide cada píxel: tres pasadas de boquilla. Más pequeño, se emborrona.", "is the size of each pixel: three nozzle passes. Any smaller and it smudges.")}</li>
    <li><b>101</b>{L("piezas generadas por el script, idénticas a las que ya tenía modeladas en Fusion.", "parts generated by the script, identical to the ones I had already modelled in Fusion.")}</li>
    <li><b>0</b>{L("pausas al imprimir cada placa, con los cuatro colores.", "pauses when printing each plate, with all four colours.")}</li>
  </ul>
  {L("Lo de las 101 piezas fue una comprobación. Un día Fusion no conectaba y generé los modelos directamente desde los dibujos. Para fiarme de ese atajo, rehíce con él los 11 pendientes que ya tenía en Fusion y comparé pieza a pieza. Salieron iguales.", "The 101 parts were a sanity check. One day Fusion wouldn't connect and I generated the models straight from the drawings. To trust that shortcut, I used it to redo the 11 earrings I already had in Fusion and compared them part by part. They came out the same.", "p")}
</section>

<section id="webs" data-reveal>
  <h2>{L("Webs: tres que ya están funcionando", "Websites: three that are already live")}</h2>
  {L("Las tres las hice igual. Yo decido qué tiene que poder hacer alguien que entra desde el móvil, qué contenido va y qué sobra. El código lo escribe casi todo el asistente. Y antes de publicar, la reviso yo, pantalla a pantalla.", "I made all three the same way. I decide what someone coming in from their phone has to be able to do, what content goes in and what doesn't belong. The assistant writes almost all the code. And before publishing, I review it myself, screen by screen.", "p")}

  <h3>3DOCNA</h3>
  {L("La web de la tienda que llevamos Natalia y yo. Tiene el catálogo y una cesta para pedir sin pagar nada por adelantado: primero hablamos y luego se imprime. También deja cambiar el tema, el tamaño de la letra y quitar las animaciones.", "The website of the shop Natalia and I run. It has the catalogue and a basket to order without paying anything up front: first we talk, then we print. It also lets you change the theme, the text size and switch off the animations.", "p")}
  {shot("web-3docna", 800, 500, "Portada de la web de 3DOCNA: «Impreso capa a capa en Elda», con la mascota del negocio", "3DOCNA website home: “Printed layer by layer in Elda”, with the shop's mascot", "3docna.netlify.app", "3docna.netlify.app")}
  {visit(WEB_3DOCNA)}

  <h3>Peluquería Octavio</h3>
  {L("Una peluquería de Elda. Enseña sus trabajos (tocas una foto y se amplía), tiene una carta de color para inspirarte y un botón para pedir cita por WhatsApp. Y te dice si ahora mismo está abierta, que es lo primero que uno quiere saber.", "A hair salon in Elda. It shows their work (tap a photo and it enlarges), has a colour chart for inspiration and a button to book over WhatsApp. And it tells you whether it's open right now, which is the first thing anyone wants to know.", "p")}
  {shot("web-peluqueria", 800, 500, "Portada de la web de Peluquería Octavio: el logo en un círculo de pincel, rodeado de fotos de trabajos", "Peluquería Octavio website home: the logo inside a brush-stroke circle, surrounded by photos of their work", "peluqueriaoctavio.netlify.app", "peluqueriaoctavio.netlify.app")}
  {L("De propina, diseñé para su mostrador un stand con fichas NFC: acercas el móvil y te conecta al wifi, te abre la web o el WhatsApp. Está modelado y listo para imprimir.", "As a bonus, I designed a stand with NFC tiles for their counter: hold your phone close and it connects you to the wifi, or opens the website or WhatsApp. It's modelled and ready to print.", "p")}
  {shot("ia-stand-nfc", 800, 500, "Render del stand NFC de la peluquería: logo y tres fichas con iconos de wifi, web y WhatsApp", "Render of the salon's NFC stand: logo and three tiles with wifi, web and WhatsApp icons", "Stand NFC de mostrador: wifi, web y WhatsApp.", "Counter NFC stand: wifi, web and WhatsApp.")}
  {visit(WEB_PELU)}

  <h3>Ziros · La Alkazaba</h3>
  {L("La web del cuartelillo Ziros para los Moros y Cristianos de Elda de 2026. El menú de cada día, el programa, las comparsas, el mapa y hasta logros y estadísticas, porque en fiestas todo es más divertido si puntúa.", "The website of the Ziros festival house for Elda's Moors and Christians festival in 2026. Each day's menu, the programme, the troupes, the map and even achievements and stats, because during the festival everything is more fun if it scores points.", "p")}
  {shot("web-ziros", 800, 500, "Pantalla de bienvenida de la web de Ziros, La Alkazaba: Moros y Cristianos, Elda 2026", "Welcome screen of the Ziros (La Alkazaba) website: Moors and Christians festival, Elda 2026", "zirosweb.netlify.app", "zirosweb.netlify.app")}
  {visit(WEB_ZIROS)}
</section>

<section id="certificacion" data-reveal>
  <h2>{L("Certificación", "Certification")}</h2>
  {L("Usar la IA es una cosa. Saber meterla dentro de un programa es otra, y de eso va esta certificación. Me la saqué en noviembre de 2026.", "Using AI is one thing. Knowing how to build it into a program is another, and that's what this certification is about. I earned it in November 2026.", "p")}
  <div class="callout"><b>AI Engineer for Developers Associate · DataCamp</b>{L("Expedida en noviembre de 2026 · válida hasta noviembre de 2028", "Issued November 2026 · valid until November 2028")} · <span>{L("ID de credencial", "Credential ID")}: <code>AIEDA0019761862659</code></span></div>
  <p><a class="btn btn--ink" href="{DATACAMP}" target="_blank" rel="noopener">{L("Verificar credencial", "Verify credential")}{icon("ext", "arrow")}</a></p>
</section>

<section id="limites" data-reveal>
  <h2>{L("Lo que no le dejo a la IA", "What I don't leave to the AI")}</h2>
  <ul>
    <li>{L("<strong>Medir.</strong> Las medidas salen del calibre, no de una suposición.", "<strong>Measuring.</strong> Dimensions come from the callipers, not from a guess.")}</li>
    <li>{L("<strong>Decir «ya está».</strong> Que el modelo no dé errores no significa que la pieza funcione.", "<strong>Saying “it's done”.</strong> A model with no errors doesn't mean the part works.")}</li>
    <li>{L("<strong>Decidir qué se publica.</strong> Tenía diseñados unos pendientes de un personaje con derechos de autor y se quedaron en el cajón.", "<strong>Deciding what gets published.</strong> I had designed a pair of earrings of a copyrighted character, and they stayed in the drawer.")}</li>
    <li>{L("<strong>La última mirada.</strong> Antes de imprimir o de publicar una web, lo reviso yo.", "<strong>The last look.</strong> Before printing or publishing a website, I check it myself.")}</li>
  </ul>
</section>
"""
    cover = f"""<figure class="case-cover-fig"><div class="case-cover skel">{pic("ia-nfc-llavero", "El llavero NFC modular con su frontal naranja y, al lado, un cajón intercambiable", "The modular NFC keyring with its orange front and, next to it, a swappable drawer", 800, 500, "(max-width: 760px) 100vw, 1120px", eager=True)}</div><figcaption>{L("Mi llavero NFC modular, tal como está modelado en Fusion.", "My modular NFC keyring, as modelled in Fusion.")}</figcaption></figure>"""
    case_page(
        file="ia.html",
        title="IA aplicada",
        title_en="Applied AI",
        h1=L("Yo dirijo, la IA ejecuta y yo verifico", "I direct, AI executes and I verify"),
        lede=L("Cómo trabajo con IA de verdad: mi llavero NFC, que es el proyecto en 3D del que más orgulloso estoy, lo que se me rompió por el camino y tres webs que ya están funcionando.", "How I actually work with AI: my NFC keyring, the 3D project I'm proudest of, what broke along the way and three websites that are already live."),
        facts=[("Método", "Method", L("Dirijo · ejecuta · verifico", "Direct · execute · verify")),
               ("Herramientas", "Tools", "Claude Code · Autodesk Fusion · Python · Bambu Studio"),
               ("Impresora", "Printer", "Bambu Lab A1 + AMS Lite"),
               ("Certificación", "Certification", f'<a class="link" href="{DATACAMP}" target="_blank" rel="noopener">AI Engineer for Developers · DataCamp</a>')],
        cover=cover,
        toc=[("metodo", "El método", "The method"), ("llavero", "El llavero NFC", "The NFC keyring"), ("imprimir", "Imprimir", "Printing"), ("fallos", "El dispensador", "The dispenser"), ("series", "Pendientes pixel art", "Pixel-art earrings"), ("webs", "Webs", "Websites"), ("certificacion", "Certificación", "Certification"), ("limites", "Lo que no le dejo", "What I keep")],
        body=body,
        prev=("tfg-superresolucion.html", L("TFG: superresolución con IA", "Thesis: AI super-resolution")),
        nxt=("castle-of-shadows.html", "Castle of Shadows"),
        desc_es="Cómo trabaja Octavio Gregorio con IA: un llavero NFC modular diseñado en Fusion, impresión 3D con sus fallos y arreglos, tres webs publicadas y la certificación AI Engineer de DataCamp.",
        desc_en="How Octavio Gregorio works with AI: a modular NFC keyring designed in Fusion, 3D printing with its failures and fixes, three live websites and DataCamp's AI Engineer certification.",
        extra_ld={"image": BASE + "assets/img/work/ia-nfc-llavero-1600.webp", "keywords": "IA aplicada, Claude Code, Autodesk Fusion, llavero NFC, impresión 3D, Bambu Lab A1, pixel art, desarrollo web"},
        lightbox_on=True,
        crumb_parent=("IA", "AI", "index.html#ia"),
        nav="ai",
    )


# =====================================================================
# CASE STUDY helper
# =====================================================================
def case_page(*, scripts=(), file, title, h1, lede, facts, cover, toc, body, prev, nxt, desc_es, desc_en, title_en, extra_ld=None, lightbox_on=False, crumb_parent=("Proyectos", "Work", "index.html#trabajo"), nav="work"):
    crumbs = [("Inicio", "Home", "index.html"), crumb_parent, (title, title, file)]
    art = {
        "@type": "CreativeWork",
        "name": title,
        "url": BASE + file,
        "author": {"@id": BASE + "#person"},
        "description": desc_es,
        "inLanguage": "es",
    }
    if extra_ld:
        art.update(extra_ld)
    out = head(
        path=file,
        title_es=f"{title} · Caso de estudio · Octavio Gregorio",
        title_en=f"{title_en} · Case study · Octavio Gregorio",
        desc_es=desc_es,
        desc_en=desc_en,
        ld_json=ld(PERSON, crumbs_ld([("Inicio", "index.html"), (crumb_parent[0], crumb_parent[2]), (title, file)]), art),
        og_type="article",
    )
    out += header(nav)
    facts_html = "".join(f"<div><dt>{L(a, b)}</dt><dd>{c}</dd></div>" for a, b, c in facts)
    toc_html = "".join(f'<li><a href="#{i}">{L(es, en)}</a></li>' for i, es, en in toc)
    out += f"""<main id="main" tabindex="-1">
{breadcrumbs(crumbs)}
<header class="case-hero wrap">
  <h1 class="display" data-enter style="--i:1">{h1}</h1>
  <p class="lede" data-enter style="--i:2">{lede}</p>
  <dl class="facts" data-enter style="--i:3">{facts_html}</dl>
</header>
<div class="wrap" data-enter style="--i:4">
{cover}
</div>
<div class="wrap prose-grid">
  <aside class="toc" aria-label="En esta página" data-es-aria-label="En esta página" data-en-aria-label="On this page">
    <p class="sub-h">{L("En esta página", "On this page")}</p>
    <ol>{toc_html}</ol>
  </aside>
  <article class="prose">
{body}
  </article>
</div>
{cta_band()}
{next_case(prev, nxt)}
</main>
{lightbox() if lightbox_on else ""}
{"".join(scripts)}
"""
    out += footer()
    write(file, out)


# =====================================================================
# TFG
# =====================================================================
def fig(src, w, h, alt_es, alt_en, cap_es, cap_en, zoom=None, cls=""):
    inner = f'<img src="{src}" alt="{html.escape(alt_es)}" data-es-alt="{html.escape(alt_es)}" data-en-alt="{html.escape(alt_en)}" width="{w}" height="{h}" loading="lazy" decoding="async">'
    if zoom:
        inner = f'<div class="gallery"><button type="button" data-full="{zoom}" aria-label="{html.escape(alt_es)}" data-es-aria-label="{html.escape(alt_es)}" data-en-aria-label="{html.escape(alt_en)}"><span class="skel" style="display:block">{inner}</span></button></div>'
    else:
        inner = f'<div class="skel figbox">{inner}</div>'
    return f'<figure class="{cls}">{inner}<figcaption>{L(cap_es, cap_en)}</figcaption></figure>'


def tfg():
    modes = [("Rendimiento", "Performance", "480×270 · x4", "60", "29.3 dB"),
             ("Equilibrado", "Balanced", "640×360 · x3", "48", "31.0 dB"),
             ("Calidad", "Quality", "960×540 · x2", "25", "35.0 dB")]
    mode_rows = "".join(f"<tr><td>{L(a, b)}</td><td>{c}</td><td>{d}</td><td>{e}</td></tr>" for a, b, c, d, e in modes)
    body = f"""
<section id="problema" data-reveal>
  <h2>{L("El problema", "The problem")}</h2>
  {L("La mayoría de equipos de juego tienen dos GPUs: la dedicada (dGPU), que renderiza el juego, y una integrada (iGPU) dentro del procesador. Durante una partida, la dedicada va al límite y la integrada está prácticamente parada. Es potencia de cálculo que ya has pagado y no usas.", "Most gaming machines have two GPUs: the dedicated one (dGPU) that renders the game, and an integrated one (iGPU) inside the CPU. During a session the dGPU is maxed out while the iGPU sits almost idle — compute you've paid for and never use.", "p")}
  {L("DLSS, FSR y XeSS hacen el reescalado en la misma GPU que renderiza, así que compiten por ella. La pregunta del trabajo: ¿se puede pasar esa carga a la iGPU, en tiempo real y sin tocar el juego?", "DLSS, FSR and XeSS upscale on the same GPU that renders, so they compete for it. The question: can that load move to the iGPU, in real time, without touching the game?", "p")}
</section>

<section id="arquitectura" data-reveal>
  <h2>{L("La arquitectura", "The architecture")}</h2>
  {L("La dGPU renderiza el juego en pequeño; el frame viaja una sola vez por el bus PCIe hasta la memoria principal y la iGPU, que comparte esa memoria con la CPU, lo reconstruye a resolución completa. El jugador solo ve la reconstrucción.", "The dGPU renders the game small; the frame crosses the PCIe bus once into main memory, and the iGPU, which shares that memory with the CPU, rebuilds it at full resolution. The player only sees the reconstruction.", "p")}
  {fig("assets/img/work/tfg-arquitectura.webp", 1400, 842, "Diagrama de la arquitectura híbrida: la dGPU renderiza en pequeño, el frame pasa a la memoria compartida y la iGPU lo reconstruye con IA", "Hybrid architecture diagram: the dGPU renders small, the frame goes to shared memory and the iGPU rebuilds it with AI", "Figura 3.1 de la memoria: reparto de tareas entre CPU, iGPU y dGPU.", "Figure 3.1 from the thesis: how work is split between CPU, iGPU and dGPU.", zoom="assets/img/work/tfg-arquitectura.webp")}
</section>

<section id="sistema" data-reveal>
  <h2>{L("Cómo funciona por dentro", "How it works inside")}</h2>
  {L("Es un sistema completo que funciona con cualquier aplicación OpenGL en Linux, sin modificarla. Todo el código es abierto.", "It's an end-to-end system that works with any OpenGL application on Linux, unmodified. All the code is open source.", "p")}
  <ol class="pipeline">
    <li><b>{L("Render", "Render")}</b>{L("El juego corre oculto en una pantalla virtual (Xvfb) y la dGPU lo renderiza a baja resolución vía PRIME.", "The game runs hidden on a virtual display (Xvfb) and the dGPU renders it at low resolution via PRIME.")}</li>
    <li><b>{L("Captura", "Capture")}</b>{L("Una librería en C inyectada con <code>LD_PRELOAD</code> intercepta <code>glXSwapBuffers</code> y copia el frame.", "A C library injected with <code>LD_PRELOAD</code> intercepts <code>glXSwapBuffers</code> and copies the frame.")}</li>
    <li><b>{L("Transferencia", "Transfer")}</b>{L("El frame se publica en memoria compartida POSIX, sin copias extra.", "The frame is published to POSIX shared memory, with no extra copies.")}</li>
    <li><b>{L("Reconstrucción", "Rebuild")}</b>{L("La iGPU lo reescala con FSRCNN (OpenVINO) y se muestra en una sola ventana.", "The iGPU upscales it with FSRCNN (OpenVINO) and it's shown in a single window.")}</li>
  </ol>
  <h3>{L("Los detalles que costaron", "The details that took work")}</h3>
  <ul>
    <li>{L("<strong>Motores modernos:</strong> Minecraft (LWJGL3/GLFW) no llama a <code>glXSwapBuffers</code> directamente, sino que pide el puntero en tiempo de ejecución. El wrapper intercepta también <code>dlsym</code> y <code>glXGetProcAddressARB</code>.", "<strong>Modern engines:</strong> Minecraft (LWJGL3/GLFW) doesn't call <code>glXSwapBuffers</code> directly; it asks for the pointer at runtime. The wrapper also intercepts <code>dlsym</code> and <code>glXGetProcAddressARB</code>.")}</li>
    <li>{L("<strong>Shaders que esconden el frame:</strong> Iris/Photon dejan un framebuffer intermedio enlazado y la captura se paraba en silencio. Se fuerza la lectura del framebuffer de la ventana y se restaura después.", "<strong>Shaders hiding the frame:</strong> Iris/Photon leave an intermediate framebuffer bound and capture silently stopped. The wrapper forces a read from the window framebuffer and restores it afterwards.")}</li>
    <li>{L("<strong>Captura sin presentación:</strong> en la pantalla virtual, presentar cada frame por software era el cuello de botella. Como nadie ve esa pantalla, el wrapper captura y no presenta: el render pasó de ~13 a 44,6 FPS.", "<strong>Capture without presenting:</strong> on the virtual display, presenting each frame in software was the bottleneck. Since nobody sees that display, the wrapper captures and skips presenting: render went from ~13 to 44.6 FPS.")}</li>
    <li>{L("<strong>Jugar de verdad:</strong> teclado y ratón se reenvían al juego oculto con XTEST, en modo relativo durante la partida y absoluto en los menús.", "<strong>Actually playable:</strong> keyboard and mouse are forwarded to the hidden game via XTEST — relative during gameplay, absolute in menus.")}</li>
  </ul>
</section>

<section id="resultados" data-reveal>
  <h2>{L("Qué salió", "Results")}</h2>
  {L("Ocho experimentos en un sobremesa con Intel Core Ultra 7 265K (con iGPU) y NVIDIA RTX 5060, usando glxgears, SuperTuxKart y Minecraft con el paquete de shaders Photon para saturar la dGPU.", "Eight experiments on a desktop with an Intel Core Ultra 7 265K (with iGPU) and an NVIDIA RTX 5060, using glxgears, SuperTuxKart and Minecraft with the Photon shader pack to saturate the dGPU.", "p")}
  <ul class="numbers">
    <li><b>+33&nbsp;%</b>{L("de fluidez frente a renderizar nativo a 1080p (57,6 frente a 43,4 FPS).", "smoother than native rendering at 1080p (57.6 vs 43.4 FPS).")}</li>
    <li><b>×2</b>{L("casi, frente al nativo en 4K (54,9 frente a 25,7 FPS).", "almost, versus native at 4K (54.9 vs 25.7 FPS).")}</li>
    <li><b>15/15</b>{L("combinaciones en las que la iGPU gana a hacer la IA en la propia dGPU, hasta +26,6 FPS.", "combinations where the iGPU beats running the AI on the dGPU itself, up to +26.6 FPS.")}</li>
    <li><b>&lt;1&nbsp;ms</b>{L("para capturar y mover cada frame: menos del 3&nbsp;% del retardo.", "to capture and move each frame: under 3% of the latency.")}</li>
  </ul>
  {fig("assets/img/work/tfg-fps-x3.webp", 1040, 650, "Gráfica de FPS del juego según la resolución de entrada con escala x3: la híbrida se mantiene arriba mientras la dedicada y la nativa caen", "Game FPS by input resolution at x3: hybrid stays on top while dedicated and native drop", "FPS del juego con escala x3: híbrida (IA en iGPU), dedicada (IA en dGPU) y render nativo.", "Game FPS at x3 scale: hybrid (AI on iGPU), dedicated (AI on dGPU) and native render.", zoom="assets/img/work/tfg-fps-x3.webp")}
  {L("La clave está en un experimento de carga: con la dGPU libre, la inferencia allí es 2,5 veces más rápida que en la iGPU. Pero cuando la dGPU está ocupada renderizando, su tiempo se triplica (de 4,1 a 11,1 ms) mientras la iGPU sigue estable. La ventaja no es que la iGPU sea más rápida: es que libera a la dGPU justo cuando más falta hace.", "The key is a load experiment: with the dGPU free, inference there is 2.5× faster than on the iGPU. But once the dGPU is busy rendering, its time triples (4.1 → 11.1 ms) while the iGPU stays flat. The win isn't that the iGPU is faster. It's that it frees the dGPU exactly when it's needed.", "p")}
  <h3>{L("Modos de calidad", "Quality modes")}</h3>
  {L("Como en DLSS, el sistema ofrece tres preajustes (salida 1080p):", "Like DLSS, the system offers three presets (1080p output):", "p")}
  <table class="modes">
    <thead><tr><th>{L("Modo", "Mode")}</th><th>{L("Render", "Render")}</th><th>FPS</th><th>PSNR</th></tr></thead>
    <tbody>{mode_rows}</tbody>
  </table>
  {fig("assets/img/work/tfg-zoom.webp", 480, 830, "Ampliación de la misma zona: render nativo, reescalado bicúbico y reconstrucción FSRCNN", "Zoomed crop of the same area: native render, bicubic upscale and FSRCNN reconstruction", "De arriba abajo: nativo, bicúbico y FSRCNN en la iGPU (modo Equilibrado).", "Top to bottom: native, bicubic and FSRCNN on the iGPU (Balanced mode).", zoom="assets/img/work/tfg-zoom.webp", cls="narrow")}
  {L("Y una conclusión honesta: la calidad la manda la resolución a la que renderizas (+11 dB de 144p a 720p), no el modelo. FSRCNN se eligió por ligero, no por listo, y apenas mejora al bicúbico. El margen de calidad está en usar un modelo mejor; la arquitectura ya funciona.", "And an honest takeaway: quality is driven by the render resolution (+11 dB from 144p to 720p), not the model. FSRCNN was picked for being light, not clever, and barely beats bicubic. The quality headroom is in a better model; the architecture already works.", "p")}
</section>

<section id="aprendido" data-reveal>
  <h2>{L("Lo que me llevo", "What I took away")}</h2>
  {L("Empezó en unas prácticas en la EPS en marzo de 2025 y acabó siendo el TFG en julio de 2026. Me obligó a bajar a capas que en la carrera solo había visto de pasada: interceptar llamadas de OpenGL, pelearme con drivers, compositores y servidores gráficos.", "It started as an internship at the EPS in March 2025 and became my thesis in July 2026. It pushed me into layers I'd only glimpsed at university: intercepting OpenGL calls, wrestling with drivers, compositors and display servers.", "p")}
  {L("Lo que más me enseñó fueron los errores: medidas que tuve que repetir por dejar el juego abierto de fondo, o una pantalla virtual que durante semanas parecía hacer inviable la arquitectura y acabó siendo su mejor escenario. Lo siguiente sería pasar el postprocesado a la GPU, montar un pipeline asíncrono y probar la NPU del procesador.", "What taught me most were the mistakes: measurements I had to redo because the game was left running in the background, or a virtual display that for weeks seemed to kill the idea and ended up being its best setup. Next steps would be moving post-processing to the GPU, an asynchronous pipeline and trying the CPU's NPU.", "p")}
  <div class="callout"><b>{L("Nota: 10 · Matrícula de Honor", "Grade: 10/10 · with distinction")}</b>{L("Tutores: Antonio Macía Lillo e Higinio Mora Mora (Dpto. de Tecnología Informática y Computación, Universidad de Alicante).", "Supervisors: Antonio Macía Lillo and Higinio Mora Mora (Dept. of Computer Technology, University of Alicante).")}</div>
  <p style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn btn--ink" href="https://hdl.handle.net/10045/170538" target="_blank" rel="noopener">{L("Leer la memoria en RUA", "Read the thesis (RUA, Spanish)")}{icon("ext", "arrow")}</a><a class="btn" href="https://github.com/cloudlab-aia/game_external_proc" target="_blank" rel="noopener">{icon("github")}{L("Código en GitHub", "Code on GitHub")}</a></p>
</section>
"""
    cover = f"""<figure class="case-cover-fig"><div class="case-cover skel">{img("assets/img/work/tfg-fsrcnn-1280.webp", "Minecraft con shaders Photon: un río entre bambú, reconstruido a 1080p por FSRCNN en la iGPU desde 640×360", 1280, 720, eager=True).replace('<img ', '<img data-en-alt="Minecraft with Photon shaders: a river among bamboo, rebuilt to 1080p by FSRCNN on the iGPU from 640×360" ')}</div><figcaption>{L("Frame reconstruido por la iGPU: el juego renderizó a 640×360 y lo que ves sale a 1080p.", "Frame rebuilt by the iGPU: the game rendered at 640×360 and what you see comes out at 1080p.")}</figcaption></figure>"""
    case_page(
        file="tfg-superresolucion.html",
        title="TFG: superresolución con IA",
        title_en="Thesis: AI super-resolution",
        h1=L("Reescalar juegos con IA usando la GPU que nadie usa", "Upscaling games with AI on the GPU nobody uses"),
        lede=L("Trabajo de Fin de Grado: un sistema híbrido dGPU + iGPU que reconstruye cada frame a resolución completa en tiempo real, sin modificar el juego. Nota: 10 con mención a Matrícula de Honor.", "Bachelor's thesis: a hybrid dGPU + iGPU system that rebuilds every frame at full resolution in real time, without modifying the game. Graded 10/10 with distinction."),
        facts=[("Periodo", "Period", L("Mar 2025 – Jul 2026", "Mar 2025 – Jul 2026")), ("Tipo", "Type", L("TFG · Universidad de Alicante", "Thesis · Univ. of Alicante")), ("Resultado", "Result", L("10 · Matrícula de Honor", "10/10 · distinction")), ("Stack", "Stack", "C · Python · OpenGL/GLX · OpenVINO · ONNX Runtime · Linux")],
        cover=cover,
        toc=[("problema", "El problema", "The problem"), ("arquitectura", "La arquitectura", "The architecture"), ("sistema", "Cómo funciona", "How it works"), ("resultados", "Qué salió", "Results"), ("aprendido", "Lo que me llevo", "Takeaways")],
        body=body,
        prev=("tower-hero.html", "Tower Hero"),
        nxt=("castle-of-shadows.html", "Castle of Shadows"),
        desc_es="TFG de Octavio Gregorio (10, Matrícula de Honor): sistema híbrido dGPU + iGPU para superresolución con IA en videojuegos. +33 % de FPS frente al render nativo a 1080p.",
        desc_en="Octavio Gregorio's thesis (10/10, distinction): a hybrid dGPU + iGPU system for real-time AI super-resolution in games. +33% FPS over native rendering at 1080p.",
        extra_ld={"@type": "Thesis", "inSupportOf": "Grado en Ingeniería Multimedia", "sameAs": ["https://hdl.handle.net/10045/170538", "https://github.com/cloudlab-aia/game_external_proc"], "datePublished": "2026-09-10", "image": BASE + "assets/img/work/tfg-fsrcnn-1280.webp", "sourceOrganization": {"@type": "CollegeOrUniversity", "name": "Universidad de Alicante"}, "keywords": "superresolución, upscaling, GPU integrada, GPU dedicada, arquitectura híbrida, videojuegos, FSRCNN, RealESRGAN, OpenCL, OpenVINO"},
        lightbox_on=True,
    )


# =====================================================================
# CASTLE OF SHADOWS
# =====================================================================
def castle():
    body = f"""
<section id="proyecto" data-reveal>
  <h2>{L("El proyecto", "The project")}</h2>
  {L("Castle of Shadows es un videojuego 3D de acción y mazmorras hecho en equipo, dentro de Zero Studios, para la asignatura de Videojuegos de la carrera. La condición: nada de Unity ni Unreal. El motor lo construye el propio equipo en C++ sobre OpenGL y raylib.", "Castle of Shadows is a 3D action/dungeon game made as a team, under Zero Studios, for the Games course of my degree. The rule: no Unity, no Unreal. The team builds its own engine in C++ on top of OpenGL and raylib.", "p")}
  {L("Eso significa que cosas que un motor comercial da hechas (render, cámara, escena, entrada, colisiones) hay que diseñarlas, repartirlas y mantenerlas entre todos mientras el juego avanza.", "That means everything a commercial engine gives you for free (rendering, camera, scene, input, collisions) has to be designed, split up and maintained by the team while the game moves forward.", "p")}
  {yt("oQshnOxXmU0", "Castle of Shadows — tráiler", "Castle of Shadows — trailer", "Ver vídeo", "Watch video")}
</section>

<section id="rol" data-reveal>
  <h2>{L("Mi papel", "My role")}</h2>
  {L("Coordiné al equipo, programé el motor y me encargué de que el producto saliera adelante.", "I led the team, programmed the engine and made sure the product shipped.", "p")}
  <ul>
    <li>{L("<strong>Planificación:</strong> reparto de tareas y ritmo de trabajo del equipo durante todo el curso.", "<strong>Planning:</strong> splitting tasks and setting the team's pace for the whole year.")}</li>
    <li>{L("<strong>Prioridades:</strong> decidir qué funcionalidades entraban en cada entrega y cuáles esperaban.", "<strong>Priorities:</strong> deciding which features made each milestone and which waited.")}</li>
    <li>{L("<strong>Motor:</strong> programación del motor propio y participación en sus decisiones técnicas.", "<strong>Engine:</strong> programming the in-house engine and taking part in its technical decisions.")}</li>
    <li>{L("<strong>Seguimiento:</strong> controlar entregables para llegar a cada hito con algo jugable.", "<strong>Tracking:</strong> keeping an eye on deliverables so every milestone had something playable.")}</li>
  </ul>
</section>

<section id="leccion" data-reveal>
  <h2>{L("Por qué lo cuento", "Why it matters")}</h2>
  {L("Es el proyecto donde más se juntan las dos cosas que quiero hacer: entender la parte técnica lo bastante como para tomar decisiones con criterio, y organizar a la gente para que esas decisiones se conviertan en un juego terminado.", "It's the project where the two things I want to do meet: understanding the tech well enough to make sound calls, and organising people so those calls turn into a finished game.", "p")}
  <div class="callout"><b>{L("Capturas y vídeo, en camino", "More screenshots and video coming")}</b>{L('Se trabajará en la mejora del producto para pulirlo. Mientras, el equipo publica avances en <a class="link" href="https://www.instagram.com/realzerostudios/" target="_blank" rel="noopener">Instagram @realzerostudios</a>.', 'We\'ll keep improving and polishing the game. Meanwhile the team posts progress on <a class="link" href="https://www.instagram.com/realzerostudios/" target="_blank" rel="noopener">Instagram @realzerostudios</a>.')}</div>
</section>
"""
    cover = f"""<div class="case-cover skel">{img("assets/img/work/cos-cover-1600.webp", "Arte de Castle of Shadows: un caballero con armadura low-poly apoyado en su espada sobre fondo rojo, junto al logo del juego", 1600, 900, eager=True, srcset=work("cos-cover"), sizes="(max-width: 1200px) 100vw, 1120px").replace('<img ', '<img data-en-alt="Castle of Shadows key art: a low-poly armoured knight leaning on his sword over a red background, next to the game logo" ')}</div>"""
    case_page(
        file="castle-of-shadows.html",
        title="Castle of Shadows",
        title_en="Castle of Shadows",
        h1="Castle of Shadows",
        lede=L("Un juego 3D de acción y mazmorras sobre un motor propio en C++. Coordiné al equipo, programé el motor y sacamos el producto adelante.", "A 3D action/dungeon game on an in-house C++ engine. I led the team, programmed the engine and we shipped the product."),
        facts=[("Año", "Year", "2025–2026"), ("Equipo", "Team", "Zero Studios"), ("Rol", "Role", L("Coordinación · programación del motor", "Team lead · engine programming")), ("Stack", "Stack", "C++ · OpenGL · raylib")],
        cover=cover,
        toc=[("proyecto", "El proyecto", "The project"), ("rol", "Mi papel", "My role"), ("leccion", "Por qué lo cuento", "Why it matters")],
        body=body,
        prev=("tfg-superresolucion.html", L("TFG: superresolución", "Thesis: super-resolution")),
        nxt=("tower-hero.html", "Tower Hero"),
        desc_es="Castle of Shadows: videojuego 3D de acción con motor propio en C++, OpenGL y raylib. Octavio Gregorio coordinó al equipo de Zero Studios y programó el motor.",
        desc_en="Castle of Shadows: 3D action game on an in-house C++/OpenGL/raylib engine. Octavio Gregorio led the Zero Studios team and programmed the engine.",
        extra_ld={"@type": "VideoGame", "gamePlatform": "PC", "genre": "Action", "image": BASE + "assets/img/work/cos-cover-1600.webp", "author": {"@type": "Organization", "name": "Zero Studios"}, "contributor": {"@id": BASE + "#person"}},
    )


# =====================================================================
# TOWER HERO
# =====================================================================
def tower():
    shots = [
        ("towerhero-1", "Nivel 1: la torre en el centro del mapa y los primeros enemigos acercándose", "Level 1: the tower in the middle of the map with the first enemies closing in"),
        ("towerhero-2", "Nivel 2: la torre recibe el ataque de enemigos por varios flancos", "Level 2: the tower under attack from several sides"),
        ("towerhero-3", "Nivel 2 con la paleta oscura, justo al activar la energía de la torre", "Level 2 with the dark palette, right as the tower's energy fires"),
        ("towerhero-4", "Nivel 3: una oleada numerosa rodeando la torre", "Level 3: a large wave surrounding the tower"),
    ]
    gal = "".join(
        f"""<figure><button type="button" data-full="assets/img/work/{n}.webp" aria-label="{html.escape(es)}" data-en-aria-label="{html.escape(en)}" data-es-aria-label="{html.escape(es)}"><span class="skel" style="display:block"><img src="assets/img/work/{n}.webp" alt="{html.escape(es)}" data-es-alt="{html.escape(es)}" data-en-alt="{html.escape(en)}" width="800" height="724" loading="lazy" decoding="async"></span></button></figure>"""
        for n, es, en in shots
    )
    body = f"""
<section id="juego" data-reveal>
  <h2>{L("El juego", "The game")}</h2>
  {L("Las fuerzas oscuras avanzan hacia la torre de tu reino y hay que aguantar. Tocas a los enemigos para eliminarlos (algunos necesitan varios golpes). Cada seis derrotados se carga la energía de la torre, y con <kbd>A</kbd> la descargas contra todos. Si un solo enemigo llega a la torre, se acaba la partida.", "Dark forces march on your kingdom's tower and you have to hold. You tap enemies to take them out (some need several hits). Every six kills charge the tower's energy, and <kbd>A</kbd> unleashes it on everyone. If a single enemy reaches the tower, it's game over.", "p")}
  {L("Cinco niveles con dificultad creciente, pensado para partidas cortas.", "Five levels of rising difficulty, built for short sessions.", "p")}
  {yt("ULPoZf-G2Yo", "Tower Hero — gameplay", "Tower Hero — gameplay", "Ver gameplay", "Watch gameplay")}
</section>

<section id="jugar" data-reveal>
  <h2>{L("Juégalo aquí", "Play it here")}</h2>
  {L("Es la misma ROM que presentamos al concurso, corriendo en un emulador de Game Boy dentro de la página. No se descarga nada hasta que pulses encender.", "It's the same ROM we entered in the jam, running in a Game Boy emulator right in the page. Nothing downloads until you press power.", "p")}
  <div class="gb" id="gb" data-rom="assets/games/towerhero.gb" data-cta-hide>
    <div class="gb-body">
      <div class="gb-bezel">
        <span class="gb-led" aria-hidden="true"></span>
        <div class="gb-lcd">
          <canvas id="gb-canvas" width="160" height="144" tabindex="-1" aria-label="Pantalla de la Game Boy" data-es-aria-label="Pantalla de la Game Boy" data-en-aria-label="Game Boy screen"></canvas>
          <button class="gb-power" type="button" id="gb-power">{icon("play")}{L("Encender", "Power on")}</button>
          <p class="gb-msg" id="gb-msg" role="status" hidden></p>
        </div>
        <p class="gb-brand">PocketBoy <i>TOWER HERO</i></p>
      </div>
      <div class="gb-controls" aria-label="Controles" data-es-aria-label="Controles" data-en-aria-label="Controls">
        <div class="gb-dpad">
          <button type="button" data-btn="up" aria-label="Arriba" data-es-aria-label="Arriba" data-en-aria-label="Up"></button>
          <button type="button" data-btn="left" aria-label="Izquierda" data-es-aria-label="Izquierda" data-en-aria-label="Left"></button>
          <span aria-hidden="true"></span>
          <button type="button" data-btn="right" aria-label="Derecha" data-es-aria-label="Derecha" data-en-aria-label="Right"></button>
          <button type="button" data-btn="down" aria-label="Abajo" data-es-aria-label="Abajo" data-en-aria-label="Down"></button>
        </div>
        <div class="gb-ab">
          <button type="button" data-btn="b">B</button>
          <button type="button" data-btn="a">A</button>
        </div>
        <div class="gb-ss">
          <button type="button" data-btn="select">SELECT</button>
          <button type="button" data-btn="start">START</button>
        </div>
      </div>
    </div>
    <div class="gb-side">
      <p class="sub-h">{L("Controles con teclado", "Keyboard controls")}</p>
      <dl class="gb-keys">
        <div><dt><kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> {L("o", "or", "span", "kbd-or")} <kbd>←</kbd><kbd>↑</kbd><kbd>→</kbd><kbd>↓</kbd></dt><dd>{L("Moverse", "Move")}</dd></div>
        <div><dt><kbd>F</kbd></dt><dd>{L("Botón A", "A button")}</dd></div>
        <div><dt><kbd>Enter</kbd></dt><dd>{L("Pausar / reanudar", "Pause / resume")}</dd></div>
      </dl>
      <p class="muted" style="font-size:.92rem">{L("En móvil, usa los botones de la consola. También funciona con mando.", "On mobile, use the console's buttons. Gamepads work too.")}</p>
      <div class="gb-tools">
        <button class="btn btn--sm" type="button" id="gb-pause" disabled>{L("Pausa", "Pause")}</button>
        <button class="btn btn--sm" type="button" id="gb-reset" disabled>{L("Reiniciar", "Reset")}</button>
        <button class="btn btn--sm" type="button" id="gb-full" disabled>{L("Pantalla completa", "Fullscreen")}</button>
        <button class="btn btn--sm" type="button" id="gb-sound" aria-pressed="true" disabled>{L("Sonido: sí", "Sound: on")}</button>
      </div>
    </div>
  </div>
</section>

<section id="restricciones" data-reveal>
  <h2>{L("Programar para una Game Boy", "Programming for a Game Boy")}</h2>
  {L("No hay motor ni lenguaje de alto nivel: todo está escrito en ensamblador Z80 (el dialecto de la CPU de la Game Boy). La consola tiene una pantalla de 160×144 píxeles, cuatro tonos y unos pocos KB de RAM de trabajo, así que cada sprite, cada byte de memoria y cada ciclo cuentan.", "No engine, no high-level language: everything is written in Z80-style assembly for the Game Boy's CPU. The console has a 160×144 screen, four shades and a few KB of working RAM, so every sprite, byte and cycle counts.", "p")}
  {L("Lo hicimos entre tres personas del equipo PocketBoy: Javier Sainz-Pardo Tenza, Ángela Cabrera Ruiz y yo. El resultado es un <code>.gb</code> que corre en hardware real y en emulador.", "Three of us built it as PocketBoy: Javier Sainz-Pardo Tenza, Ángela Cabrera Ruiz and me. The result is a <code>.gb</code> ROM that runs on real hardware and emulators.", "p")}
  <h3>{L("Mi papel", "My role")}</h3>
  {L("Hice de project manager del equipo y de programador en las dos capas del juego: el <strong>gameplay</strong> (enemigos, oleadas, energía de la torre, niveles) y el <strong>funcionamiento interno</strong> que lo sostiene en la Game Boy.", "I was the team's project manager and a programmer on both layers of the game: the <strong>gameplay</strong> (enemies, waves, tower energy, levels) and the <strong>internal systems</strong> that make it run on the Game Boy.", "p")}
  <div class="gallery gallery--2 pixel">{gal}</div>
</section>

<section id="concurso" data-reveal>
  <h2>GBRetroDev'25</h2>
  {L("Tower Hero fue entrada oficial de <strong>GBRetroDev'25: Heroes of ASM 2</strong>, el concurso de desarrollo para Game Boy en ensamblador. Presentarlo implicaba cumplir las bases, cerrar una versión estable y publicarla.", "Tower Hero was an official entry to <strong>GBRetroDev'25: Heroes of ASM 2</strong>, the Game Boy assembly game jam. Entering meant meeting the rules, locking a stable build and publishing it.", "p")}
  <p><a class="btn btn--ink" href="{ITCH}" target="_blank" rel="noopener">{icon("itch")}{L("Jugar en itch.io", "Play on itch.io")}{icon("ext", "arrow")}</a></p>
</section>
"""
    cover = f"""<div class="case-cover case-cover--contain skel" style="background:#95a297"><img src="assets/img/work/towerhero-cover.webp" alt="Portada de Tower Hero: un héroe en lo alto de una torre de piedra rodeado de esqueletos, murciélagos y una serpiente, en pixel art" data-es-alt="Portada de Tower Hero: un héroe en lo alto de una torre de piedra rodeado de esqueletos, murciélagos y una serpiente, en pixel art" data-en-alt="Tower Hero cover art: a hero on top of a stone tower surrounded by skeletons, bats and a snake, in pixel art" width="900" height="900" fetchpriority="high" decoding="async" style="image-rendering:pixelated"></div>"""
    case_page(
        file="tower-hero.html",
        title="Tower Hero",
        title_en="Tower Hero",
        h1="Tower Hero",
        lede=L("Un tower defense para Game Boy escrito en ensamblador Z80 por un equipo de tres. Entrada oficial de GBRetroDev'25: Heroes of ASM 2.", "A Game Boy tower defense written in Z80 assembly by a team of three. Official entry to GBRetroDev'25: Heroes of ASM 2."),
        facts=[("Año", "Year", "2025"), ("Rol", "Role", L("PM · programación", "PM · programming")), ("Equipo", "Team", "PocketBoy (3) · Game Boy"), ("Stack", "Stack", L("Ensamblador Z80", "Z80 assembly"))],
        cover=cover,
        toc=[("juego", "El juego", "The game"), ("jugar", "Juégalo aquí", "Play it here"), ("restricciones", "Programar para Game Boy", "Game Boy constraints"), ("concurso", "GBRetroDev'25", "GBRetroDev'25")],
        body=body,
        prev=("castle-of-shadows.html", "Castle of Shadows"),
        nxt=("tfg-superresolucion.html", L("TFG: superresolución", "Thesis: super-resolution")),
        desc_es="Tower Hero: tower defense para Game Boy en ensamblador Z80, entrada oficial de GBRetroDev'25. Caso de estudio de Octavio Gregorio con capturas y gameplay.",
        desc_en="Tower Hero: a Game Boy tower defense in Z80 assembly, official GBRetroDev'25 entry. Case study by Octavio Gregorio with screenshots and gameplay.",
        extra_ld={"@type": "VideoGame", "gamePlatform": "Game Boy", "genre": "Tower defense", "url": BASE + "tower-hero.html", "sameAs": ITCH, "image": BASE + "assets/img/work/towerhero-cover.webp"},
        lightbox_on=True,
        scripts=['<script src="assets/js/gb-player.js?v=' + V + '" defer></script>'],
    )


# =====================================================================
# 3D projects (old URLs kept)
# =====================================================================
ARCH = ("Archivo", "Archive", "elements.html")


def interiorismo():
    day = [("taj-dia", "Vista general de día: estanques, braseros encendidos y el templete al fondo"),
           ("taj-dia1", "Pirámide escalonada en el centro del estanque, con luz cenital"),
           ("taj-dia2", "Vista aérea de los estanques y las plataformas de mármol"),
           ("taj-dia4", "Zona de descanso con alfombra roja, cojines y mesa baja con velas"),
           ("taj-dia5", "Templete de madera tallada con celosía y luz cálida interior"),
           ("taj-dia6", "Pasillo de entrada enmarcado por paneles de celosía"),
           ("taj-dia7", "Perspectiva del pasillo central entre dos estanques"),
           ("taj-dia8", "Estanques y pirámides desde un lateral"),
           ("taj-dia9", "Estanque en primer plano con el templete al fondo"),
           ("taj-dia10", "Detalle del estanque con braseros y pirámide oscura")]
    night = [("taj-noche1", "La sala de noche, iluminada solo por braseros y velas"),
             ("taj-noche2", "Zona de descanso de noche con velas sobre la mesa baja"),
             ("taj-noche2_luz", "La misma zona con una luz adicional sobre la alfombra"),
             ("taj-noche3", "Templete de noche con el interior iluminado en rojo"),
             ("taj-noche4", "Pasillo de entrada de noche"),
             ("taj-noche5", "Estanques de noche con braseros encendidos"),
             ("taj-noche6", "Vista frontal del templete desde el estanque, de noche"),
             ("taj-noche7", "Círculo de luz sobre la zona de descanso vista desde arriba")]
    g_day = "".join(gallery_item(n, a) for n, a in day)
    g_night = "".join(gallery_item(n, a) for n, a in night)
    body = f"""
<section id="idea" data-reveal>
  <h2>{L("La idea", "The idea")}</h2>
  {L("Un espacio inventado que podría estar escondido dentro del Taj Mahal: estanques, braseros, celosías talladas y una zona de descanso. Lo hice en Blender para Modelado y Animación por Computador, trabajando modelado, materiales e iluminación.", "An invented space that could be hidden inside the Taj Mahal: pools, braziers, carved lattices and a lounge area. I made it in Blender for the Computer Modelling & Animation course, covering modelling, materials and lighting.", "p")}
  <div class="gallery">{gallery_item("taj-zona", "Vista de la sala con estanques, pirámides escalonadas y braseros", full_cls="full")}</div>
</section>
<section id="dia" data-reveal>
  <h2>{L("De día", "Daytime")}</h2>
  {L("Luz natural entrando por el techo y rebotando en el mármol y el agua.", "Natural light coming through the ceiling and bouncing off marble and water.", "p")}
  <div class="gallery">{g_day}</div>
</section>
<section id="noche" data-reveal>
  <h2>{L("De noche", "Night")}</h2>
  {L("La misma escena sin luz exterior: solo braseros, velas y el interior del templete. Sirvió para practicar cómo cambia una escena entera con la iluminación.", "The same scene without daylight: just braziers, candles and the temple's interior. Good practice in how lighting alone changes a whole scene.", "p")}
  <div class="gallery">{g_night}</div>
</section>
"""
    cover = f"""<div class="case-cover skel">{img("assets/img/work/taj-dia-pano-1600.webp", "Panorámica de día del interior: estanques, braseros y el templete de madera al fondo", 1600, 667, eager=True, srcset=work("taj-dia-pano"), sizes="(max-width: 1200px) 100vw, 1120px")}</div>"""
    case_page(
        file="interiorismo.html", title="Un interior dentro del Taj Mahal", title_en="An interior inside the Taj Mahal",
        h1=L("Un interior dentro del Taj Mahal", "An interior inside the Taj Mahal"),
        lede=L("Modelado e iluminación de un escenario ficticio, de día y de noche.", "Modelling and lighting a fictional set, by day and by night."),
        facts=[("Año", "Year", "2023"), ("Tipo", "Type", L("Individual · asignatura", "Solo · coursework")), ("Trabajo", "Work", L("Modelado, materiales, luz", "Modelling, materials, lighting")), ("Stack", "Stack", "Blender")],
        cover=cover, toc=[("idea", "La idea", "The idea"), ("dia", "De día", "Daytime"), ("noche", "De noche", "Night")], body=body,
        prev=("scripting.html", L("Lluvia procedural", "Procedural rain")), nxt=("animation.html", "O.V.O."),
        desc_es="Proyecto 3D en Blender de Octavio Gregorio: modelado e iluminación de un interior ficticio dentro del Taj Mahal, con versiones de día y de noche.",
        desc_en="Blender 3D project by Octavio Gregorio: modelling and lighting a fictional interior inside the Taj Mahal, with day and night versions.",
        lightbox_on=True, crumb_parent=ARCH,
    )


def animation():
    renders = [("ovo-selfie", "O.V.O. sujetando la cámara para hacerse una foto, con la Tierra al fondo"),
               ("ovo-epica", "Plano contrapicado de O.V.O. sobre la superficie lunar"),
               ("ovo-frente", "O.V.O. de frente, con sus ojos verdes brillantes"),
               ("ovo-hola", "O.V.O. levantando una pata para saludar"),
               ("ovo-obsrevando", "O.V.O. observando algo fuera de cuadro"),
               ("ovo-pensando", "O.V.O. inclinado, como pensando"),
               ("ovo-saludos", "O.V.O. de pie sobre dos patas, saludando a lo lejos")]
    g = "".join(gallery_item(n, a) for n, a in renders)
    body = f"""
<section id="video" data-reveal>
  <h2>{L("El vídeo", "The video")}</h2>
  {L("O.V.O. es un robot de cuatro patas que modelé, rigueé y animé en Blender. La historia: está en misión cerca de la Tierra, le mandan una cámara para comprobar que todo va bien… y decide usarla para hacerse fotos.", "O.V.O. is a four-legged robot I modelled, rigged and animated in Blender. The story: it's on a mission near Earth, gets sent a camera to check everything's fine… and decides to take selfies with it.", "p")}
  {yt("xsF1OzIbQyA", "O.V.O. — animación en Blender", "O.V.O. — Blender animation")}
</section>
<section id="informe" data-reveal>
  <h2>{L("Informe de misión", "Mission report")}</h2>
  <blockquote>{L("Robot: O.V.O. · Ubicación: espacio exterior, cerca de la Tierra · Estado: buscando otras formas de vida inteligente. Al final del vídeo gira los ojos de una forma extraña. Puede que viera algo detrás de la cámara. Solicitamos una nave de búsqueda a Met-247828.", "Robot: O.V.O. · Location: outer space, near Earth · Status: searching for other intelligent life. At the end of the video it rolls its eyes oddly. It may have seen something behind the camera. Requesting a search ship to Met-247828.", "p")}</blockquote>
</section>
<section id="renders" data-reveal>
  <h2>Renders</h2>
  <div class="gallery">{g}</div>
</section>
"""
    cover = f"""<div class="case-cover skel">{img("assets/img/work/ovo-selfie-1600.webp", "O.V.O., un robot negro con luces verdes, sujetando una cámara con la Tierra de fondo", 1600, 900, eager=True, srcset=work("ovo-selfie"), sizes="(max-width: 1200px) 100vw, 1120px")}</div>"""
    case_page(
        file="animation.html", title="O.V.O., un robot en la Luna", title_en="O.V.O., a robot on the Moon",
        h1=L("O.V.O., un robot en la Luna", "O.V.O., a robot on the Moon"),
        lede=L("Modelado, rigging y animación de un robot cuadrúpedo con un poco de historia detrás.", "Modelling, rigging and animating a four-legged robot, with a bit of a story."),
        facts=[("Año", "Year", "2023"), ("Tipo", "Type", L("Individual · asignatura", "Solo · coursework")), ("Trabajo", "Work", L("Modelado, rigging, animación", "Modelling, rigging, animation")), ("Stack", "Stack", "Blender")],
        cover=cover, toc=[("video", "El vídeo", "The video"), ("informe", "Informe de misión", "Mission report"), ("renders", "Renders", "Renders")], body=body,
        prev=("interiorismo.html", L("Taj Mahal", "Taj Mahal")), nxt=("scripting.html", L("Lluvia procedural", "Procedural rain")),
        desc_es="O.V.O.: robot cuadrúpedo modelado, rigueado y animado en Blender por Octavio Gregorio. Vídeo de la animación y renders.",
        desc_en="O.V.O.: a four-legged robot modelled, rigged and animated in Blender by Octavio Gregorio. Animation video and renders.",
        lightbox_on=True, crumb_parent=ARCH,
    )


def scripting():
    def clip(n, es, en):
        return f"""<figure><div class="clip"><video autoplay loop muted playsinline preload="none" poster="assets/img/work/lluvia-{n}.webp" width="1280" height="720" aria-label="{html.escape(es)}" data-es-aria-label="{html.escape(es)}" data-en-aria-label="{html.escape(en)}"><source src="assets/media/lluvia-{n}.mp4" type="video/mp4"></video></div><figcaption>{L(es, en)}</figcaption></figure>"""

    body = f"""
<section id="script" data-reveal>
  <h2>{L("Qué hace", "What it does")}</h2>
  {L("Un script en Python para Blender que monta una escena de lluvia y deja al usuario ajustarla: cantidad de gotas, movimiento y luz. La idea era no tener que colocar nada a mano.", "A Python script for Blender that builds a rain scene and lets the user tweak it: drop count, motion and lighting. The point was never placing anything by hand.", "p")}
  {clip("0002", "El script generando la lluvia en la escena", "The script generating rain in the scene")}
</section>
<section id="control" data-reveal>
  <h2>{L("Movimiento y luz", "Motion and light")}</h2>
  {clip("0003", "Cambios de movimiento de la lluvia", "Changing how the rain moves")}
  {clip("0004", "Variaciones de iluminación sobre la misma escena", "Lighting variations on the same scene")}
</section>
<section id="descargas" data-reveal>
  <h2>{L("Descargas", "Downloads")}</h2>
  {L("El código, la escena y la memoria del proyecto:", "The code, the scene and the project report:", "p")}
  <p style="display:flex;flex-wrap:wrap;gap:10px">
    <a class="btn btn--sm" href="proyectos/script_blend/Simulador_Lluvia.py" download>{icon("download")}Simulador_Lluvia.py</a>
    <a class="btn btn--sm" href="proyectos/script_blend/Escena.blend" download>{icon("download")}Escena.blend</a>
    <a class="btn btn--sm" href="proyectos/script_blend/Memoria%20MAC.pdf" target="_blank" rel="noopener">{icon("download")}{L("Memoria (PDF)", "Report (PDF)")}</a>
  </p>
</section>
"""
    cover = f"""<div class="case-cover skel">{img("assets/img/work/lluvia-0002.webp", "Fotograma de la escena de lluvia generada por el script en Blender", 1280, 720, eager=True)}</div>"""
    case_page(
        file="scripting.html", title="Lluvia procedural en Blender", title_en="Procedural rain in Blender",
        h1=L("Lluvia procedural en Blender", "Procedural rain in Blender"),
        lede=L("Un script en Python que genera una escena de lluvia editable.", "A Python script that generates an editable rain scene."),
        facts=[("Año", "Year", "2023"), ("Tipo", "Type", L("Individual · asignatura", "Solo · coursework")), ("Trabajo", "Work", L("Scripting, escena", "Scripting, scene")), ("Stack", "Stack", "Python · Blender")],
        cover=cover, toc=[("script", "Qué hace", "What it does"), ("control", "Movimiento y luz", "Motion and light"), ("descargas", "Descargas", "Downloads")], body=body,
        prev=("animation.html", "O.V.O."), nxt=("interiorismo.html", L("Taj Mahal", "Taj Mahal")),
        desc_es="Script en Python para Blender de Octavio Gregorio que genera una escena de lluvia editable: vídeos de demostración, código y escena descargables.",
        desc_en="Python script for Blender by Octavio Gregorio that generates an editable rain scene: demo videos, downloadable code and scene.",
        crumb_parent=ARCH,
    )


# =====================================================================
# Archive
# =====================================================================
# =====================================================================
# TIENDA DE FILAMENTOS (propuesta, sin el nombre de la tienda)
# =====================================================================
def tienda():
    def shot(name, alt_es, alt_en, cap_es, cap_en):
        return fig(f"assets/img/work/{name}-800.webp", 800, 500, alt_es, alt_en, cap_es, cap_en, zoom=f"assets/img/work/{name}-1600.webp")
    body = f"""
<section id="idea" data-reveal>
  <h2>{L("Por qué la hice", "Why I built it")}</h2>
  {L("Compro el filamento en una tienda online pequeña. Sus páginas cargan bien, pero el buscador tarda entre 2,6 y 4 segundos y, si escribes con una errata, no encuentra nada.", "I buy my filament from a small online shop. Its pages load fine, but the search takes 2.6 to 4 seconds and finds nothing if you make a typo.", "p")}
  {L("Quise ver hasta dónde se podía llegar sin cambiarles nada de fondo. Mismo aspecto, mismos productos y mismos precios, pero sin esperas. La hice por mi cuenta y se la presenté al dueño.", "I wanted to see how far it could go without changing anything underneath. Same look, same products and same prices, but no waiting. I built it on my own and showed it to the owner.", "p")}
</section>

<section id="buscador" data-reveal>
  <h2>{L("Un buscador que entiende las erratas", "A search that understands typos")}</h2>
  {L("Busca mientras escribes y enseña la foto, el precio y el stock. Si escribes «sedda plta», entiende «seda plata». Se maneja con el teclado y propone filtros.", "It searches as you type and shows the photo, price and stock. Type “sedda plta” and it understands “seda plata” (silk silver). It works from the keyboard and suggests filters.", "p")}
  {shot("tienda-filamentos-buscador", "Buscador desplegado con «sedda plta»: avisa de que ha corregido la errata y lista cinco filamentos de seda plata con precio, precio por kilo y stock", "Search dropdown for “sedda plta”: it says it corrected the typo and lists five silver silk filaments with price, price per kilo and stock", "Con la errata «sedda plta» encuentra los 5 filamentos de seda plata en 2,1 ms.", "With the typo “sedda plta” it finds the 5 silver silk filaments in 2.1 ms.")}
  {L("En el inicio hay un campo «¿Qué vas a imprimir?». Frases como «PLA gris mate barato para figuras» se convierten en filtros, con reglas o con un modelo de IA que corre en el propio ordenador.", "The home page has a “What are you printing?” box. Phrases like “cheap matte grey PLA for figures” turn into filters, using rules or an AI model that runs on the computer itself.", "p")}
</section>

<section id="velocidad" data-reveal>
  <h2>{L("Medido, no prometido", "Measured, not promised")}</h2>
  {L("Medí las dos webs el 8 de noviembre de 2026. Cambiar de página o filtrar tarda entre 3 y 35 ms, frente a 0,15–0,5 s de la tienda actual con sus páginas en caché. Buscar tarda entre 4 y 15 ms, frente a 2,6–4 s.", "I measured both sites on 8 November 2026. Changing page or filtering takes 3 to 35 ms, against 0.15–0.5 s on the current shop with its pages cached. Searching takes 4 to 15 ms, against 2.6–4 s.", "p")}
  {L("La diferencia está en que el catálogo entero, 794 productos, llega con la página. A partir de ahí no hay que volver a preguntar al servidor.", "The difference is that the whole catalogue, 794 products, arrives with the page. From then on there's no need to ask the server again.", "p")}
</section>

<section id="ficha" data-reveal>
  <h2>{L("Lo que le faltaba a cada producto", "What each product was missing")}</h2>
  {L("Cada producto enseña los demás colores de su gama, y se salta de uno a otro al instante. El precio por kilo aparece en todas las bobinas y se puede ordenar por él. La ficha técnica (temperaturas, diámetro, tolerancia) sale de la descripción y se resume arriba.", "Each product shows the other colours in its range, and you jump between them instantly. Price per kilo appears on every spool and you can sort by it. The spec sheet (temperatures, diameter, tolerance) is pulled from the description and summarised at the top.", "p")}
  {shot("tienda-filamentos-ficha", "Ficha de un PLA mate gris: foto, precio, precio por kilo, los colores de la misma gama y una rejilla con temperaturas, diámetro, tolerancia y velocidad", "Product page for a grey matte PLA: photo, price, price per kilo, the colours in the same range and a grid with temperatures, diameter, tolerance and speed", "La ficha, con los colores de la gama (los agotados, tachados) y los datos clave.", "The product page, with the colours in the range (sold-out ones crossed out) and the key specs.")}
  {L("Los filtros dicen cuántos productos quedan antes de pulsarlos. En el móvil van en un panel desde abajo.", "Filters show how many products are left before you tap them. On mobile they open in a panel from the bottom.", "p")}
  {shot("tienda-filamentos-listado", "Listado filtrado por acabado mate y color gris: tres filamentos, y a la izquierda los filtros de material, acabado y color con su recuento", "Listing filtered by matte finish and grey colour: three filaments, with material, finish and colour filters and their counts on the left", "Mate y gris dejan 3 productos. Cada filtro dice cuántos hay.", "Matte and grey leave 3 products. Every filter shows how many there are.")}
  {fig("assets/img/work/tienda-filamentos-movil.webp", 600, 1298, "La tienda en el móvil: listado de filamentos en stock ordenado por precio por kilo, en dos columnas", "The shop on a phone: in-stock filaments sorted by price per kilo, in two columns", "En el móvil, ordenado por precio por kilo.", "On a phone, sorted by price per kilo.", cls="narrow")}
</section>

<section id="datos" data-reveal>
  <h2>{L("De dónde salen los datos", "Where the data comes from")}</h2>
  {L("Un script en Python descarga el catálogo de la API pública de la tienda, que usa WooCommerce. Son unas doce peticiones, con pausas entre ellas. Después lo ordena por material, acabado, color y marca, y calcula el precio por kilo.", "A Python script downloads the catalogue from the shop's public API (it runs on WooCommerce). It takes about twelve requests, with pauses between them. Then it sorts everything by material, finish, colour and brand, and works out the price per kilo.", "p")}
  {L("Al comparar cada descarga con la anterior sale la sección «Vuelven y bajan», con lo que ha vuelto a tener stock y lo que ha bajado de precio. El carrito funciona, pero el pago no cobra. En la versión real pasaría a la caja de la tienda.", "Comparing each download with the previous one gives the “Back and cheaper” section, with what's back in stock and what's dropped in price. The basket works, but checkout doesn't charge. In the real version it would hand over to the shop's own checkout.", "p")}
</section>

<section id="resultado" data-reveal>
  <h2>{L("Cómo acabó", "How it ended")}</h2>
  {L("Al dueño le gustó el buscador, pero de momento no va a cambiar su web. Por eso la enseño aquí sin el nombre de la tienda.", "The owner liked the search, but isn't changing the site for now. That's why I show it here without the shop's name.", "p")}
  {L("La hice con ayuda de IA, como el resto de mis webs. Yo decidí qué medir y qué cambiar, y medí las dos webs antes de dar ninguna cifra. Sigo usándola para elegir el filamento que compro, porque es más rápida.", "I built it with the help of AI, like the rest of my websites. I decided what to measure and what to change, and I measured both sites before quoting any figure. I still use it to pick the filament I buy, because it's faster.", "p")}
</section>
"""
    cover = f"""<div class="case-cover skel">{img("assets/img/work/tienda-filamentos-portada-1600.webp", "Inicio de la tienda de filamentos rediseñada: cabecera negra, menú con Outlet y «Vuelven y bajan», y el campo «¿Qué vas a imprimir?»", 1600, 800, eager=True, srcset=work("tienda-filamentos-portada"), sizes="(max-width: 1200px) 100vw, 1120px")}</div>"""
    case_page(
        file="tienda-filamentos.html", title="Una tienda de filamentos sin esperas", title_en="A filament shop with no waiting",
        h1=L("Una tienda de filamentos sin esperas", "A filament shop with no waiting"),
        lede=L("Propuesta de rediseño para una tienda online de filamento 3D. Mismo aspecto y mismo catálogo, pero cada página y cada búsqueda responden al momento.", "A redesign proposal for an online 3D-filament shop. Same look and same catalogue, but every page and every search responds straight away."),
        facts=[("Año", "Year", "2026"), ("Tipo", "Type", L("Propuesta propia", "Own proposal")), ("Trabajo", "Work", L("Diseño, front-end y datos", "Design, front-end & data")), ("Stack", "Stack", "HTML · CSS · JavaScript · Python")],
        cover=cover,
        toc=[("idea", "Por qué la hice", "Why I built it"), ("buscador", "El buscador", "The search"), ("velocidad", "La velocidad", "Speed"), ("ficha", "Los productos", "Products"), ("datos", "Los datos", "The data"), ("resultado", "Cómo acabó", "How it ended")],
        body=body,
        prev=("ia.html", L("Cómo trabajo con IA", "How I work with AI")),
        nxt=("tfg-superresolucion.html", L("TFG: superresolución", "Thesis: super-resolution")),
        desc_es="Caso de estudio de Octavio Gregorio: propuesta de rediseño para una tienda online de filamento 3D. Búsqueda en menos de 15 ms que corrige erratas, filtros al instante y precio por kilo.",
        desc_en="Case study by Octavio Gregorio: a redesign proposal for an online 3D-filament shop. Typo-tolerant search in under 15 ms, instant filters and price per kilo.",
        lightbox_on=True,
    )


def archive():
    files = [
        ("doc", "PDF", "CV · Octavio Gregorio", "Currículum actualizado (2026).", "Updated CV (2026).", [("cv_octavio_gregorio.pdf", "Descargar", "Download", True)]),
        ("doc", "PDF", "TFG · Sistema híbrido GPU", "Memoria completa en el repositorio de la UA.", "Full thesis on the University of Alicante repository.", [("https://hdl.handle.net/10045/170538", "Abrir", "Open", False)]),
        ("page", "WEB", "Tower Hero", "Caso de estudio con capturas y gameplay.", "Case study with screenshots and gameplay.", [("tower-hero.html", "Ver", "View", False)]),
        ("page", "WEB", "Castle of Shadows", "Caso de estudio del juego con motor propio.", "Case study of the in-house engine game.", [("castle-of-shadows.html", "Ver", "View", False)]),
        ("page", "WEB", "Taj Mahal · interiorismo", "Renders de día y de noche.", "Day and night renders.", [("interiorismo.html", "Ver", "View", False)]),
        ("page", "WEB", "O.V.O. · animación", "Vídeo y renders del robot.", "Robot video and renders.", [("animation.html", "Ver", "View", False)]),
        ("page", "WEB", "Lluvia procedural", "Vídeos del script en acción.", "Videos of the script in action.", [("scripting.html", "Ver", "View", False)]),
        ("code", "PY", "Simulador_Lluvia.py", "Script de Python que genera la lluvia en Blender.", "Python script that generates the rain in Blender.", [("proyectos/script_blend/Simulador_Lluvia.py", "Descargar", "Download", True)]),
        ("code", "BLEND", "Escena.blend", "Escena de Blender lista para abrir.", "Blender scene ready to open.", [("proyectos/script_blend/Escena.blend", "Descargar", "Download", True)]),
        ("doc", "PDF", "Memoria MAC", "Documento técnico del proyecto de scripting.", "Technical report for the scripting project.", [("proyectos/script_blend/Memoria%20MAC.pdf", "Abrir", "Open", False)]),
        ("media", "MP4", "Demo lluvia · generación", "Clip del script generando la escena.", "Clip of the script building the scene.", [("assets/media/lluvia-0002.mp4", "Ver", "Watch", False)]),
        ("media", "MP4", "Demo lluvia · movimiento", "Ajustes de movimiento.", "Motion tweaks.", [("assets/media/lluvia-0003.mp4", "Ver", "Watch", False)]),
        ("media", "MP4", "Demo lluvia · iluminación", "Variaciones de luz.", "Lighting variations.", [("assets/media/lluvia-0004.mp4", "Ver", "Watch", False)]),
        ("code", "RBXL", "Robot.rbxl", "Archivo del robot para Roblox Studio.", "Robot file for Roblox Studio.", [("proyectos/anim_blend/Robot.rbxl", "Descargar", "Download", True)]),
        ("doc", "TXT", "Video.txt", "Notas del bloque de animación.", "Notes for the animation block.", [("proyectos/anim_blend/Video.txt", "Abrir", "Open", False)]),
        ("code", "ZIP", "Sunegami · WEB.zip", "Proyecto web de Sunegami, comprimido.", "Sunegami web project, zipped.", [("proyectos/WEB.zip", "Descargar", "Download", True)]),
        ("media", "YT", "2Dymiros · gameplay", "Juego de cartas en C++.", "Card game in C++.", [("https://youtu.be/JT4wM71QWTo", "Ver", "Watch", False)]),
        ("media", "YT", "Cortometraje", "Postproducción digital en DaVinci Resolve.", "Post-production in DaVinci Resolve.", [("https://youtu.be/HxZO4kSogeQ", "Ver", "Watch", False)]),
    ]
    rows = []
    for cat, typ, name, des, den, acts in files:
        a_html = ""
        for href, les, len_, dl in acts:
            ext = href.startswith("http")
            attrs = ' download' if dl else (' target="_blank" rel="noopener"' if ext else "")
            a_html += f'<a class="btn btn--sm" href="{href}"{attrs}>{L(les, len_)}{icon("download" if dl else ("ext" if ext else "arrow"), "arrow")}</a>'
        search = f"{name} {des} {den} {typ}".lower()
        rows.append(f'<li data-cat="{cat}" data-search="{html.escape(search)}"><div class="file"><span class="type">{typ}</span><div><b>{name}</b>{L(des, den)}</div><div class="acts">{a_html}</div></div></li>')
    chips = [("all", "Todo", "All"), ("page", "Proyectos", "Projects"), ("doc", "Documentos", "Documents"), ("code", "Código", "Code"), ("media", "Vídeo", "Video")]
    chip_html = "".join(f'<button class="chip" type="button" data-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">{L(e, n)}</button>' for k, e, n in chips)
    out = head(
        path="elements.html",
        title_es="Archivo de proyectos y descargas · Octavio Gregorio",
        title_en="Project archive & downloads · Octavio Gregorio",
        desc_es="Archivo de Octavio Gregorio: CV, memoria del TFG, escenas de Blender, scripts de Python, vídeos y proyectos antiguos, todo descargable.",
        desc_en="Octavio Gregorio's archive: CV, thesis, Blender scenes, Python scripts, videos and older projects, all downloadable.",
        ld_json=ld(PERSON, crumbs_ld([("Inicio", "index.html"), ("Archivo", "elements.html")])),
    )
    out += header("archive")
    out += f"""<main id="main" tabindex="-1">
{breadcrumbs([("Inicio", "Home", "index.html"), ("Archivo", "Archive", "elements.html")])}
<section class="simple wrap" style="padding-top:32px">
  <h1 class="display" data-enter style="--i:1">{L("Todo lo demás", "Everything else")}</h1>
  <p class="lede" data-enter style="--i:2">{L("Ficheros, entregas y proyectos antiguos en un solo sitio. Busca o filtra por tipo.", "Files, coursework and older projects in one place. Search or filter by type.")}</p>
  <div data-enter style="--i:3;margin-top:40px">
    <div class="toolbar" role="search">
      <label class="sr-only" for="q">{L("Buscar en el archivo", "Search the archive")}</label>
      <input id="q" type="search" placeholder="Buscar por nombre o tipo…" data-es-placeholder="Buscar por nombre o tipo…" data-en-placeholder="Search by name or type…" autocomplete="off">
      <div class="chips" aria-label="Filtrar" data-es-aria-label="Filtrar" data-en-aria-label="Filter">{chip_html}</div>
    </div>
    <p class="sr-only" id="count" aria-live="polite"></p>
    <ul class="files" id="files">
{chr(10).join(rows)}
    </ul>
    <p class="empty-state" id="empty" hidden>{L("Nada con ese nombre. Prueba otra palabra.", "Nothing by that name. Try another word.")}</p>
  </div>
</section>
</main>
<script>
(() => {{
  const q = document.getElementById('q'), items = [...document.querySelectorAll('#files li')], chips = [...document.querySelectorAll('.chip')], empty = document.getElementById('empty'), count = document.getElementById('count');
  let cat = 'all';
  const run = () => {{
    const term = q.value.trim().toLowerCase();
    let n = 0;
    items.forEach(li => {{ const ok = (cat === 'all' || li.dataset.cat === cat) && (!term || li.dataset.search.includes(term)); li.hidden = !ok; if (ok) n++; }});
    empty.hidden = n > 0;
    const lg = document.documentElement.lang; count.textContent = lg === 'en' ? n + ' files' : lg === 'zh-Hans' ? n + ' 个文件' : n + ' archivos';
  }};
  q.addEventListener('input', run);
  chips.forEach(c => c.addEventListener('click', () => {{ cat = c.dataset.filter; chips.forEach(x => x.setAttribute('aria-pressed', String(x === c))); run(); }}));
}})();
</script>
"""
    out += footer()
    write("elements.html", out)


# =====================================================================
# Thanks, privacy, 404
# =====================================================================
def privacidad():
    es = f"""<div lang="es">
  <p><strong>Última actualización:</strong> 23 de septiembre de 2026.</p>
  <h2>Quién es el responsable</h2>
  <p>Octavio Gregorio Guerrero, Elda (Alicante, España). Contacto: <a class="link" href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  <h2>Qué datos recojo</h2>
  <p>Ninguno. Esta web no tiene formulario, ni analítica, ni publicidad, ni cookies. Si me escribes por email o WhatsApp, uso tu mensaje solo para responderte y lo borro si me lo pides.</p>
  <h2>Servicios de terceros</h2>
  <ul>
    <li><strong>GitHub Pages</strong> (GitHub Inc.) aloja la web y puede registrar tu IP en sus logs técnicos.</li>
    <li><strong>Google Fonts</strong> sirve las tipografías.</li>
    <li><strong>YouTube</strong> (modo sin cookies) solo se carga si pulsas en un vídeo.</li>
  </ul>
  <h2>Almacenamiento local</h2>
  <p>El navegador guarda <code>theme</code> y <code>lang</code> en almacenamiento local para recordar el modo claro/oscuro y el idioma. Es técnico, no identifica a nadie y no sale de tu dispositivo.</p>
  <h2>Tus derechos</h2>
  <p>Puedes pedir acceso, rectificación o supresión de cualquier dato que me hayas enviado escribiendo a <a class="link" href="mailto:{EMAIL}">{EMAIL}</a>. También puedes reclamar ante la <a class="link" href="https://www.aepd.es" target="_blank" rel="noopener">Agencia Española de Protección de Datos</a>.</p>
</div>"""
    en = f"""<div lang="en">
  <p><strong>Last updated:</strong> 23 September 2026.</p>
  <h2>Who is responsible</h2>
  <p>Octavio Gregorio Guerrero, Elda (Alicante, Spain). Contact: <a class="link" href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  <h2>What I collect</h2>
  <p>Nothing. This site has no form, no analytics, no ads and no cookies. If you email or WhatsApp me, I use your message only to reply and delete it if you ask.</p>
  <h2>Third-party services</h2>
  <ul>
    <li><strong>GitHub Pages</strong> (GitHub Inc.) hosts the site and may log your IP technically.</li>
    <li><strong>Google Fonts</strong> serves the typefaces.</li>
    <li><strong>YouTube</strong> (privacy-enhanced mode) loads only if you click a video.</li>
  </ul>
  <h2>Local storage</h2>
  <p>Your browser stores <code>theme</code> and <code>lang</code> in local storage to remember light/dark mode and language. It's technical, identifies no one and never leaves your device.</p>
  <h2>Your rights</h2>
  <p>You can ask for access, correction or deletion of anything you've sent me by emailing <a class="link" href="mailto:{EMAIL}">{EMAIL}</a>. You can also complain to the Spanish data protection authority, the <a class="link" href="https://www.aepd.es" target="_blank" rel="noopener">AEPD</a>.</p>
</div>"""
    zhb = f"""<div lang="zh-Hans">
  <p><strong>最后更新：</strong>2026 年 9 月 23 日。</p>
  <h2>负责人</h2>
  <p>Octavio Gregorio Guerrero，西班牙阿利坎特省埃尔达（Elda）。联系方式：<a class="link" href="mailto:{EMAIL}">{EMAIL}</a>。</p>
  <h2>我收集哪些数据</h2>
  <p>完全不收集。本网站没有表单、没有分析工具、没有广告，也没有 Cookie。如果你通过电子邮件或 WhatsApp 联系我，我只会用你的消息来回复你；只要你提出要求，我就会删除它。</p>
  <h2>第三方服务</h2>
  <ul>
    <li><strong>GitHub Pages</strong>（GitHub Inc.）托管本网站，可能在技术日志中记录你的 IP。</li>
    <li><strong>Google Fonts</strong> 提供网站字体。</li>
    <li><strong>YouTube</strong>（隐私强化模式）只会在你点击视频时加载。</li>
  </ul>
  <h2>本机保存</h2>
  <p>浏览器会在本机保存 <code>theme</code> 与 <code>lang</code>，用来记住浅色／深色模式与语言。这是技术性数据，无法识别任何人，也不会离开你的设备。</p>
  <h2>你的权利</h2>
  <p>你可以写信到 <a class="link" href="mailto:{EMAIL}">{EMAIL}</a>，要求查阅、更正或删除你寄给我的任何数据。你也可以向西班牙数据保护局 <a class="link" href="https://www.aepd.es" target="_blank" rel="noopener">AEPD</a> 提出申诉。</p>
</div>"""
    out = head(
        path="privacidad.html",
        title_es="Política de privacidad · Octavio Gregorio",
        title_en="Privacy policy · Octavio Gregorio",
        desc_es="Política de privacidad del portfolio de Octavio Gregorio: sin formulario, sin analítica y sin cookies.",
        desc_en="Privacy policy for Octavio Gregorio's portfolio: no form, no analytics, no cookies.",
        ld_json=ld(crumbs_ld([("Inicio", "index.html"), ("Privacidad", "privacidad.html")])),
    )
    out += header()
    out += f"""<main id="main" tabindex="-1">
{breadcrumbs([("Inicio", "Home", "index.html"), ("Privacidad", "Privacy", "privacidad.html")])}
<section class="simple wrap" style="padding-top:32px">
  <h1 class="display">{L("Privacidad", "Privacy")}</h1>
  <p class="lede">{L("Versión corta: esta web no recoge datos.", "Short version: this site collects no data.")}</p>
  <div class="prose legal" style="margin-top:40px">
{es}
{en}
{zhb}
  </div>
</section>
</main>
"""
    out += footer(mobile_cta=False)
    write("privacidad.html", out)


def notfound():
    out = head(
        path="404.html",
        title_es="Página no encontrada (404) · Octavio Gregorio",
        title_en="Page not found (404) · Octavio Gregorio",
        desc_es="Esta página no existe. Vuelve al portfolio de Octavio Gregorio.",
        desc_en="This page doesn't exist. Head back to Octavio Gregorio's portfolio.",
        robots="noindex,follow",
        base="/octaviogg.github.io/",
    )
    out += header()
    out += f"""<main id="main" tabindex="-1">
<section class="simple wrap">
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:48px;align-items:center">
    <div>
      <h1 class="display" data-enter style="--i:1">{L("Esta sala del castillo no existe.", "This room of the castle doesn't exist.")}</h1>
      <p class="lede" data-enter style="--i:2">{L("Puede que el enlace esté roto o que la página se haya movido con el rediseño. Estos caminos sí llevan a algún sitio:", "The link may be broken or the page moved during the redesign. These paths do lead somewhere:")}</p>
      <div class="actions" data-enter style="--i:3">
        <a class="btn btn--primary" href="index.html">{L("Ir al inicio", "Go home")}</a>
        <a class="btn" href="index.html#trabajo">{L("Ver proyectos", "See work")}</a>
        <a class="btn" href="index.html#contacto">{L("Contactar", "Contact")}</a>
      </div>
    </div>
    <div class="gb-screen" data-enter style="--i:2" aria-hidden="true">
      <div><b>GAME OVER</b><p style="margin-top:14px">404 · ROOM NOT FOUND</p><p style="margin-top:22px"><span class="blink">&#9654;&#xFE0E;</span> CONTINUE?</p></div>
    </div>
  </div>
</section>
</main>
"""
    out += footer(mobile_cta=False)
    write("404.html", out)


if __name__ == "__main__":
    index(); ia(); tfg(); castle(); tower(); tienda(); interiorismo(); animation(); scripting(); archive(); privacidad(); notfound()
    if ZH_MISSING:
        miss = os.path.join(os.path.dirname(ZH_PATH), "zh_missing.json")
        json.dump(ZH_MISSING, open(miss, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"[zh] {len(ZH_MISSING)} strings without Simplified Chinese (English used) -> {miss}")
