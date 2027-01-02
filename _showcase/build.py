#!/usr/bin/env python3
"""Builds the site's home page (index.html): a showcase of every Atria.Eponym app.

The list lives in _showcase/apps.json (Jekyll does not publish folders starting with "_").
Each app has a name, an icon, a tagline and feature chips in French and English, and one row per
platform (Android, iPhone, Mac/PC) with its channel (Google Play, App Store, direct download, Microsoft Store) and a
real status (live / soon). When an app is published or changes status, edit apps.json, run this
script from the repository root, commit and push.

One page per language: English at the root (also the default for search engines), the 27 others in
/<lang>/. Texts in French and English live here and in apps.json; the other languages in
_showcase/i18n/<lang>.json (interface and feature chips) and _showcase/i18n/_store_taglines.json (the
short description of the app's own store listing, when it exists in that language). The script also
writes sitemap.xml, robots.txt and llms.txt, and completes the app pages for search engines (seo.py).

    python3 _showcase/build.py              # writes index.html, <lang>/index.html, sitemap.xml, robots.txt
    python3 _showcase/build.py --standalone out.html [lang]   # one page with icons inlined (mockups)
"""
import base64
import hashlib
import html
import math
from urllib.parse import quote
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://atriaeponym.com"  # canonical address; atriaeponym.github.io serves the same files
# Site language code: (native name, BCP 47 tag for hreflang and Open Graph, right-to-left)
LANGS = {
    "en": ("English", "en", False), "fr": ("Français", "fr", False), "de": ("Deutsch", "de", False),
    "es": ("Español", "es", False), "it": ("Italiano", "it", False), "pt": ("Português", "pt-PT", False),
    "pt-br": ("Português (Brasil)", "pt-BR", False), "nl": ("Nederlands", "nl", False),
    "sv": ("Svenska", "sv", False), "nb": ("Norsk bokmål", "nb", False), "fi": ("Suomi", "fi", False),
    "pl": ("Polski", "pl", False), "ru": ("Русский", "ru", False), "uk": ("Українська", "uk", False),
    "el": ("Ελληνικά", "el", False), "tr": ("Türkçe", "tr", False), "ar": ("العربية", "ar", True),
    "fa": ("فارسی", "fa", True), "he": ("עברית", "he", True), "ur": ("اردو", "ur", True),
    "hi": ("हिन्दी", "hi", False), "bn": ("বাংলা", "bn", False), "th": ("ไทย", "th", False),
    "vi": ("Tiếng Việt", "vi", False), "id": ("Bahasa Indonesia", "id", False), "ja": ("日本語", "ja", False),
    "ko": ("한국어", "ko", False), "zh": ("简体中文", "zh-Hans", False),
}
# schema.org category of each app, for search engines
CATEGORY = {"familypocket": "FinanceApplication", "speedgps": "TravelApplication", "maclive": "UtilitiesApplication",
            "dicteednb": "EducationalApplication", "parfumpocket": "ShoppingApplication",
            "stockcockpit": "FinanceApplication", "soundcatch": "MultimediaApplication",
            "diapo": "MultimediaApplication", "phototheque": "MultimediaApplication", "impostorshield": "SecurityApplication",
            "assistantretraite": "FinanceApplication", "squashcall": "SportsApplication", "carburant": "TravelApplication", "fxy": "EducationalApplication",
            "yaplusdlait": "LifestyleApplication", "pronogoooal": "SportsApplication",
            "qrcheck": "UtilitiesApplication", "pharmaciemaison": "HomeApplication", "remboursements-mutuelle": "FinanceApplication",
            "papiers": "ProductivityApplication", "electricite": "UtilitiesApplication",
            "feries-vacances": "LifestyleApplication", "monprochaintel": "ShoppingApplication",
            "mesabonnements": "FinanceApplication", "mesbus": "TravelApplication", "garde-alternee": "LifestyleApplication", "assistantpageemploi": "FinanceApplication"}
PLATFORMS = ("android", "iphone", "mac")
# Flag shown for each site language in the languages tile (official flag-icons 7.2.3 SVGs, MIT, in icons/flags/)
FLAG = {"en": "gb", "fr": "fr", "de": "de", "es": "es", "it": "it", "pt": "pt", "pt-br": "br", "nl": "nl", "sv": "se",
        "nb": "no", "fi": "fi", "pl": "pl", "ru": "ru", "uk": "ua", "el": "gr", "tr": "tr", "ar": "sa", "fa": "ir",
        "he": "il", "ur": "pk", "hi": "in", "bn": "bd", "th": "th", "vi": "vn", "id": "id", "ja": "jp", "ko": "kr", "zh": "cn"}

TEXT = {
    "fr": {
        "kicker": "Éditeur d'applications",
        "lead": "Des applications simples et soignées pour Android, iPhone, Mac et PC. Sans publicité, sans compte obligatoire.",
        "apps": "applications", "platforms_n": "plateformes", "languages": "langues", "upto": "jusqu’à ", "ads": "publicité",
        "all": "Toutes",
        "android": "Android", "iphone": "iPhone", "mac": "Mac/PC",
        "play": "Google Play", "appstore": "App Store", "direct": "Téléchargement direct", "msstore": "Microsoft Store (Windows)",
        "live": "Disponible", "soon": "Bientôt",
        "more_features": "et plus…",
        "more": "En savoir plus", "privacy": "Confidentialité",
        "example": "Vidéo avec des données d'exemple",
        "publisher": "Atria.Eponym, développeur individuel établi en France",
        "title": "Applications pour Android, iPhone, Mac et PC", "developed_by": "Développé par", "language": "Langue",
        "visits": "visites", "visits_note": "comptage anonyme, sans cookie",
        "custom_title": "Besoin d’une appli sur mesure ?", "custom_text": "Vous avez un besoin précis ? Décrivez votre projet : chaque demande est étudiée et reçoit une réponse personnalisée.", "custom_btn": "Demander une prestation", "custom_subject": "Demande d'application sur mesure", "custom_body": "Votre projet :\n\nAppareils visés (Android, iPhone, Mac, PC) :\n\nDélai souhaité :\n",
    },
    "en": {
        "kicker": "App publisher",
        "lead": "Simple, carefully made apps for Android, iPhone, Mac and PC. No ads, no mandatory account.",
        "apps": "apps", "platforms_n": "platforms", "languages": "languages", "upto": "up to ", "ads": "ads",
        "all": "All",
        "android": "Android", "iphone": "iPhone", "mac": "Mac/PC",
        "play": "Google Play", "appstore": "App Store", "direct": "Direct download", "msstore": "Microsoft Store (Windows)",
        "live": "Available", "soon": "Coming soon",
        "more_features": "and more…",
        "more": "Learn more", "privacy": "Privacy",
        "example": "Video with example data",
        "publisher": "Atria.Eponym, individual developer based in France",
        "title": "Apps for Android, iPhone, Mac and PC", "developed_by": "Developed by", "language": "Language",
        "visits": "visits", "visits_note": "anonymous count, no cookies",
        "custom_title": "Need a custom-made app?", "custom_text": "Have a specific need? Describe your project: every request is studied and receives a personal reply.", "custom_btn": "Request a custom app", "custom_subject": "Custom app request", "custom_body": "Your project:\n\nTarget devices (Android, iPhone, Mac, PC):\n\nDesired timeframe:\n",
    },
}

# Generic line icons (no brand logos).
ICON = {
    "android": '<svg viewBox="0 0 24 24"><rect x="6" y="2.5" width="12" height="19" rx="2.5"/><path d="M10.5 18.5h3"/></svg>',
    "iphone": '<svg viewBox="0 0 24 24"><rect x="6.5" y="2.5" width="11" height="19" rx="3"/><path d="M10.5 4.8h3"/></svg>',
    "mac": '<svg viewBox="0 0 24 24"><rect x="4" y="4.5" width="16" height="11" rx="1.6"/><path d="M2 19.5h20"/></svg>',
    # brand marks (Simple Icons, CC0; Windows drawn as its four panes), filled, in each brand's colour
    "logo_android": '<svg class="logo" viewBox="0 0 24 24" style="fill:#3DDC84"><path d="M18.4395 5.5586c-.675 1.1664-1.352 2.3318-2.0274 3.498-.0366-.0155-.0742-.0286-.1113-.043-1.8249-.6957-3.484-.8-4.42-.787-1.8551.0185-3.3544.4643-4.2597.8203-.084-.1494-1.7526-3.021-2.0215-3.4864a1.1451 1.1451 0 0 0-.1406-.1914c-.3312-.364-.9054-.4859-1.379-.203-.475.282-.7136.9361-.3886 1.5019 1.9466 3.3696-.0966-.2158 1.9473 3.3593.0172.031-.4946.2642-1.3926 1.0177C2.8987 12.176.452 14.772 0 18.9902h24c-.119-1.1108-.3686-2.099-.7461-3.0683-.7438-1.9118-1.8435-3.2928-2.7402-4.1836a12.1048 12.1048 0 0 0-2.1309-1.6875c.6594-1.122 1.312-2.2559 1.9649-3.3848.2077-.3615.1886-.7956-.0079-1.1191a1.1001 1.1001 0 0 0-.8515-.5332c-.5225-.0536-.9392.3128-1.0488.5449zm-.0391 8.461c.3944.5926.324 1.3306-.1563 1.6503-.4799.3197-1.188.0985-1.582-.4941-.3944-.5927-.324-1.3307.1563-1.6504.4727-.315 1.1812-.1086 1.582.4941zM7.207 13.5273c.4803.3197.5506 1.0577.1563 1.6504-.394.5926-1.1038.8138-1.584.4941-.48-.3197-.5503-1.0577-.1563-1.6504.4008-.6021 1.1087-.8106 1.584-.4941z"/></svg>',
    "logo_apple": '<svg class="logo" viewBox="0 0 24 24" style="fill:#EEF1F7"><path d="M12.152 6.896c-.948 0-2.415-1.078-3.96-1.04-2.04.027-3.91 1.183-4.961 3.014-2.117 3.675-.546 9.103 1.519 12.09 1.013 1.454 2.208 3.09 3.792 3.039 1.52-.065 2.09-.987 3.935-.987 1.831 0 2.35.987 3.96.948 1.637-.026 2.676-1.48 3.676-2.948 1.156-1.688 1.636-3.325 1.662-3.415-.039-.013-3.182-1.221-3.22-4.857-.026-3.04 2.48-4.494 2.597-4.559-1.429-2.09-3.623-2.324-4.39-2.376-2-.156-3.675 1.09-4.61 1.09zM15.53 3.83c.843-1.012 1.4-2.427 1.245-3.83-1.207.052-2.662.805-3.532 1.818-.78.896-1.454 2.338-1.273 3.714 1.338.104 2.715-.688 3.559-1.701"/></svg>',
    "logo_windows": '<svg class="logo" viewBox="0 0 24 24"><path style="fill:#F25022" d="M2 2h9.5v9.5H2z"/><path style="fill:#7FBA00" d="M12.5 2H22v9.5h-9.5z"/><path style="fill:#00A4EF" d="M2 12.5h9.5V22H2z"/><path style="fill:#FFB900" d="M12.5 12.5H22V22h-9.5z"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24"><path d="M9 6l6 6-6 6"/></svg>',
    "check": '<svg viewBox="0 0 24 24"><path d="M5 12l5 5L20 7"/></svg>',
    "globe": '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/></svg>',
    "clock": '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><path d="M12 8v4l3 2"/></svg>',
}

CSS = """
:root{color-scheme:dark;--bg:#070B12;--card:rgba(17,24,35,.72);--soft:rgba(255,255,255,.06);--ink:#EEF1F7;--dim:#93A0B5;--line:rgba(255,255,255,.09);--tile:rgba(245,166,35,.28);--accent:#F5A623;--accent2:#FFCF6E;--ok:#4CC38A;--okbg:rgba(76,195,138,.13);--soon:#A3ADBE;--soonbg:rgba(163,173,190,.12)}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;background:var(--bg);overflow-x:clip}
body{margin:0;color:var(--ink);font:400 16px/1.55 -apple-system,"Segoe UI",Roboto,system-ui,sans-serif;-webkit-font-smoothing:antialiased;min-height:100vh;position:relative;overflow-x:clip;
background:radial-gradient(900px 520px at 78% -6%,rgba(245,166,35,.22),transparent 62%),radial-gradient(700px 480px at -8% 18%,rgba(64,120,255,.13),transparent 60%),radial-gradient(800px 600px at 50% 110%,rgba(245,120,35,.10),transparent 60%),var(--bg)}
body:before{content:"";position:fixed;inset:0;pointer-events:none;opacity:.55;background-image:radial-gradient(1px 1px at 12% 22%,#fff8,transparent),radial-gradient(1px 1px at 32% 8%,#fff6,transparent),radial-gradient(1.5px 1.5px at 66% 30%,#ffd59a99,transparent),radial-gradient(1px 1px at 84% 62%,#fff6,transparent),radial-gradient(1px 1px at 22% 78%,#fff5,transparent),radial-gradient(1.5px 1.5px at 48% 52%,#fff4,transparent),radial-gradient(1px 1px at 92% 14%,#fff7,transparent),radial-gradient(1px 1px at 6% 52%,#fff5,transparent),radial-gradient(1px 1px at 58% 88%,#ffd59a88,transparent)}
svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round;flex:none}
.w{position:relative;max-width:1080px;margin:0 auto;padding:24px 16px 40px}
.top{position:relative;z-index:20}.sky-top{display:none}.top>.bar{position:relative;z-index:1}@media (min-width:861px){.sky-top{display:block}}@media (min-width:861px){.top{position:sticky;top:0;margin:-24px -16px 30px;padding:12px 16px 10px;background:#070B12;box-shadow:0 0 0 100vmax #070B12,0 10px 24px -12px rgba(0,0,0,.8);clip-path:inset(0 -100vmax -30px);border-bottom:1px solid var(--line)}.app,[id]{scroll-margin-top:300px}}
.bar{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:12px}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:15px;line-height:1;letter-spacing:.02em}
.brand img{width:30px;height:30px;border-radius:50%;object-fit:cover;box-shadow:0 0 0 1.5px var(--accent),0 0 14px rgba(245,166,35,.5)}
.brand .nm span{color:var(--accent)}
.langbox{display:flex;align-items:center;gap:10px}
.langhint{color:#9AA0AA;opacity:.5;font-size:13px;font-weight:500}
.lang{position:relative}
.lang summary{list-style:none;display:flex;align-items:center;gap:7px;font-weight:650;font-size:13px;line-height:1;color:#1A1206;background:var(--accent);border-radius:999px;padding:8px 12px;cursor:pointer}
.lang summary::-webkit-details-marker{display:none}
.lang summary svg{width:15px;height:15px}
.lang ul{position:absolute;z-index:5;inset-inline-end:0;top:calc(100% + 8px);margin:0;padding:6px;list-style:none;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:2px;width:min(460px,calc(100vw - 32px));background:#111823;border:1px solid var(--tile);border-radius:14px;box-shadow:0 18px 50px rgba(0,0,0,.6)}
.lang a{display:block;padding:8px 10px;border-radius:8px;color:var(--ink);text-decoration:none;font-size:14px}
.lang a:hover{background:var(--soft)}
.lang a[aria-current]{color:var(--accent);font-weight:650}
.lang a small{color:var(--dim);font-size:12px;font-weight:400;margin-inline-start:6px}
.hero{position:relative;display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:24px;align-items:center;margin-bottom:0}
.hero>div{position:relative;z-index:1}
.orbit{position:absolute;right:-60px;top:-70px;width:520px;height:520px;pointer-events:none;overflow:visible}
[dir="rtl"] .orbit{right:auto;left:-60px;transform:scaleX(-1)}
.orbit path{fill:none;stroke:url(#og);stroke-width:1;opacity:.55}

.orbit circle{fill:var(--accent2)}.orbit .glow{filter:drop-shadow(0 0 6px #F5A623) drop-shadow(0 0 14px rgba(245,166,35,.7))}
.sky{position:fixed;inset:0;pointer-events:none;overflow:hidden;z-index:0}
.sky i{position:absolute;width:2px;height:2px;border-radius:50%;background:#fff;box-shadow:0 0 6px #fff;animation:twinkle 4s ease-in-out infinite}
@keyframes twinkle{0%,100%{opacity:.15}50%{opacity:.95}}
.sky b{position:absolute;top:var(--y);left:var(--x);width:140px;height:1.5px;border-radius:2px;background:linear-gradient(90deg,rgba(255,215,140,0),#FFE3A8);transform:rotate(-24deg);opacity:0;animation:shoot var(--t) linear infinite;animation-delay:var(--d)}
@keyframes shoot{0%{opacity:0;translate:0 0}2%{opacity:1}9%{opacity:0;translate:-420px 190px}100%{opacity:0;translate:-420px 190px}}
.w{z-index:1}
.kicker{color:var(--accent);font-weight:650;font-size:12px;line-height:1;letter-spacing:.2em;text-transform:uppercase;margin:0 0 8px}
h1{font-weight:800;font-size:clamp(34px,6vw,52px);line-height:1;margin:0 0 10px;letter-spacing:-.03em;background:linear-gradient(100deg,#FFE3A8 0%,#F5A623 45%,#E2721B 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 4px 24px rgba(245,166,35,.25))}
.lead{color:var(--dim);margin:0;max-width:560px;font-size:16.5px;line-height:1.45}
.cloud{position:relative;height:220px;--k:.78}
.cloud .tile{position:absolute;left:50%;top:50%;z-index:50;width:calc(var(--s) * var(--k, 1));height:calc(var(--s) * var(--k, 1));transform:translate(-50%,-50%);filter:drop-shadow(0 0 6px rgba(245,166,35,.45))}
.cloud .tile canvas{display:block;width:100%;height:100%}.cloud .tile{pointer-events:none}.cloud a img{cursor:pointer;transition:box-shadow .2s}.cloud a:hover img,.cloud a:focus-visible img{box-shadow:0 12px 34px rgba(0,0,0,.55),0 0 0 2px var(--accent),0 0 34px rgba(245,166,35,.55)}html{scroll-behavior:smooth}.app:target{border-color:var(--accent);box-shadow:0 0 0 2px var(--accent),0 0 40px rgba(245,166,35,.25)}
.cloud .pop{position:absolute;z-index:300;transform:translate(calc(-50% + var(--dx,0px)),calc(-100% - 34px));display:flex;align-items:center;gap:9px;padding:7px 11px;border-radius:12px;background:rgba(17,24,35,.97);border:1px solid var(--line);box-shadow:0 10px 30px rgba(0,0,0,.6);color:var(--ink);font-size:13px;font-weight:650;line-height:1.2;white-space:nowrap;opacity:0;visibility:hidden;pointer-events:none;transition:opacity .15s}
.cloud a.open .pop{opacity:1;visibility:visible}
.cloud .pop .lg{display:inline-flex;align-items:center;gap:6px}.cloud .pop .lg svg{width:16px;height:16px;stroke:none}.cloud .pop .lg .soon{opacity:.3;filter:grayscale(1)}
.cloud img{position:absolute;width:calc(var(--s) * var(--k, 1));height:calc(var(--s) * var(--k, 1));border-radius:22%;box-shadow:0 12px 34px rgba(0,0,0,.55),0 0 0 1px rgba(255,255,255,.08),0 0 30px rgba(245,166,35,.18);transform:translate(-50%,-50%) scale(var(--z,1)) rotate(var(--r));opacity:var(--o,1);will-change:left,top,transform}
.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:0 0 30px}
.stat{background:var(--card);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border:1px solid var(--line);border-radius:16px;padding:16px 18px;position:relative;overflow:hidden}
.stat:after{content:"";position:absolute;left:0;right:0;top:0;height:1px;background:linear-gradient(90deg,transparent,rgba(245,166,35,.7),transparent)}
.stat b{display:block;font-weight:800;font-size:28px;line-height:1.1;letter-spacing:-.01em;color:var(--accent2)}
.stat b small{font-size:15px;font-weight:600;color:var(--dim)}
.stat span{color:var(--dim);font-size:13px}.custom-pill{display:inline-flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:10px;padding:8px 14px;border-radius:999px;border:1px solid var(--tile);background:rgba(245,166,35,.08);color:var(--dim);font-size:14px;text-decoration:none;transition:border-color .2s,color .2s}.custom-pill{font:inherit;cursor:pointer}.custom-pill b{color:var(--accent2);font-weight:700}.custom-dlg{width:min(520px,calc(100vw - 32px));border:1px solid var(--tile);border-radius:20px;background:#111823;color:var(--ink);padding:22px}.custom-dlg::backdrop{background:rgba(3,6,10,.7);backdrop-filter:blur(3px)}.custom-dlg form{display:grid;gap:12px;position:relative}.custom-dlg label{display:grid;gap:5px;font-size:13px;color:var(--dim)}.custom-dlg input,.custom-dlg textarea{font:inherit;font-size:15px;color:var(--ink);background:rgba(255,255,255,.05);border:1px solid var(--line);border-radius:10px;padding:10px 12px}.custom-dlg textarea{resize:vertical}.custom-dlg .hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}.custom-dlg .x{position:absolute;top:-10px;inset-inline-end:-8px;background:none;border:0;color:var(--dim);font-size:24px;cursor:pointer}.custom-dlg .note{margin:0;font-size:12px;color:var(--dim)}.custom-send{justify-self:start;font:inherit;font-weight:700;cursor:pointer;padding:10px 20px;border:0;border-radius:999px;background:var(--accent);color:#1A1205}.custom-send[disabled]{opacity:.5}.custom-dlg .msg{margin:0;font-size:14px}.custom-dlg .ok{color:var(--ok)}.custom-dlg .ko{color:#FF8A80}.custom-pill:hover{border-color:var(--accent);color:var(--ink)}.stat.langs{display:flex;align-items:center;justify-content:space-between;gap:10px}.stat.langs b{white-space:nowrap}.flags{display:grid;grid-template-columns:repeat(7,15px);gap:2px;flex:none}.flags a{display:block;line-height:0;animation:flagdrift var(--fd) ease-in-out var(--fl) infinite alternate}.flags a.gust img{animation:flutter .9s ease-in-out var(--gd) both}@keyframes flutter{0%{transform:none}15%{transform:rotate(calc(var(--fr) * 4)) skewX(9deg) scaleY(.8) translateY(1px)}35%{transform:rotate(calc(var(--fr) * -3.5)) skewX(-8deg) scaleY(1.08) translateY(-2px)}55%{transform:rotate(calc(var(--fr) * 1.6)) skewX(3deg) scaleY(.94)}75%{transform:rotate(calc(var(--fr) * -.8)) skewX(-1deg)}100%{transform:none}}@keyframes flagdrift{0%{transform:translate(0,0) rotate(0)}50%{transform:translate(var(--fx),var(--fy)) rotate(var(--fr))}100%{transform:translate(calc(var(--fy) * -1),var(--fx)) rotate(calc(var(--fr) * -.6))}}.flags img{width:15px;height:11.25px;border-radius:2px;box-shadow:0 0 0 1px rgba(255,255,255,.12);opacity:.85;transition:transform .15s,opacity .15s}.flags a:hover img,.flags a:focus-visible img{opacity:1;transform:scale(1.35)}@media (max-width:860px){.stat.langs{flex-direction:column;align-items:flex-start}}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}
.filters button{display:inline-flex;align-items:center;gap:7px;font-weight:600;font-size:14px;line-height:1;color:var(--dim);background:var(--soft);border:1px solid var(--line);border-radius:999px;padding:9px 14px;cursor:pointer;transition:all .15s}
.filters button:hover{color:var(--ink);border-color:var(--tile)}
.filters button[aria-pressed="true"]{color:#1A1206;background:linear-gradient(135deg,#FFCF6E,#F5A623);border-color:transparent;box-shadow:0 4px 18px rgba(245,166,35,.35)}
.filters em{font-style:normal;opacity:.7;font-size:12px}
.grid{display:grid;gap:18px}@media (min-width:861px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.grid .app{padding:18px}.grid .app.has-media{grid-template-columns:minmax(0,1fr) 170px;gap:16px;align-items:start}.grid .media{width:170px}.grid .row{gap:8px;padding:8px 10px}.grid .row .pf b{font-size:14px}.grid .row .pf{min-width:0}.grid .row .pf small{font-size:12px;hyphens:auto;-webkit-hyphens:auto;overflow-wrap:anywhere}.grid .sb{height:32px}}
.app.has-media{display:grid;grid-template-columns:minmax(0,1fr) 230px;gap:18px 28px;align-items:start;align-content:start}
.app>.head{grid-column:1/-1;margin:0}.body{display:flex;flex-direction:column;min-width:0}
.media{justify-self:center;width:230px}
.phone{position:relative;border-radius:34px;padding:7px;background:linear-gradient(160deg,#2a3242,#0d1118);box-shadow:0 22px 50px rgba(0,0,0,.6),0 0 40px rgba(245,166,35,.12),inset 0 0 0 1px rgba(255,255,255,.1)}
.grid .app.wide{grid-template-columns:minmax(0,1fr)}.grid .app.wide .media{order:0;width:100%;max-width:520px;grid-row:2}.app.wide .phone{border-radius:16px;padding:6px}.app.wide .phone video{aspect-ratio:16/10;border-radius:11px}.phone video{display:block;width:100%;aspect-ratio:540/1174;border-radius:28px;background:#0d1118;object-fit:cover}
.example{display:block;text-align:center;color:var(--dim);font-size:12px;margin-top:8px}
.app{position:relative;display:flex;flex-direction:column;background:linear-gradient(160deg,rgba(26,34,48,.85),rgba(12,17,26,.85));backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border:1px solid var(--tile);border-radius:22px;padding:22px;overflow:hidden;transition:transform .2s,box-shadow .2s,border-color .2s}
.app:before{content:"";position:absolute;width:320px;height:320px;left:-120px;top:-160px;background:radial-gradient(closest-side,rgba(245,166,35,.16),transparent);pointer-events:none}
.app:hover{transform:translateY(-3px);box-shadow:0 18px 50px rgba(0,0,0,.5),0 0 0 1px var(--accent),0 0 40px rgba(245,166,35,.18);border-color:var(--accent)}
.app[hidden]{display:none}
.head{position:relative;display:flex;gap:16px;align-items:center;margin-bottom:12px}
.head img{width:66px;height:66px;border-radius:16px;flex:none;box-shadow:0 8px 22px rgba(0,0,0,.55),0 0 0 1px rgba(255,255,255,.08)}
.head h2{font-weight:750;font-size:21px;line-height:1.2;margin:0}
.tag{position:relative;color:var(--dim);margin:0 0 14px;font-size:15px}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 16px}
.chips span{font-weight:500;font-size:12.5px;line-height:1;padding:7px 10px;border-radius:8px;background:var(--soft);border:1px solid var(--line);color:var(--ink)}
.chips .more{background:none;border:0;color:var(--accent);font-weight:650;padding-left:2px}
.rows{display:grid;gap:8px;margin-top:auto}
.row{display:flex;align-items:center;gap:12px;padding:11px 12px;border:1px solid var(--line);border-radius:12px;background:rgba(0,0,0,.18);text-decoration:none;color:inherit;transition:background .15s,border-color .15s}
a.row:hover{background:rgba(76,195,138,.08);border-color:rgba(76,195,138,.45)}
.row .pf{display:flex;align-items:center;gap:8px;min-width:0;flex:1}
.row .pf b{font-weight:650;font-size:14.5px;line-height:1.2;display:block}
.row .pf small{color:var(--dim);font-size:12.5px;display:block}
.badge{display:inline-flex;align-items:center;gap:5px;font-weight:650;font-size:12px;line-height:1;padding:6px 9px;border-radius:999px;white-space:nowrap}
.badge svg{width:13px;height:13px;stroke-width:2.4}
.live .badge{color:var(--ok);background:var(--okbg)}
.soon .badge{color:var(--soon);background:var(--soonbg)}
.row .go{color:var(--dim)}
.row .marks{display:flex;align-items:center;gap:5px;flex:none}
.row .marks svg{width:20px;height:20px}
.row .marks svg.logo{stroke:none}
.row .sb{height:40px;width:auto;flex:none;display:block;border-radius:7px}
.row .dl{display:flex;align-items:center;gap:8px;padding:0 12px 0 10px;background:#000;border:1px solid #A6A6A6;color:#fff;line-height:1.05}
.row .dl .dlm{display:flex;gap:4px}.row .dl .dlm svg{width:19px;height:19px}
.row .dl small{display:block;font-size:9.5px;font-weight:500;opacity:.92}.row .dl b{display:block;font-size:16px;font-weight:600;letter-spacing:-.01em}
a.row.store:hover .sb{box-shadow:0 0 0 1px rgba(255,255,255,.35)}
@media (max-width:480px){.row .sb{height:34px}.row .pf small{display:none}}
.links{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:14px;margin-top:14px}
.links a{color:var(--accent);font-weight:600;text-decoration:none}
.links a:hover{text-decoration:underline}
footer{border-top:1px solid var(--line);margin-top:44px;padding-top:26px;color:var(--dim);font-size:14px;text-align:center}
footer .by{font-size:11.5px;letter-spacing:.22em;text-transform:uppercase;color:var(--dim);margin:0 0 12px}
footer .gecko{display:block;width:84px;height:84px;margin:0 auto 10px;border-radius:50%;object-fit:cover;box-shadow:0 0 0 2px var(--accent),0 0 30px rgba(245,166,35,.45);animation:fadein 2s ease-out both}
footer .sig{font-weight:750;font-size:18px;color:var(--ink);margin:0 0 14px}
footer .sig span{color:var(--accent)}
footer a{color:var(--accent)}
footer .visits{font-size:12.5px;margin:14px 0 0;color:var(--dim);opacity:.75}
footer .visits b{font-weight:650}
@keyframes fadein{from{opacity:0;transform:scale(.92)}to{opacity:1;transform:none}}
@media (max-width:860px){html,body{overflow-x:clip}.hero{grid-template-columns:1fr}.cloud{height:210px;max-width:300px;width:calc(100% - 40px);margin:0 auto;--k:.7}.orbit{width:380px;height:380px;right:-120px;top:-40px}[dir="rtl"] .orbit{right:auto;left:-120px}}
@media (max-width:760px){.app.has-media{grid-template-columns:minmax(0,1fr);gap:18px}.app>.head{order:-2}.media{width:min(230px,70vw);order:-1}}
@media (max-width:640px){.stats{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}.orbit .moving,.sky{display:none}}
"""

SCRIPT = """<script>
(function(){
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var vids = document.querySelectorAll('video[data-src]');
  function start(v){ if (!v.getAttribute('src')) v.src = v.dataset.src; if (!still) v.play().catch(function(){}); }
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function(es){ es.forEach(function(e){
      if (e.isIntersecting) start(e.target); else e.target.pause();
    }); }, {rootMargin: '200px'});
    vids.forEach(function(v){ io.observe(v); });
  } else vids.forEach(start);
  // Each language of the menu also gets its name in the page's language, small and in brackets.
  try {
    var ui = document.documentElement.lang, dn = new Intl.DisplayNames([ui], {type: 'language'});
    document.querySelectorAll('.lang small[data-dn]').forEach(function(s){
      var name = s.dataset.dn !== ui && dn.of(s.dataset.dn);
      if (name) s.textContent = '(' + name + ')';
    });
  } catch (e) {}
  document.querySelectorAll('.lang a').forEach(function(a){ a.onclick = function(){
    try { localStorage.setItem('lang', a.dataset.lang); } catch (e) {}
  }; });
  // Custom app request form: opened from the pill, sent to the live server, which mails a confirmation link.
  var dlg = document.getElementById('custom-dlg'), cf = document.getElementById('custom-form'), opened = 0;
  if (dlg && cf && dlg.showModal) {
    document.getElementById('custom-open').onclick = function(){ opened = Date.now(); dlg.showModal(); };
    document.getElementById('custom-close').onclick = function(){ dlg.close(); };
    cf.onsubmit = function(ev){
      ev.preventDefault();
      var b = cf.querySelector('.custom-send'), ok = cf.querySelector('.ok'), ko = cf.querySelector('.ko');
      b.disabled = true; ok.hidden = ko.hidden = true;
      fetch('https://live.atriaeponym.com/req/new', {method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({lang: cf.dataset.lang, name: cf.elements['name'].value, email: cf.elements['email'].value, project: cf.elements['project'].value,
                              website: cf.elements['website'].value, ms: Date.now() - opened})})
        .then(function(r){ if (!r.ok) throw r; ok.hidden = false; cf.querySelectorAll('input,textarea').forEach(function(x){ x.disabled = true; }); })
        .catch(function(){ ko.hidden = false; b.disabled = false; });
    };
  }
  // A breeze over the flag board: every 3 to 9 s a gust crosses it from a random side, each flag shivers in turn.
  var fl = Array.prototype.slice.call(document.querySelectorAll('.flags a'));
  if (fl.length && !still) {
    (function gust(){
      var dir = Math.random() * 2 * Math.PI, dx = Math.cos(dir), dy = Math.sin(dir), strong = Math.random() < .7;
      fl.forEach(function(a, i){
        if (!strong && Math.random() < .5) return;
        var c = i % 7, r = Math.floor(i / 7), d = (c * dx + r * dy + 7) * 70 + Math.random() * 120;
        a.style.setProperty('--gd', Math.round(d) + 'ms');
        a.classList.remove('gust'); void a.offsetWidth; a.classList.add('gust');
      });
      setTimeout(gust, 3000 + Math.random() * 6000);
    })();
  }
  // Pop-up on an app icon: its name and the systems it serves. Mouse hover or keyboard focus; on a touch screen the
  // first tap opens it and a second tap follows the link. The ring stops while it is open.
  (function () {
    var cl = document.querySelector('.cloud'), open = null;
    if (!cl) return;
    function place(a) {
      var im = a.querySelector('img'), p = a.querySelector('.pop'), r, dx = 0;
      if (!im || !p) return;
      p.style.left = im.style.left; p.style.top = im.style.top; p.style.setProperty('--dx', '0px');
      r = p.getBoundingClientRect();
      if (r.left < 8) dx = 8 - r.left; else if (r.right > innerWidth - 8) dx = innerWidth - 8 - r.right;
      p.style.setProperty('--dx', dx + 'px');
    }
    function show(a) { if (open && open !== a) open.classList.remove('open'); open = a; a.classList.add('open'); cl.classList.add('popping'); place(a); }
    function hide() { if (open) open.classList.remove('open'); open = null; cl.classList.remove('popping'); }
    Array.prototype.forEach.call(cl.querySelectorAll('a'), function (a) {
      a.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') show(a); });
      a.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') hide(); });
      a.addEventListener('focus', function () { show(a); });
      a.addEventListener('blur', hide);
      a.addEventListener('click', function (e) {
        if (e.detail !== 0 && matchMedia('(hover:none)').matches && open !== a) { e.preventDefault(); show(a); }
      });
    });
    document.addEventListener('pointerdown', function (e) { if (open && !open.contains(e.target)) hide(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') hide(); });
  })();
  // Ring of app icons around the attractor: one slow turn every 150 s, icons in front larger and brighter.
  var ring = Array.prototype.slice.call(document.querySelectorAll('.cloud img'));
  if (ring.length && !still) {
    var cl = document.querySelector('.cloud'), held = false, t0 = 0, tp = null;
    cl.addEventListener('pointerenter', function(){ held = true; }); cl.addEventListener('pointerleave', function(){ held = false; });
    var rx = matchMedia('(max-width:860px)').matches ? .42 : .60, n = ring.length, tc = Math.cos(-.21), ts = Math.sin(-.21), ringOn = true;
    function turn(ms) {
      var dt = tp === null ? 0 : Math.min(.1, (ms - tp) / 1000); tp = ms;
      if (!held && !cl.classList.contains('popping')) t0 += dt;
      if (ringOn && !document.hidden) {
        var off = t0 * 2 * Math.PI / 150;
        ring.forEach(function(im, i){
          var th = 2 * Math.PI * i / n + Math.PI / 2 + off, x = rx * Math.cos(th), y = .38 * Math.sin(th), z = (1 + Math.sin(th)) / 2;
          im.style.left = ((.5 + x * tc - y * ts) * 100) + '%'; im.style.top = ((.5 + x * ts + y * tc) * 100) + '%';
          im.style.setProperty('--z', (.55 + .55 * z).toFixed(3)); im.style.setProperty('--o', (.5 + .5 * z).toFixed(3));
          im.style.zIndex = Math.round(10 + 80 * z);
        });
      }
      requestAnimationFrame(turn);
    }
    if ('IntersectionObserver' in window) new IntersectionObserver(function(es){ ringOn = es[0].isIntersecting; }).observe(document.querySelector('.cloud'));
    requestAnimationFrame(turn);
  }
  // Aizawa attractor in its tile among the icons: one trajectory drawn as a fading trail, turning slowly
  // (equation-03 animation, in gold).
  var cv = document.querySelector('.aizawa');
  if (cv && cv.getContext) {
    var g = cv.getContext('2d'), dpr = Math.min(devicePixelRatio || 1, 2), W, H, on = true;
    var a = .95, b = .7, c = .6, d = 3.5, e = .25, f = .1, st = [.1, 0, 0], pts = [], MAX = 1500, last = 0, t0 = 0;
    function size() { W = cv.clientWidth; H = cv.clientHeight; cv.width = W * dpr; cv.height = H * dpr; g.setTransform(dpr, 0, 0, dpr, 0, 0); }
    function project(x, y, z, t) {
      var ang = t * .2, ca = Math.cos(ang), sa = Math.sin(ang), xr = x * ca - y * sa, yr = x * sa + y * ca, sc = Math.min(W, H) * .3;
      return [W / 2 + xr * sc, H / 2 + (z - .5) * sc * .6 - yr * sc * .2];
    }
    function advance(t, dt) {
      var h = dt * .5 / 4;
      for (var k = 0; k < 4; k++) {
        var x = st[0], y = st[1], z = st[2];
        st[0] += ((z - b) * x - d * y) * h;
        st[1] += (d * x + (z - b) * y) * h;
        st[2] += (c + a * z - z * z * z / 3 - (x * x + y * y) * (1 + e * z) + f * z * x * x * x) * h;
      }
      pts.push(project(st[0], st[1], st[2], t));
      if (pts.length > MAX) pts.shift();
    }
    function frame(t, dt) {
      g.globalCompositeOperation = 'destination-out'; g.fillStyle = 'rgba(0,0,0,.1)'; g.fillRect(0, 0, W, H);
      g.globalCompositeOperation = 'source-over';
      advance(t, dt);
      g.lineWidth = 1.1;
      for (var i = 1; i < pts.length; i++) {
        g.strokeStyle = 'hsla(' + (38 + Math.sin(i * .01) * 10) + ',95%,' + (58 + Math.sin(i * .013) * 12) + '%,' + (i / pts.length * .95) + ')';  // gold, like the page
        g.beginPath(); g.moveTo(pts[i - 1][0], pts[i - 1][1]); g.lineTo(pts[i][0], pts[i][1]); g.stroke();
      }
    }
    function loop(ms) {
      var t = ms / 1000, dt = Math.min(.05, t - (last || t)); last = t;
      if (on && !document.hidden) frame(t, dt);
      requestAnimationFrame(loop);
    }
    size(); addEventListener('resize', size);
    // start with the trail already drawn: 40 s of trajectory computed before the first frame
    for (var r = -2400; r < 0; r++) advance(performance.now() / 1000 + r / 60, 1 / 60);
    if (still) frame(performance.now() / 1000, 0);  // reduced motion: one still drawing
    else {
      if ('IntersectionObserver' in window) new IntersectionObserver(function(es){ on = es[0].isIntersecting; }).observe(cv);
      requestAnimationFrame(loop);
    }
  }
  var fs = document.querySelectorAll('.filters button');
  fs.forEach(function(b){ b.onclick = function(){
    fs.forEach(function(x){ x.setAttribute('aria-pressed', x === b); });
    document.querySelectorAll('.app').forEach(function(a){
      a.hidden = b.dataset.f !== 'all' && a.dataset.p.split(' ').indexOf(b.dataset.f) < 0;
    });
  }; });
})();
</script>"""

# On the English root only: a visitor whose browser asks for another language of the site, and who has
# not picked one in the menu, is sent to that language's page. ?lang=xx forces a page.
ROOT_REDIRECT = """<script>
(function(){
  var langs = %s, pick = null;
  try { pick = localStorage.getItem('lang'); } catch (e) {}
  var q = new URLSearchParams(location.search).get('lang');
  if (q) pick = q;
  if (!pick) {
    var navs = navigator.languages || [navigator.language || 'en'];
    for (var i = 0; i < navs.length && !pick; i++) {
      var n = navs[i].toLowerCase();
      if (n === 'pt-br') pick = 'pt-br';
      else if (n === 'no' || n.indexOf('no-') === 0 || n.indexOf('nn') === 0) pick = 'nb';
      else if (n.indexOf('iw') === 0) pick = 'he';
      else if (langs.indexOf(n.split('-')[0]) >= 0) pick = n.split('-')[0];
    }
  }
  if (pick && pick !== 'en' && langs.indexOf(pick) >= 0) location.replace('/' + pick + '/' + location.hash);
})();
</script>"""


# Next to the language menu, the word "Language" in the visitor's own system language (dimmed), so
# someone landing on a page in a language they cannot read still finds the menu.
LANG_HINT = """<script>
(function(){
  var words = %s, navs = navigator.languages || [navigator.language || 'en'], w = null;
  for (var i = 0; i < navs.length && !w; i++) {
    var n = navs[i].toLowerCase(), k = n.split('-')[0];
    if (n === 'pt-br') k = 'pt-br';
    else if (k === 'no' || k === 'nn') k = 'nb';
    else if (k === 'iw') k = 'he';
    else if (k === 'zh') k = 'zh';
    w = words[k] || null;
  }
  var el = document.getElementById('langhint');
  if (el) el.textContent = w || words.en;
})();
</script>"""


def os_name(p: dict) -> str:
    """Operating system of one live platform: the "mac" row means Windows on the Microsoft Store, macOS otherwise."""
    if p["platform"] == "mac":
        return "Windows" if p["channel"] == "msstore" else "macOS"
    return {"android": "Android", "iphone": "iOS"}[p["platform"]]


def load_texts() -> dict:
    """Interface texts per language, with the per-app texts under "_apps"."""
    apps = json.loads((ROOT / "_showcase" / "apps.json").read_text(encoding="utf-8"))["apps"]
    store = json.loads((ROOT / "_showcase" / "i18n" / "_store_taglines.json").read_text(encoding="utf-8"))["apps"]
    out = {}
    for lang in LANGS:
        if lang in TEXT:
            ui = dict(TEXT[lang])
            ui["_apps"] = {a["id"]: {"tagline": a["tagline"][lang], "features": a["features"][lang]} for a in apps}
        else:
            ui = json.loads((ROOT / "_showcase" / "i18n" / f"{lang}.json").read_text(encoding="utf-8"))
            ui = {**ui["ui"], "_apps": ui["apps"]}
            for a in apps:
                own = ui["_apps"].setdefault(a["id"], {})
                if lang in store.get(a["id"], {}):
                    own["tagline"] = store[a["id"]][lang]
                assert own.get("tagline") and own.get("features"), (lang, a["id"])
        missing = set(TEXT["en"]) - set(ui)
        assert not missing, (lang, missing)
        out[lang] = ui
    return out


def url(lang: str) -> str:
    return f"{SITE}/" if lang == "en" else f"{SITE}/{lang}/"


def asset(path: str, standalone: bool) -> str:
    data = (ROOT / path).read_bytes()
    if standalone:
        kind = {"svg": "image/svg+xml", "png": "image/png", "jpg": "image/jpeg", "mp4": "video/mp4"}[path.rsplit(".", 1)[1]]
        return f"data:{kind};base64," + base64.b64encode(data).decode()
    # Root-relative, so it works from every language folder and on both domains; a content hash in the
    # URL, so a changed file is never served from a browser's cache.
    return f"/{path}?v={hashlib.sha256(data).hexdigest()[:10]}"


def local(path: str, lang: str) -> str:
    """A page of the site, in the visitor's language when that version exists."""
    path = path.strip("/")
    if lang != "fr" and (ROOT / path / lang / "index.html").is_file():
        return f"/{path}/{lang}/"
    return f"/{path}/"


def name(a: dict, lang: str) -> str:
    """The app's name: one string, or {"fr": ..., "en": ...}; other languages use the English one."""
    return a["name"] if isinstance(a["name"], str) else a["name"].get(lang, a["name"]["en"])


STORE_BADGE = {"appstore": "appstore.svg", "play": "play.png", "msstore": "msstore.svg"}


def logo_names(p: dict) -> list:
    """Brand marks of the systems a row serves."""
    if p["platform"] == "android":
        return ["android"]
    if p["platform"] == "iphone":
        return ["apple"]
    # computer: what the channel really installs on, unless the row names its systems
    return p.get("systems") or {"msstore": ["windows"], "appstore": ["apple"]}.get(p["channel"], ["apple", "windows"])


def logos(p: dict) -> str:
    """Brand marks of the systems a row serves, so anyone recognises their device at a glance."""
    return "".join(ICON["logo_" + n] for n in logo_names(p))


POP_BRAND = (("android", "Android"), ("apple", "Apple"), ("windows", "Windows"))


def pop_up(a: dict, lang: str, T: dict) -> str:
    """Pop-up of a ring icon (Romain, 17/12/2026): the app's name and the logos of the systems it serves,
    those not published yet greyed out. Brand marks only, no drawing."""
    live = {}
    for p in a["platforms"]:
        for n in logo_names(p):
            live[n] = live.get(n, False) or p["status"] == "live"
    marks = "".join(
        f'<span class="{"" if live[n] else "soon"}" title="{label}{"" if live[n] else " · " + html.escape(T["soon"])}">{ICON["logo_" + n]}</span>'
        for n, label in POP_BRAND if n in live)
    return f'<span class="pop" aria-hidden="true"><b>{html.escape(name(a, lang))}</b><span class="lg">{marks}</span></span>'


def row(p: dict, lang: str, T: dict, standalone: bool) -> str:
    status = p["status"]
    label = p.get("label") or T[p["platform"]]
    if p["platform"] == "mac" and not p.get("label"):
        # a computer row names only the systems its channel installs on (Mac or PC)
        names = p.get("systems") or {"msstore": ["windows"], "appstore": ["apple"]}.get(p["channel"], ["apple", "windows"])
        label = {("apple",): "Mac", ("windows",): "PC"}.get(tuple(names), label)
    inner = (f'<span class="pf"><span class="marks">{logos(p)}{ICON[p["platform"]]}</span><span><b>{html.escape(label)}</b>'
             f'<small>{html.escape(T[p["channel"]])}{" · " + html.escape(name(p, lang)) if p.get("name") else ""}</small></span></span>')
    if status == "live" and p["channel"] in STORE_BADGE:
        src = asset(f"badges/{lang}/{STORE_BADGE[p['channel']]}", standalone)
        return (f'<a class="row live store {p["channel"]}" href="{html.escape(p["url"])}">{inner}'
                f'<img class="sb" src="{html.escape(src)}" alt="{html.escape(T[p["channel"]])}"></a>')
    badge = f'<span class="badge">{ICON["check"] if status == "live" else ICON["clock"]}{html.escape(T[status])}</span>'
    if status == "live":
        href = p["url"] if p["url"].startswith("http") else "/" + p["url"].lstrip("/")
        if p["channel"] == "direct":
            # no store, so a download badge drawn in the stores' style: the systems' marks and where it runs
            dl = (f'<span class="sb dl"><span class="dlm">{logos(p)}</span><span><small>{html.escape(T["direct"])}</small>'
                  f'<b>{html.escape(label)}</b></span></span>')
            return f'<a class="row live store direct" href="{html.escape(href)}">{inner}{dl}</a>'
        return f'<a class="row live" href="{html.escape(href)}">{inner}{badge}<span class="go">{ICON["arrow"]}</span></a>'
    return f'<div class="row soon">{inner}{badge}</div>'


def media(a: dict, lang: str, standalone: bool) -> str:
    """Looping teaser in a phone frame: muted, loaded only when visible, poster only under reduced motion."""
    tz = a.get("teaser")
    if not tz:
        return ""
    tz = tz.get(lang) or tz.get("en") or next(iter(tz.values()))
    return (f'<div class="media"><div class="phone"><video data-src="{asset(tz["video"], standalone)}" '
            f'poster="{asset(tz["poster"], standalone)}" muted loop playsinline preload="none" '
            f'aria-label="{html.escape(name(a, lang))}"></video></div><span class="example">{{example}}</span></div>')


def card(a: dict, lang: str, T: dict, standalone: bool) -> str:
    own = T["_apps"][a["id"]]
    chips = "".join(f"<span>{html.escape(f)}</span>" for f in own["features"])
    if a.get("more_features"):
        chips += f'<span class="more">{html.escape(T["more_features"])}</span>'
    links = []
    if a.get("more"):
        links.append(f'<a href="{local(a["more"], lang)}">{html.escape(T["more"])}</a>')
    for p in a.get("privacy", []):
        label = T["privacy"] + (f' {T[p["platform"]]}' if p.get("platform") else "")
        links.append(f'<a href="{local(p["url"], lang)}">{html.escape(label)}</a>')
    platforms = " ".join(p["platform"] for p in a["platforms"])
    m = media(a, lang, standalone).replace("{example}", html.escape(T["example"]))
    wide = any(tz.get("wide") for tz in a["teaser"].values())   # a computer-only app: its window, not a phone
    # Romain, 02/01/2027: icon and name on top of every tile, then the animation, on every screen width
    return (f'<article class="app has-media{" wide" if wide else ""}" id="{a["id"]}" data-p="{platforms}">'
            f'<div class="head"><img src="{html.escape(asset(a["icon"], standalone))}" alt="" width="66" height="66">'
            f'<h2>{html.escape(name(a, lang))}</h2></div><div class="body">'
            f'<p class="tag">{html.escape(own["tagline"])}</p>'
            f'<div class="chips">{chips}</div>'
            f'<div class="rows">{"".join(row(p, lang, T, standalone) for p in sorted(a["platforms"], key=lambda p: PLATFORMS.index(p["platform"])))}</div>'
            f'<div class="links">{"".join(links)}</div></div>{m}</article>')


def check(apps: list) -> None:
    for a in apps:
        assert (ROOT / a["icon"]).is_file(), a["icon"]
        assert a["id"] in CATEGORY, a["id"]
        assert a.get("teaser"), f"{a['id']}: no animation (every tile has one, Romain 02/01/2027)"
        for l, tz in a.get("teaser", {}).items():
            assert l in TEXT and (ROOT / tz["video"]).is_file() and (ROOT / tz["poster"]).is_file(), (a["id"], l)
        for p in a["platforms"]:
            assert p["platform"] in PLATFORMS and p["channel"] in ("play", "appstore", "direct", "msstore"), (a["id"], p)
            assert p["status"] in ("live", "soon") and (p["status"] == "soon" or p.get("url")), (a["id"], p)


def structured(apps: list, lang: str, T: dict) -> str:
    """schema.org data: the publisher and each app, with only what the page itself shows."""
    items = []
    for i, a in enumerate(apps, 1):
        live = [p for p in a["platforms"] if p["status"] == "live"]
        app = {"@type": "SoftwareApplication", "name": name(a, lang), "description": T["_apps"][a["id"]]["tagline"],
               "applicationCategory": CATEGORY[a["id"]], "image": f"{SITE}/{a['icon']}",
               "operatingSystem": ", ".join(dict.fromkeys(os_name(p) for p in live)) or None,
               # a paid app (free trial, then a purchase) claims no free offer
               "offers": None if a.get("paid") else {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
               "author": {"@id": f"{SITE}/#publisher"},
               "sameAs": [p["url"] for p in live if p["url"].startswith("http")] or None}
        items.append({"@type": "ListItem", "position": i, "item": {k: v for k, v in app.items() if v}})
    data = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": f"{SITE}/#publisher", "name": "Atria.Eponym", "url": f"{SITE}/",
         "logo": f"{SITE}/icons/gecko.png", "email": "atria.eponym@gmail.com"},
        {"@type": "WebSite", "name": "Atria.Eponym", "url": f"{SITE}/", "inLanguage": LANGS[lang][1]},
        {"@type": "ItemList", "name": T["title"], "itemListElement": items}]}
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


SKY = '<div class="sky" aria-hidden="true"><i style="left:14%;top:18%;animation-delay:-0s;animation-duration:4s"></i><i style="left:38%;top:9%;animation-delay:-1.3s;animation-duration:5s"></i><i style="left:63%;top:26%;animation-delay:-2.1s;animation-duration:3.6s"></i><i style="left:82%;top:58%;animation-delay:-0.7s;animation-duration:4.4s"></i><i style="left:24%;top:72%;animation-delay:-2.8s;animation-duration:5.2s"></i><i style="left:51%;top:44%;animation-delay:-1.9s;animation-duration:3.8s"></i><i style="left:91%;top:12%;animation-delay:-3.1s;animation-duration:4.6s"></i><i style="left:7%;top:47%;animation-delay:-0.4s;animation-duration:4.1s"></i><i style="left:72%;top:84%;animation-delay:-2.4s;animation-duration:5s"></i><b style="--x:78%;--y:6%;--t:11s;--d:2s"></b><b style="--x:96%;--y:30%;--t:17s;--d:9s"></b></div>'
# Same stars inside the sticky top bar (desktop), which would otherwise hide them.
SKY_TOP = SKY.replace('class="sky"', 'class="sky sky-top"', 1)


GOATCOUNTER = "atriaeponym"   # https://atriaeponym.goatcounter.com: cookieless, anonymous visit count


def counter(T: dict, standalone: bool) -> str:
    """Visits of the site, counted by GoatCounter (no cookie, no personal data).
    Hidden until the number arrives; mockups (standalone) neither count nor show it."""
    if standalone or not GOATCOUNTER:
        return ""
    base = f"https://{GOATCOUNTER}.goatcounter.com"
    # Counted, no longer shown on the page (Romain, 04/12/2026): the total is read in Mac Live.
    return f'<script data-goatcounter="{base}/count" async src="//gc.zgo.at/count.js"></script>'





CUSTOM_FORM = json.loads((Path(__file__).resolve().parent / "i18n" / "_custom_form.json").read_text(encoding="utf-8"))["form"]


def custom_dialog(lang: str) -> str:
    """Custom app request form (Romain, 03/12/2026): sent to the verified-e-mail service on the live server
    (41-atria-tools/custom-requests); only requests confirmed from the visitor's mailbox reach Atria.Eponym."""
    F = CUSTOM_FORM[lang]
    e = html.escape
    return (f'<dialog id="custom-dlg" class="custom-dlg"><form id="custom-form" data-lang="{lang}">'
            f'<button type="button" class="x" id="custom-close" aria-label="{e(F["close"])}">&#215;</button>'
            f'<label>{e(F["name"])}<input name="name" maxlength="120" autocomplete="name"></label>'
            f'<label>{e(F["email"])}<input name="email" type="email" required maxlength="254" autocomplete="email"></label>'
            f'<label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>'
            f'<textarea name="project" required minlength="20" maxlength="4000" rows="6" placeholder="{e(F["project"])}" aria-label="{e(F["project"])}"></textarea>'
            f'<p class="note">{e(F["note"])} (Hetzner, Resend · EU)</p><button type="submit" class="custom-send">{e(F["send"])}</button>'
            f'<p class="msg ok" hidden>{e(F["sent"])}</p><p class="msg ko" hidden>{e(F["error"])}</p></form></dialog>')

def page(apps: list, lang: str, texts: dict, standalone: bool) -> str:
    T = texts[lang]
    native, tag, rtl = LANGS[lang]
    used = [pf for pf in PLATFORMS if any(p["platform"] == pf for a in apps for p in a["platforms"])]
    filters = [f'<button data-f="all" aria-pressed="true">{html.escape(T["all"])} <em>{len(apps)}</em></button>']
    for pf in used:
        n = sum(any(p["platform"] == pf for p in a["platforms"]) for a in apps)
        filters.append(f'<button data-f="{pf}" aria-pressed="false">{ICON[pf]}{html.escape(T[pf])} <em>{n}</em></button>')
    # Most apps ship in 28 languages, some in fewer (SoundCatch: French only); none shows ads.
    upto = f'<small>{html.escape(T["upto"])}</small>' if T["upto"].strip() else ""
    stats = [(str(len(apps)), "apps"), (str(len(used)), "platforms_n"), (upto + "28", "languages"), ("0", "ads")]
    # the languages tile carries a checkerboard of the 28 flags, each opening the page in that language
    # each flag drifts a little on its own (Romain, 03/12/2026): duration, delay and amplitude fixed per flag
    def drift(i):
        r = lambda k, n: int(hashlib.md5(f"{i}{k}".encode()).hexdigest()[:6], 16) % n
        sign = lambda k: 1 if r(k, 2) else -1
        return (f'style="--fd:{3.5 + r("d", 30) / 10:.1f}s;--fl:-{r("l", 50) / 10:.1f}s;'
                f'--fx:{sign("sx") * (.4 + r("x", 5) / 10):.1f}px;--fy:{sign("sy") * (.4 + r("y", 5) / 10):.1f}px;'
                f'--fr:{sign("sr") * (1 + r("r", 3))}deg"')
    flags = "".join(f'<a href="{url(l)}" title="{html.escape(LANGS[l][0])}" hreflang="{LANGS[l][1]}" {drift(i)}>'
                    f'<img src="{html.escape(asset("icons/flags/" + FLAG[l] + ".svg", standalone))}" alt="{html.escape(LANGS[l][0])}"></a>'
                    for i, l in enumerate(LANGS))
    stats_html = "".join(f'<div class="stat{" langs" if k == "languages" else ""}"><div><b>{v}</b><span>{html.escape(T[k])}</span></div>'
                         + (f'<div class="flags">{flags}</div>' if k == "languages" else "") + '</div>' for v, k in stats)
    gecko = asset("icons/gecko.png", standalone)
    # Icons beside the title (Romain, 03/12/2026): every app's icon on one tilted ellipse around the Aizawa
    # attractor, turning slowly (script below); a new app in apps.json joins the ring by itself. The
    # positions written here are the still picture (no script, reduced motion); the script uses the same maths.
    ring = [a for a in apps if a.get("icon")]
    size = max(34, min(64, round(58 * 15 / max(1, len(ring)))))
    def spot(i):
        th = 2 * math.pi * i / len(ring) + math.pi / 2
        x, y = .60 * math.cos(th), .38 * math.sin(th)
        c, sn = math.cos(-.21), math.sin(-.21)
        z = (1 + math.sin(th)) / 2  # 1 = front (low on the ellipse), 0 = back
        return (f'style="left:{(.5 + x * c - y * sn) * 100:.1f}%;top:{(.5 + x * sn + y * c) * 100:.1f}%;--s:{size}px;'
                f'--r:0deg;--z:{.55 + .55 * z:.2f};--o:{.5 + .5 * z:.2f};z-index:{int(10 + 80 * z)}" data-i="{i}"')
    # each icon opens its app's card further down (Romain, 03/12/2026)
    cloud = "".join(f'<a href="#{a["id"]}" aria-label="{html.escape(name(a, lang))}">'
                    f'<img src="{html.escape(asset(a["icon"], standalone))}" alt="" {spot(i)}>{pop_up(a, lang, T)}</a>' for i, a in enumerate(ring))
    cloud += '<div class="tile" style="--s:110px"><canvas class="aizawa"></canvas></div>'
    names = ", ".join(name(a, lang) for a in apps)
    title = f"Atria.Eponym – {T['title']}"
    desc = f"{T['lead']} {names}."
    alternates = "".join(f'<link rel="alternate" hreflang="{LANGS[l][1]}" href="{url(l)}">' for l in LANGS)
    alternates += f'<link rel="alternate" hreflang="x-default" href="{url("en")}">'
    menu = "".join(f'<li><a href="{"/" if l == "en" else "/" + l + "/"}" hreflang="{LANGS[l][1]}" lang="{LANGS[l][1]}" '
                   f'data-lang="{l}"{" aria-current=\"page\"" if l == lang else ""}>{html.escape(LANGS[l][0])}'
                   f'<small data-dn="{LANGS[l][1]}"></small></a></li>'
                   for l in LANGS)
    og_locales = "".join(f'<meta property="og:locale:alternate" content="{LANGS[l][1].replace("-", "_")}">'
                         for l in LANGS if l != lang)
    redirect = ROOT_REDIRECT % json.dumps(list(LANGS)) if lang == "en" and not standalone else ""
    return f"""<!doctype html>
<html lang="{tag}"{' dir="rtl"' if rtl else ""}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="only dark">
<meta name="theme-color" content="#070B12">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url(lang)}">
{alternates}
<link rel="icon" href="/icons/gecko.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Atria.Eponym">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url(lang)}">
<meta property="og:image" content="{SITE}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{tag.replace("-", "_")}">
{og_locales}
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{structured(apps, lang, T)}</script>
{redirect}
<style>{CSS}</style>
</head>
<body>
{SKY}
<div class="w">
<div class="top">
{SKY_TOP}
<div class="bar"><div class="brand"><img src="{gecko}" alt=""><span class="nm">Atria<span>.</span>Eponym</span></div><div class="langbox"><span class="langhint" id="langhint"></span><details class="lang"><summary aria-label="{html.escape(T["language"])}">{ICON["globe"]}{html.escape(native)}</summary><ul>{menu}</ul></details></div></div>
<div class="hero">

<div><p class="kicker">{html.escape(T["kicker"])}</p>
<h1>Atria.Eponym</h1>
<p class="lead">{html.escape(T["lead"])}</p><button type="button" class="custom-pill" id="custom-open"><b>{html.escape(T["custom_title"])}</b> {html.escape(T["custom_btn"])} <span aria-hidden="true">&#8594;</span></button>{custom_dialog(lang)}</div>
<div class="cloud">{cloud}</div>
</div>
</div>
<div class="stats">{stats_html}</div>
<div class="filters">{"".join(filters)}</div>
<div class="grid">
{chr(10).join(card(a, lang, T, standalone) for a in apps)}
</div>
<footer><p class="by">{html.escape(T["developed_by"])}</p><img class="gecko" src="{gecko}" alt="" width="84" height="84"><p class="sig">Atria<span>.</span>Eponym</p><p>{html.escape(T["publisher"])} · <a href="mailto:atria.eponym@gmail.com">atria.eponym@gmail.com</a><br>© 2026 Atria.Eponym</p>{counter(T, standalone)}</footer>
</div>
{SCRIPT}
{LANG_HINT % json.dumps({l: texts[l]["language"] for l in LANGS}, ensure_ascii=False)}
</body>
</html>
"""


def sitemap(pages=()) -> str:
    """The home pages with their language alternates, then every indexable app page (seo.py)."""
    alternates = "".join(f'<xhtml:link rel="alternate" hreflang="{LANGS[l][1]}" href="{url(l)}"/>' for l in LANGS)
    alternates += f'<xhtml:link rel="alternate" hreflang="x-default" href="{url("en")}"/>'
    urls = "".join(f"<url><loc>{url(l)}</loc>{alternates}</url>\n" for l in LANGS)
    urls += "".join(f"<url><loc>{u}</loc></url>\n" for u in pages)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            f'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{urls}</urlset>\n')


def main() -> None:
    apps = json.loads((ROOT / "_showcase" / "apps.json").read_text(encoding="utf-8"))["apps"]
    check(apps)
    texts = load_texts()
    if len(sys.argv) >= 3 and sys.argv[1] == "--standalone":
        lang = sys.argv[3] if len(sys.argv) > 3 else "fr"
        Path(sys.argv[2]).write_text(page(apps, lang, texts, True), encoding="utf-8")
        print(f"{sys.argv[2]}: {len(apps)} apps, {lang}, icons inlined")
        return
    for lang in LANGS:
        out = ROOT / "index.html" if lang == "en" else ROOT / lang / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(page(apps, lang, texts, False), encoding="utf-8")
    sys.path.insert(0, str(ROOT / "_showcase"))
    import seo
    pages, changed = seo.run(ROOT, SITE, LANGS, apps, texts, CATEGORY, name)
    legal = seo.canonical(ROOT, SITE)
    (ROOT / "llms.txt").write_text(seo.llms_txt(SITE, apps, texts, name, pages), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(sitemap(pages), encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    print(f"index.html + {len(LANGS) - 1} language pages, sitemap.xml ({len(LANGS) + len(pages)} pages), "
          f"robots.txt, llms.txt: {len(apps)} apps; {changed} app pages completed, {legal} canonical links added")
    missing = seo.missing_canonical(ROOT)
    if missing:
        sys.exit("indexable pages without a canonical link: " + ", ".join(missing))


if __name__ == "__main__":
    main()
