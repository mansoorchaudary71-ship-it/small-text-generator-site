#!/usr/bin/env python3
"""Build the Small Text Generator site (Ready-for-Domain).

Single source of truth: character maps below generate both the live
JavaScript engine (assets/text.js) and the worked examples in the copy,
so page text and tool output always agree.
"""
import html
import json
import os
import pathlib
import re
import shutil
import unicodedata
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools_data import TOOLS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = ""  # set to the final domain at launch, e.g. https://example.com
DATE = "2026-12-27"
SITE = "Small Text Generator"
OWNER = "Muhammad Mansoor Haidar"
PHONE = "+92 305 5728945"
WA = "https://wa.me/923055728945"
TEL = "tel:+923055728945"
MAIL = "mailto:mansoorchaudary71@gmail.com"

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
az = "abcdefghijklmnopqrstuvwxyz"
DIG = "0123456789"

def m(upper, lower, digits=None):
    d = {}
    for a, b in zip(AZ, upper):
        d[a] = b
    for a, b in zip(az, lower):
        d[a] = b
    if digits:
        for a, b in zip(DIG, digits):
            d[a] = b
    return d

SMALL_CAPS = m("ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢ",
               "ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢ")
SUPER = m("ᴬᴮᶜᴰᴱᶠᴳᴴᴵᴶᴷᴸᴹᴺᴼᴾ𐞥ᴿˢᵀᵁⱽᵂˣʸᶻ",
          "ᵃᵇᶜᵈᵉᶠᵍʰⁱʲᵏˡᵐⁿᵒᵖ𐞥ʳˢᵗᵘᵛʷˣʸᶻ",
          "⁰¹²³⁴⁵⁶⁷⁸⁹")
SUPER.update({"+": "⁺", "-": "⁻", "=": "⁼", "(": "⁽", ")": "⁾"})
SUB = {"a": "ₐ", "e": "ₑ", "h": "ₕ", "i": "ᵢ", "j": "ⱼ", "k": "ₖ",
       "l": "ₗ", "m": "ₘ", "n": "ₙ", "o": "ₒ", "p": "ₚ", "r": "ᵣ",
       "s": "ₛ", "t": "ₜ", "u": "ᵤ", "v": "ᵥ", "x": "ₓ"}
for a, b in zip(DIG, "₀₁₂₃₄₅₆₇₈₉"):
    SUB[a] = b
SUB.update({"+": "₊", "-": "₋", "=": "₌", "(": "₍", ")": "₎"})
for a in AZ:
    SUB[a] = SUB.get(a.lower(), a.lower())

GOTHIC = m("𝔄𝔅ℭ𝔇𝔈𝔉𝔊ℌℑ𝔍𝔎𝔏𝔐𝔑𝔒𝔓𝔔ℜ𝔖𝔗𝔘𝔙𝔚𝔛𝔜ℨ",
           "𝔞𝔟𝔠𝔡𝔢𝔣𝔤𝔥𝔦𝔧𝔨𝔩𝔪𝔫𝔬𝔭𝔮𝔯𝔰𝔱𝔲𝔳𝔴𝔵𝔶𝔷")
GOTHIC_B = m("𝕬𝕭𝕮𝕯𝕰𝕱𝕲𝕳𝕴𝕵𝕶𝕷𝕸𝕹𝕺𝕻𝕼𝕽𝕾𝕿𝖀𝖁𝖂𝖃𝖄𝖅",
             "𝖆𝖇𝖈𝖉𝖊𝖋𝖌𝖍𝖎𝖏𝖐𝖑𝖒𝖓𝖔𝖕𝖖𝖗𝖘𝖙𝖚𝖛𝖜𝖝𝖞𝖟")
ITALIC = m("𝐴𝐵𝐶𝐷𝐸𝐹𝐺𝐻𝐼𝐽𝐾𝐿𝑀𝑁𝑂𝑃𝑄𝑅𝑆𝑇𝑈𝑉𝑊𝑋𝑌𝑍",
           "𝑎𝑏𝑐𝑑𝑒𝑓𝑔ℎ𝑖𝑗𝑘𝑙𝑚𝑛𝑜𝑝𝑞𝑟𝑠𝑡𝑢𝑣𝑤𝑥𝑦𝑧")
ITALIC_B = m("𝑨𝑩𝑪𝑫𝑬𝑭𝑮𝑯𝑰𝑱𝑲𝑳𝑴𝑵𝑶𝑷𝑸𝑹𝑺𝑻𝑼𝑽𝑾𝑿𝒀𝒁",
             "𝒂𝒃𝒄𝒅𝒆𝒇𝒈𝒉𝒊𝒋𝒌𝒍𝒎𝒏𝒐𝒑𝒒𝒓𝒔𝒕𝒖𝒗𝒘𝒙𝒚𝒛")
ITALIC_SANS = m("𝘈𝘉𝘊𝘋𝘌𝘍𝘎𝘏𝘐𝘑𝘒𝘓𝘔𝘕𝘖𝘗𝘘𝘙𝘚𝘛𝘜𝘝𝘞𝘟𝘠𝘡",
                "𝘢𝘣𝘤𝘥𝘦𝘧𝘨𝘩𝘪𝘫𝘬𝘭𝘮𝘯𝘰𝘱𝘲𝘳𝘴𝘵𝘶𝘷𝘸𝘹𝘺𝘻")
SCRIPT = m("𝒜ℬ𝒞𝒟ℰℱ𝒢ℋℐ𝒥𝒦ℒℳ𝒩𝒪𝒫𝒬ℛ𝒮𝒯𝒰𝒱𝒲𝒳𝒴𝒵",
           "𝒶𝒷𝒸𝒹ℯ𝒻ℊ𝒽𝒾𝒿𝓀𝓁𝓂𝓃ℴ𝓅𝓆𝓇𝓈𝓉𝓊𝓋𝓌𝓍𝓎𝓏")
SCRIPT_B = m("𝓐𝓑𝓒𝓓𝓔𝓕𝓖𝓗𝓘𝓙𝓚𝓛𝓜𝓝𝓞𝓟𝓠𝓡𝓢𝓣𝓤𝓥𝓦𝓧𝓨𝓩",
             "𝓪𝓫𝓬𝓭𝓮𝓯𝓰𝓱𝓲𝓳𝓴𝓵𝓶𝓷𝓸𝓹𝓺𝓻𝓼𝓽𝓾𝓿𝔀𝔁𝔂𝔃")
FLIP = dict(zip(az, "ɐqɔpǝɟƃɥᴉɾʞlɯuodbɹsʇnʌʍxʎz"))
FLIP.update(dict(zip(AZ, "∀ᙠƆᗡƎℲ⅁HIᒋꓘ⅃WNOԀΌᴚS⊥∩ΛMX⅄Z")))
FLIP.update(dict(zip(DIG, "0ƖᄅƐㄣϛ9ㄥ86")))
for _k, _v in list(FLIP.items()):
    if _v not in FLIP and len(_v) == 1:
        FLIP[_v] = _k
FLIP.update({"?": "¿", "!": "¡", ".": "˙", ",": "'", "'": ",", '"': "„",
             "(": ")", ")": "(", "[": "]", "]": "[", "&": "⅋", "_": "‾"})

BOLD = m("𝗔𝗕𝗖𝗗𝗘𝗙𝗚𝗛𝗜𝗝𝗞𝗟𝗠𝗡𝗢𝗣𝗤𝗥𝗦𝗧𝗨𝗩𝗪𝗫𝗬𝗭",
         "𝗮𝗯𝗰𝗱𝗲𝗳𝗴𝗵𝗶𝗷𝗸𝗹𝗺𝗻𝗼𝗽𝗾𝗿𝘀𝘁𝘂𝘃𝘄𝘅𝘆𝘇",
         "𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵")
CIRCLED = m("ⒶⒷⒸⒹⒺⒻⒼⒽⒾⒿⓀⓁⓂⓃⓄⓅⓆⓇⓈⓉⓊⓋⓌⓍⓎⓏ",
            "ⓐⓑⓒⓓⓔⓕⓖⓗⓘⓙⓚⓛⓜⓝⓞⓟⓠⓡⓢⓣⓤⓥⓦⓧⓨⓩ")
CIRCLED.update(dict(zip(DIG, "⓪①②③④⑤⑥⑦⑧⑨")))

MAPS = {
    "smallCaps": SMALL_CAPS, "superscript": SUPER, "subscript": SUB,
    "gothic": GOTHIC, "gothicBold": GOTHIC_B, "italic": ITALIC,
    "italicBold": ITALIC_B, "italicSans": ITALIC_SANS,
    "script": SCRIPT, "scriptBold": SCRIPT_B, "flip": FLIP,
    "bold": BOLD, "circled": CIRCLED,
}

# style key -> (label, kind) kind: map | strike | glitch
STYLES = {
    "smallCaps": ("Small caps", "map"),
    "superscript": ("Superscript", "map"),
    "subscript": ("Subscript", "map"),
    "gothic": ("Gothic fraktur", "map"),
    "gothicBold": ("Bold gothic", "map"),
    "italic": ("Italic", "map"),
    "italicBold": ("Bold italic", "map"),
    "italicSans": ("Sans italic", "map"),
    "script": ("Cursive script", "map"),
    "scriptBold": ("Bold cursive", "map"),
    "flip": ("Upside down", "flip"),
    "strike": ("Strikethrough", "strike:\u0336"),
    "strikeDouble": ("Double strike", "strike:\u0336\u0336"),
    "strikeSlash": ("Slash strike", "strike:\u0338"),
    "glitchLight": ("Light glitch", "glitch:2"),
    "glitchMedium": ("Medium glitch", "glitch:5"),
    "glitchHeavy": ("Heavy glitch", "glitch:10"),
    "bold": ("Bold", "map"),
    "circled": ("Circled", "map"),
    "underline": ("Underline", "strike:\u0332"),
}

TOOL_STYLES = {
    "small-text-generator": ["smallCaps", "superscript", "subscript", "bold", "circled", "underline"],
    "tiny-text-generator": ["superscript", "subscript", "smallCaps"],
    "gothic-text-generator": ["gothic", "gothicBold"],
    "italic-text-generator": ["italic", "italicBold", "italicSans"],
    "strikethrough-text-generator": ["strike", "strikeDouble", "strikeSlash"],
    "superscript-generator": ["superscript", "smallCaps"],
    "subscript-generator": ["subscript", "superscript"],
    "cursive-text-generator": ["script", "scriptBold"],
    "upside-down-text-generator": ["flip"],
    "glitch-text-generator": ["glitchLight", "glitchMedium", "glitchHeavy"],
}

GLITCH_MARKS = [chr(c) for c in range(0x0300, 0x0370)]

def convert(text, style):
    label, kind = STYLES[style]
    if kind == "map":
        mp = MAPS[style]
        out = []
        for ch in unicodedata.normalize("NFD", text):
            out.append(mp.get(ch, ch))
        return "".join(out)
    if kind == "flip":
        return "".join(FLIP.get(ch, ch) for ch in reversed(text))
    if kind.startswith("strike:"):
        mark = kind.split(":", 1)[1]
        return "".join(ch + mark if ch != " " else " " for ch in text)
    if kind.startswith("glitch:"):
        n = int(kind.split(":")[1])
        out = []
        for i, ch in enumerate(text):
            out.append(ch)
            if ch != " ":
                for j in range(n):
                    out.append(GLITCH_MARKS[(i * 7 + j * 13) % len(GLITCH_MARKS)])
        return "".join(out)
    raise ValueError(style)

def esc(s):
    return html.escape(s, quote=True)

CSS = """
:root{--teal:#003b3f;--teal2:#06474c;--lime:#a3d977;--lime2:#8fce5a;--cream:#fefdf2;
--mint:#e3f2cf;--ink:#17201c;--muted:#4c5a53;--line:#dde5d2;--white:#fff;
--shadow:0 18px 44px rgba(0,59,63,.16)}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
html,body{overflow-x:hidden}
body{margin:0;font-family:Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
color:var(--ink);background:var(--cream);line-height:1.65;-webkit-font-smoothing:antialiased}
h1,h2,h3{font-family:Oswald,"Arial Narrow",Inter,sans-serif;text-transform:uppercase;
line-height:1.08;letter-spacing:.01em;margin:0 0 .5em;font-weight:600}
h1{font-size:clamp(2.4rem,6vw,4.2rem)}
h2{font-size:clamp(1.7rem,3.6vw,2.5rem);margin-top:1.6em}
h3{font-size:1.15rem}
p{margin:0 0 1em;max-width:72ch}
a{color:var(--teal2)}
.wrap{max-width:1180px;margin:0 auto;padding:0 22px}
header{background:var(--teal);position:sticky;top:0;z-index:110;
box-shadow:0 2px 18px rgba(0,59,63,.25)}
.nav{display:flex;align-items:center;gap:22px;padding:14px 22px;max-width:1180px;margin:0 auto}
.brand{display:flex;align-items:center;gap:12px;color:#fefdf2;text-decoration:none;flex:none;
font-family:Inter,system-ui,sans-serif;letter-spacing:-.02em;line-height:1}
.brand img{width:44px;height:44px;flex:none}
.brand-text{display:flex;flex-direction:column;gap:4px}
.brand-word{font-size:1.42rem;line-height:1;white-space:nowrap}
.brand-word b{font-weight:800}
.brand-word .lt{font-weight:300}
.brand-word .dot{color:var(--lime);font-weight:800}
.brand-tag{font-size:.56rem;font-weight:600;letter-spacing:.34em;text-transform:uppercase;color:#9fc7a8;white-space:nowrap}
.footer-brand{margin-bottom:20px}
.footer-brand img{width:52px;height:52px}
.footer-brand .brand-word{font-size:1.65rem}
.header-actions{display:flex;align-items:center;gap:9px;margin-left:auto}
.header-btn{display:inline-flex;align-items:center;justify-content:center;gap:7px;
min-height:40px;padding:8px 17px;border:1.5px solid rgba(255,255,255,.34);border-radius:999px;
background:rgba(255,255,255,.06);color:#eef7ea;text-decoration:none;font:inherit;
font-size:.93rem;font-weight:650;line-height:1;cursor:pointer;white-space:nowrap;
transition:background .22s,color .22s,border-color .22s,transform .22s}
.header-btn:hover{background:rgba(255,255,255,.14);border-color:rgba(255,255,255,.62);
color:#fff;transform:translateY(-1px)}
.header-btn:active{transform:translateY(0) scale(.97)}
.header-btn[aria-current="page"],.header-btn.is-active{background:var(--lime);
border-color:var(--lime);color:#0d2b12}
.header-btn svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2.2;
stroke-linecap:round;stroke-linejoin:round;flex:none}
.tools-menu{position:relative}
.tools-chevron{display:inline-block;font-size:.78rem;line-height:1;
transition:transform .25s cubic-bezier(.16,1,.3,1)}
.tools-menu.open .tools-chevron{transform:rotate(180deg)}
.tools-dropdown{position:absolute;top:calc(100% + 12px);right:0;z-index:80;width:318px;
max-height:min(680px,calc(100dvh - 96px));overflow:auto;padding:8px;
background:var(--cream);border:1px solid var(--line);border-radius:18px;
box-shadow:0 24px 54px rgba(0,59,63,.28);transform-origin:top right}
.tools-dropdown[hidden]{display:none}
.tools-menu.open .tools-dropdown{animation:menuIn .28s cubic-bezier(.16,1,.3,1) both}
@keyframes menuIn{from{opacity:0;transform:translateY(-8px) scale(.97)}
to{opacity:1;transform:none}}
.tools-dropdown a{display:flex;align-items:center;gap:12px;padding:10px 12px;
border-radius:12px;color:var(--ink);text-decoration:none;line-height:1.25;
transition:background .18s,transform .18s}
.tools-dropdown a:hover,.tools-dropdown a:focus-visible{background:var(--mint);
transform:translateX(3px)}
.tools-dropdown a[aria-current="page"]{background:var(--lime);color:#0d2b12}
.tools-dropdown .tool-no{flex:none;width:34px;height:34px;border-radius:50%;
display:grid;place-items:center;background:var(--teal);color:var(--lime);
font-family:Oswald,sans-serif;font-size:.82rem;font-weight:600}
.tools-dropdown a[aria-current="page"] .tool-no{background:#0d2b12}
.tools-dropdown .tool-name{display:block;font-weight:700}
.tools-dropdown .tool-styles{display:block;margin-top:2px;color:var(--muted);
font-size:.8rem;font-weight:500}
.tools-dropdown a[aria-current="page"] .tool-styles{color:#29452c}
.sr-only{position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;
overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
body.search-open{overflow:hidden}
.search-overlay{position:fixed;inset:0;z-index:120;padding:28px 18px;
background:rgba(0,35,38,.68);backdrop-filter:blur(5px)}
.search-overlay[hidden]{display:none}
.search-panel{width:min(700px,100%);max-height:calc(100dvh - 56px);overflow:auto;
margin:7vh auto 0;background:var(--cream);border:1px solid var(--line);
border-radius:24px;padding:26px;box-shadow:0 30px 80px rgba(0,35,38,.42);
animation:searchIn .34s cubic-bezier(.16,1,.3,1) both}
@keyframes searchIn{from{opacity:0;transform:translateY(18px) scale(.98)}
to{opacity:1;transform:none}}
.search-head{display:flex;align-items:flex-start;justify-content:space-between;gap:18px}
.search-head h2{margin:0;font-size:2rem;color:var(--teal)}
.search-head p{margin:5px 0 0;color:var(--muted)}
.search-close{flex:none;width:42px;height:42px;border:1.5px solid var(--line);
border-radius:50%;background:#fff;color:var(--teal);font:inherit;font-size:1.45rem;
line-height:1;cursor:pointer;transition:background .2s,transform .2s}
.search-close:hover{background:var(--mint);transform:rotate(90deg)}
.search-form{display:flex;gap:10px;margin-top:22px}
.search-input-wrap{position:relative;flex:1;min-width:0}
.search-input-wrap svg{position:absolute;left:17px;top:50%;width:21px;height:21px;
transform:translateY(-50%);fill:none;stroke:var(--muted);stroke-width:2.2;
stroke-linecap:round;stroke-linejoin:round;pointer-events:none}
.search-input{width:100%;min-height:56px;border:2px solid var(--line);border-radius:999px;
background:#fff;color:var(--ink);font:inherit;font-size:1.05rem;padding:13px 20px 13px 50px}
.search-input:focus{outline:3px solid var(--lime);border-color:var(--teal2)}
.search-submit{flex:none}
.search-status{margin:17px 2px 10px;color:var(--muted);font-size:.92rem}
.search-results{display:grid;gap:9px}
.search-result{display:block;padding:15px 17px;background:#fff;border:1.5px solid var(--line);
border-radius:16px;color:var(--ink);text-decoration:none;
transition:border-color .18s,background .18s,transform .18s,box-shadow .18s}
.search-result:hover,.search-result.active{border-color:var(--lime2);background:#f4fbe9;
transform:translateY(-2px);box-shadow:0 12px 26px rgba(0,59,63,.12)}
.search-result-top{display:flex;align-items:center;justify-content:space-between;gap:14px}
.search-result-title{font-weight:800;color:var(--teal)}
.search-result-category{flex:none;border-radius:999px;background:var(--mint);
color:var(--teal);padding:3px 10px;font-size:.72rem;font-weight:800;
letter-spacing:.07em;text-transform:uppercase}
.search-result-snippet{display:block;margin-top:5px;color:var(--muted);
font-size:.92rem;line-height:1.5}
.search-result mark{background:var(--lime);color:#0d2b12;border-radius:3px;padding:0 2px}
.search-empty{padding:22px;border:1.5px dashed #9db98a;border-radius:16px;
background:#fff;color:var(--muted);text-align:center}
.search-skeleton{height:74px;border:1.5px solid var(--line);border-radius:16px;background:linear-gradient(100deg,#fff 40%,#eef6e4 50%,#fff 60%);background-size:200% 100%;animation:searchShimmer 1.1s linear infinite}
@keyframes searchShimmer{to{background-position:-200% 0}}
.style-row .out:empty::before{content:"Type above to see this style";color:var(--muted);font-size:.95rem}
.search-hint{margin:16px 2px 0;color:var(--muted);font-size:.84rem}
.search-hint kbd{border:1px solid var(--line);border-bottom-width:2px;border-radius:5px;
background:#fff;padding:1px 6px;font-family:inherit;font-size:.8rem}
.btn{display:inline-flex;align-items:center;gap:9px;background:var(--lime);color:#0d2b12;
border:2px solid var(--lime);border-radius:999px;padding:12px 26px;font-weight:600;
text-decoration:none;cursor:pointer;font-size:1rem;transition:background .2s,transform .2s}
.btn .arr{transition:transform .2s}
.btn:hover{background:var(--lime2);transform:translateY(-1px)}
.btn:hover .arr{transform:translateX(4px)}
.btn.ghost{background:transparent;color:#fff;border-color:rgba(255,255,255,.75)}
.btn.ghost:hover{border-color:#fff;background:rgba(255,255,255,.08)}
.btn.small{padding:8px 20px;font-size:.92rem}
.hero{background:var(--teal);color:#fff;padding:74px 0 84px}
.hero .grid>*{min-width:0}
.hero .grid{display:grid;grid-template-columns:1.05fr .95fr;gap:54px;align-items:center}
.hero h1{color:#fff}
.hero h1 .lime{color:var(--lime)}
.hero .lead{color:#d9ead6;font-size:1.13rem;max-width:54ch}
.hero .cta{display:flex;gap:14px;flex-wrap:wrap;margin-top:28px}
.hero-photos{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;width:100%}
.hero-photos .photo{position:relative;display:block;border:0;border-radius:8px;aspect-ratio:1/1;height:auto;overflow:hidden;background:transparent;box-shadow:none;outline:0}
.hero-photos .photo img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform:scale(1.08);transition:transform 1s cubic-bezier(.22,.8,.3,1)}
.hero-photos .photo:hover img{transform:scale(1.14)}
.hero-photos .photo .sample{position:absolute;left:10px;bottom:10px;z-index:1;color:#fff;background:rgba(0,59,63,.78);border:0;box-shadow:none;border-radius:999px;padding:4px 12px;font-size:.92rem;max-width:88%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
/* Editorial type-specimen board: flat paper, crisp corners, solid offset block.
   No glow, gradient or shine - a printed proof sheet, not an AI mockup. */
.specimen{position:relative;background:#fffef8;color:var(--ink);border:2px solid #0d2b12;
border-radius:6px;padding:0;text-align:left;box-shadow:14px 14px 0 var(--lime);
transition:transform .35s cubic-bezier(.22,.8,.3,1),box-shadow .35s}
.specimen:hover{transform:translate(-3px,-3px);box-shadow:18px 18px 0 var(--lime)}
.specimen .board-head{display:flex;justify-content:space-between;align-items:center;gap:12px;
background:var(--teal);color:#fff;padding:13px 20px;border-bottom:2px solid #0d2b12;
font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.74rem;letter-spacing:.14em;text-transform:uppercase}
.specimen .board-head b{color:var(--lime);font-weight:700}
.specimen .big{font-family:Oswald,sans-serif;text-transform:uppercase;font-weight:600;
font-size:clamp(1.9rem,3.6vw,2.7rem);line-height:1.1;padding:20px 24px 4px;word-break:break-word}
.specimen .big small{display:block;font-family:Inter,sans-serif;text-transform:none;
font-size:.92rem;font-weight:500;color:var(--muted);letter-spacing:0;margin-top:8px;line-height:1.55}
.specimen .rows{margin:16px 24px 0;border-top:2px solid #0d2b12}
.specimen .rows div{display:flex;flex-wrap:wrap;min-width:0;align-items:baseline;gap:14px;padding:10px 2px;
border-bottom:1px solid var(--line);font-size:1.22rem;word-break:break-word;
transition:background .25s,padding-left .25s}
.specimen .rows div:hover{background:var(--mint);padding-left:10px}
.specimen .rows .idx{font-family:ui-monospace,Menlo,monospace;font-size:.72rem;color:#6db33f;font-weight:700}
.specimen .rows .lbl{margin-left:auto;flex:none;font-size:.7rem;font-weight:700;letter-spacing:.12em;
text-transform:uppercase;color:var(--muted)}
.specimen .board-foot{display:flex;gap:8px;flex-wrap:wrap;padding:14px 24px 18px}
.specimen .board-foot .ptag{background:transparent}
.eyebrow{display:inline-block;background:var(--teal);color:#fff;border-radius:999px;
padding:5px 16px;font-size:.78rem;font-weight:700;letter-spacing:.14em;
text-transform:uppercase;margin-bottom:18px}
section{padding:76px 0}
section.alt{background:#fff}
.two-tone .lime{color:#6db33f}
.split{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:start}
.toolcard{background:#fff;border:1px solid var(--line);border-radius:22px;
padding:30px;box-shadow:var(--shadow)}
.toolcard label{font-weight:700;display:block;margin-bottom:9px}
textarea{width:100%;min-height:96px;border:2px solid var(--line);border-radius:14px;
padding:15px 17px;font:inherit;font-size:1.12rem;background:var(--cream);resize:vertical}
textarea:focus{outline:3px solid var(--lime);border-color:var(--teal2)}
.tabs{display:flex;gap:8px;flex-wrap:wrap;margin:22px 0 6px}
.tab{border:1.5px solid #9db98a;background:#fff;color:var(--teal);border-radius:999px;
padding:7px 17px;font:inherit;font-size:.9rem;font-weight:600;cursor:pointer;
transition:background .25s,color .25s,transform .25s,box-shadow .25s,border-color .25s}
.tab:hover{background:var(--mint);border-color:var(--lime2);transform:translateY(-2px);
box-shadow:0 8px 18px rgba(120,190,70,.28)}
.tab:active{transform:translateY(0) scale(.97)}
.tab[aria-selected="true"]{background:var(--lime);color:#0d2b12;border-color:var(--lime);
box-shadow:0 10px 22px rgba(140,210,80,.4)}
.ptags{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0 4px}
.ptag{border:1.5px solid #7fae5f;color:var(--teal);background:rgba(255,255,255,.35);
border-radius:999px;padding:3px 13px;font-size:.78rem;font-weight:700;letter-spacing:.06em;
text-transform:uppercase;transition:background .25s,color .25s,transform .25s}
.numrow:hover .ptag,.card:hover .ptag{background:var(--lime);color:#0d2b12;transform:translateY(-2px)}
.style-row{display:flex;align-items:center;gap:16px;padding:17px 4px;
border-bottom:1px solid var(--line)}
.style-row .meta{min-width:150px}
.style-row .meta b{display:block;font-size:.95rem}
.style-row .meta span{color:var(--muted);font-size:.83rem}
.style-row .out{flex:1;font-size:1.32rem;word-break:break-word;line-height:1.55}
.style-row[data-style="superscript"] .out,.style-row[data-style="subscript"] .out{font-size:1.7rem}
.copy{flex:none}
.toolmeta{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:12px;color:var(--muted);font-size:.88rem}
.toolmeta .pill{border:1.5px solid #9db98a;border-radius:999px;padding:4px 13px;background:var(--mint);color:var(--teal);font-weight:600;transition:background .25s,transform .25s}
.toolmeta .pill:hover{background:var(--lime);transform:translateY(-2px)}
.toolmeta .pill.over{border-color:#c0392b;color:#c0392b;font-weight:700}
.toolmeta button{margin-left:auto}
.style-row .out{cursor:pointer}
.history{margin-top:18px;border-top:1px dashed var(--line);padding-top:14px}
.history h3{font-size:.95rem;margin:0 0 8px}
.history ul{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.history li{display:flex;gap:12px;align-items:center;justify-content:space-between;background:var(--cream);border:1px solid var(--line);border-radius:12px;padding:9px 14px;word-break:break-word}
.rows-list{display:grid;gap:18px;margin-top:34px}
.numrow{display:grid;grid-template-columns:56px 320px 1fr;gap:24px;align-items:start;
background:#cdeaa9;border:1px solid transparent;border-radius:14px;padding:18px 28px 18px 20px;text-decoration:none;
color:var(--ink);transition:transform .35s cubic-bezier(.22,.8,.3,1),box-shadow .35s}
/* Video rhythm: one parrot-green card, then one cream card, alternating. */
.numrow:nth-child(even){background:var(--cream);border-color:transparent;box-shadow:none}
.numrow:hover{transform:translateY(-4px);box-shadow:0 18px 38px rgba(0,59,63,.18)}
.numrow .no{align-self:start;padding-top:2px;font-family:Oswald,sans-serif;font-size:1.7rem;line-height:1;
font-weight:600;letter-spacing:.04em;color:var(--teal);transition:transform .4s ease}
.numrow:hover .no{transform:translateY(4px)}
.numrow .photo{position:relative;border:0;border-radius:8px;height:168px;align-self:start;overflow:hidden;background:transparent;box-shadow:none;outline:0}
.numrow .photo img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;
transform:scale(1.12);transition:transform 1s cubic-bezier(.22,.8,.3,1)}
.numrow.in .photo img{transform:scale(1)}
.numrow:hover .photo img{transform:scale(1.07)}
.numrow .photo::after{content:none}
.numrow .photo .sample{position:absolute;left:14px;bottom:12px;z-index:1;color:#fff;
background:rgba(0,59,63,.78);border:0;box-shadow:none;
border-radius:999px;padding:5px 14px;font-size:1rem;max-width:88%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.numrow h3{margin:0 0 7px;font-size:1.45rem;color:var(--teal);letter-spacing:.015em}
.numrow p{margin:0;color:#263b31;font-size:.94rem;line-height:1.55;max-width:58ch}
.numrow .ptag{border-color:#5f8f4e;background:transparent;color:#23402f;padding:2px 11px;font-size:.7rem}
.numrow .more{display:inline-flex;align-items:center;gap:8px;margin-top:15px;background:var(--teal);
color:#fff;border-radius:999px;padding:8px 20px;font-weight:600;font-size:.9rem;transition:background .25s,transform .25s}
.numrow:hover .more{background:#0d2b12;transform:translateY(-2px)}
.numrow .more .arr{transition:transform .25s}
.numrow:hover .more .arr{transform:translateX(4px)}
.numrow .ptag{transition:background .25s,color .25s,transform .3s cubic-bezier(.22,.8,.3,1)}
.numrow .ptag:nth-child(2){transition-delay:.05s}.numrow .ptag:nth-child(3){transition-delay:.1s}
.numrow .photo{clip-path:inset(0 0 0 0 round 8px);transition:clip-path .8s cubic-bezier(.22,.8,.3,1)}
.numrow .photo{clip-path:none}
.numrow h3{transition:transform .35s cubic-bezier(.22,.8,.3,1)}
.numrow:hover h3{transform:translateX(4px)}
.numrow.reveal{transform:translateY(34px) scale(.985)}
.numrow.reveal{opacity:1}.numrow.reveal.in{transform:none}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:22px;margin-top:40px}
.stat{border-top:3px solid var(--lime);padding-top:14px}
.stat b{font-family:Oswald,sans-serif;font-size:2.1rem;display:block;color:var(--teal)}
.stat span{color:var(--muted);font-size:.92rem}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-top:34px}
.card{background:var(--cream);border:1px solid var(--line);border-radius:18px;
padding:26px;text-decoration:none;color:var(--ink);transition:transform .2s,box-shadow .2s}
.card:hover{transform:translateY(-3px);box-shadow:var(--shadow)}
.card .sample{font-size:1.5rem;min-height:2.4em;word-break:break-word}
.card h3{margin:.4em 0 .3em}
.card p{color:var(--muted);margin:0}
.steps{counter-reset:step;list-style:none;padding:0;display:grid;gap:14px}
.steps li{background:#fff;border:1px solid var(--line);border-radius:14px;
padding:18px 20px 18px 66px;position:relative}
.steps li::before{counter-increment:step;content:counter(step);position:absolute;
left:18px;top:14px;width:34px;height:34px;border-radius:50%;background:var(--lime);
color:#0d2b12;font-weight:800;display:grid;place-items:center}
.example{background:var(--teal);color:#fff;border-radius:18px;padding:28px 30px;margin:26px 0}
.example .in{color:#cfe6cb}
.example .out{font-size:1.5rem;word-break:break-word}
.prose{max-width:840px}.prose p{margin:0 0 1em}.prose ul{margin:0 0 1.2em;padding-left:1.3em}.prose li{margin:0 0 .55em}.prose a{color:var(--teal);font-weight:600}.prose .example-line{font-size:1.25rem;background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 16px}
.faq details{background:#fff;border:1px solid var(--line);border-radius:14px;
padding:18px 22px;margin-bottom:12px}
.faq summary{font-weight:700;cursor:pointer;list-style:none}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";float:right;font-size:1.3rem;color:#6db33f}
.faq details[open] summary::after{content:"\\2212"}
.faq p{margin:12px 0 2px;color:var(--muted)}
.crumbs{font-size:.9rem;color:var(--muted);padding:20px 0 0}
.crumbs a{color:var(--muted)}
footer{background:var(--teal);color:#d9ead6;padding:64px 0 34px;margin-top:0}
footer .cols{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:40px}
footer h3{color:#fff}
footer a{color:#d9ead6;text-decoration:none}
footer a:hover{color:var(--lime)}
footer ul{list-style:none;padding:0;margin:0;display:grid;gap:9px}
.contact-btns{display:flex;gap:14px;margin:18px 0}
.contact-btns a{width:48px;height:48px;border-radius:50%;display:grid;place-items:center;
transition:transform .2s}
.contact-btns a:hover{transform:translateY(-3px)}
.contact-btns svg{width:24px;height:24px;fill:#fff}
.cb-mail{background:#2563eb}.cb-wa{background:#25d366}
.cb-call{background:#fff}.cb-call svg{fill:var(--teal)}
.foot-note{border-top:1px solid rgba(255,255,255,.18);margin-top:40px;padding-top:20px;
font-size:.9rem;color:#a9c4a6}
.dark{background:var(--teal);color:#eaf4e6}
.dark h2{color:#fff}.dark h2 .lime{color:var(--lime)}
.dark .eyebrow{background:var(--lime);color:#0d2b12}
.wide-panel{background:var(--cream);color:var(--ink);border-radius:20px;padding:38px 34px;
text-align:center;margin:30px 0 24px;overflow:hidden}
.wide-panel .big{font-size:clamp(1.6rem,3.6vw,2.6rem);line-height:1.55;word-break:break-word}
.trust-cards{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.trust-card{background:var(--cream);color:var(--ink);border-radius:18px;padding:26px;
transition:transform .3s,box-shadow .3s}
.trust-card:hover{transform:translateY(-4px);box-shadow:var(--shadow)}
.trust-card .dot{width:38px;height:38px;border-radius:50%;background:var(--lime);color:#0d2b12;
display:grid;place-items:center;font-weight:800;margin-bottom:14px}
.trust-card p{color:var(--muted);margin:0}
.reveal{opacity:0;transform:translateY(26px);transition:opacity .7s ease,transform .7s cubic-bezier(.22,.8,.3,1);transition-delay:var(--d,0s)}
.reveal.from-left{transform:translateX(-34px)}
.reveal.from-right{transform:translateX(34px)}
.reveal.in{opacity:1;transform:none}
.two-tone .lime{display:inline-block;transition:color .6s ease,transform .6s ease}
h2.reveal:not(.in) .lime{color:#9db98a;transform:translateY(6px)}
.eyebrow{transition:background .3s,color .3s,transform .3s}
section:hover .eyebrow{transform:translateY(-2px)}
.toast{position:fixed;left:50%;bottom:26px;transform:translate(-50%,80px);
background:var(--teal);color:#fff;padding:12px 26px;border-radius:999px;font-weight:600;
transition:transform .3s;z-index:99;box-shadow:var(--shadow)}
.toast.show{transform:translate(-50%,0)}

/* ===== Motion pass 2026-12-27 (video study) =====
   Start: hero pieces rise in sequence, photos clip-reveal, specimen
   slides in with its rows staggering. Scroll: headings shift colour,
   numbered cards slide from alternating sides while their photo
   un-clips and the sample pill pops, stats count up. Transform and
   opacity only; everything below is inert under reduced motion. */
@keyframes riseIn{from{opacity:0;transform:translateY(30px)}to{opacity:1;transform:none}}
@keyframes slideRight{from{opacity:0;transform:translateX(44px)}to{opacity:1;transform:none}}
@keyframes clipIn{from{clip-path:inset(0 100% 0 0 round 8px)}to{clip-path:inset(0 0 0 0 round 8px)}}
@keyframes clipInReverse{from{clip-path:inset(0 0 0 100% round 8px)}to{clip-path:inset(0 0 0 0 round 8px)}}
@keyframes popIn{from{opacity:0;transform:translateY(12px) scale(.92)}to{opacity:1;transform:none}}
@keyframes rowIn{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes navIn{from{opacity:0;transform:translateY(-14px)}to{opacity:1;transform:none}}
header{animation:navIn .6s cubic-bezier(.16,1,.3,1) both;transition:box-shadow .3s}
header.scrolled{box-shadow:0 10px 30px rgba(0,59,63,.38)}
.hero h1{animation:riseIn .85s cubic-bezier(.16,1,.3,1) .05s both}
.hero .lead{animation:riseIn .85s cubic-bezier(.16,1,.3,1) .2s both}
.hero .cta{animation:riseIn .85s cubic-bezier(.16,1,.3,1) .34s both}
.hero-photos .photo:nth-child(odd){animation:clipInReverse .95s cubic-bezier(.16,1,.3,1) both}
.hero-photos .photo:nth-child(even){animation:clipIn .95s cubic-bezier(.16,1,.3,1) both}
.hero-photos .photo:nth-child(1){animation-delay:.48s}
.hero-photos .photo:nth-child(2){animation-delay:.6s}
.hero-photos .photo:nth-child(3){animation-delay:.72s}
.hero-photos .photo:nth-child(4){animation-delay:.84s}
.hero-photos .photo img{transform:scale(1.18)}
.hero-photos .photo:hover img{transform:scale(1.24)}
.hero-photos .photo .sample{animation:popIn .55s cubic-bezier(.16,1,.3,1) both}
.hero-photos .photo:nth-child(1) .sample{animation-delay:.95s}
.hero-photos .photo:nth-child(2) .sample{animation-delay:1.07s}
.hero-photos .photo:nth-child(3) .sample{animation-delay:1.19s}
.specimen{animation:slideRight .95s cubic-bezier(.16,1,.3,1) .28s both}
.specimen .rows div{animation:riseIn .7s cubic-bezier(.16,1,.3,1) both}
.specimen .rows div:nth-child(1){animation-delay:.62s}
.specimen .rows div:nth-child(2){animation-delay:.74s}
.specimen .rows div:nth-child(3){animation-delay:.86s}
.specimen .rows div:nth-child(4){animation-delay:.98s}
.specimen .board-foot .ptag{animation:popIn .5s cubic-bezier(.16,1,.3,1) both}
.specimen .board-foot .ptag:nth-child(1){animation-delay:1.1s}
.specimen .board-foot .ptag:nth-child(2){animation-delay:1.2s}
.specimen .board-foot .ptag:nth-child(3){animation-delay:1.3s}
main>section:first-of-type .toolcard,main .crumbs+section .toolcard{animation:riseIn .8s cubic-bezier(.16,1,.3,1) .12s both}
/* Reveal: hidden state only when JS is present, so no-JS still reads. */
.reveal{opacity:1;transform:none}
.js .reveal{opacity:0;transform:translateY(34px) scale(.99);
transition:opacity .85s ease,transform .85s cubic-bezier(.16,1,.3,1);transition-delay:var(--d,0s)}
.js .reveal.from-left{transform:translateX(-44px)}
.js .reveal.from-right{transform:translateX(44px)}
.js .reveal.in{opacity:1;transform:none}
.js h2.reveal:not(.in) .lime{color:#9db98a;transform:translateY(8px)}
h2 .lime{transition:color .7s ease .15s,transform .7s cubic-bezier(.16,1,.3,1) .15s}
.js .eyebrow.reveal{transform:translateY(16px) scale(.94)}
/* Numbered cards: photo un-clips, pill pops, tags stagger on entry. */
.js .numrow.reveal{opacity:1}
.numrow .photo{clip-path:inset(0 0 0 0 round 8px);
transition:clip-path .95s cubic-bezier(.16,1,.3,1) .12s}
.js .numrow.reveal.from-left:not(.in) .photo{clip-path:inset(0 0 0 100% round 8px)}
.js .numrow.reveal.from-right:not(.in) .photo{clip-path:inset(0 100% 0 0 round 8px)}
.numrow .photo img{transform:scale(1.16);transition:transform 1.1s cubic-bezier(.16,1,.3,1) .12s}
.numrow.in .photo img{transform:scale(1)}
.numrow:hover .photo img{transform:scale(1.07);transition-delay:0s}
.numrow .photo .sample{transition:opacity .5s ease .5s,transform .55s cubic-bezier(.16,1,.3,1) .5s}
.js .numrow.reveal:not(.in) .photo .sample{opacity:0;transform:translateY(14px) scale(.92)}
.numrow .no{transition:transform .5s cubic-bezier(.16,1,.3,1)}
.js .numrow.reveal:not(.in) .no{transform:translateY(16px)}
.numrow.in .ptag{transition-delay:calc(var(--d,0s) + .35s)}
.numrow:hover .ptag{transition-delay:0s}
/* Stats, trust dots, wide panel */
.stat{position:relative;border-top:0;padding-top:17px}
.stat::before{content:"";position:absolute;top:0;left:0;height:3px;width:100%;
background:var(--lime);transform-origin:left;transition:transform .9s cubic-bezier(.16,1,.3,1) var(--d,0s)}
.js .stat.reveal:not(.in)::before{transform:scaleX(0)}
.trust-card .dot{transition:transform .55s cubic-bezier(.16,1,.3,1) .25s}
.js .trust-card.reveal:not(.in) .dot{transform:scale(0) rotate(-40deg)}
.wide-panel .big{transition:opacity .8s ease .2s,transform .8s cubic-bezier(.16,1,.3,1) .2s}
.js .wide-panel.reveal:not(.in) .big{opacity:0;transform:translateY(22px) scale(.97)}
/* Tool micro-motion: tab switches cascade rows, presses compress. */
.style-row.row-in{animation:rowIn .45s cubic-bezier(.16,1,.3,1) both}
.btn:active{transform:translateY(0) scale(.96)}
.copy:active{transform:scale(.94)}
.toast{transition:transform .45s cubic-bezier(.16,1.4,.3,1)}
/* FAQ: answer fades in, plus rotates into a cross. */
.faq summary::after{transition:transform .35s cubic-bezier(.16,1,.3,1)}
.faq details[open] summary::after{content:"+";transform:rotate(45deg)}
.faq details[open] p{animation:rowIn .4s cubic-bezier(.16,1,.3,1) both}
.steps li{transition:transform .3s cubic-bezier(.16,1,.3,1),box-shadow .3s}
.steps li:hover{transform:translateX(6px);box-shadow:0 12px 28px rgba(0,59,63,.12)}
a:focus-visible,button:focus-visible,summary:focus-visible{outline:3px solid var(--lime2);outline-offset:3px}
@media(max-width:860px){
 header{position:relative;z-index:110}
 .nav{flex-wrap:wrap;gap:10px;padding:12px 16px}
 .brand{gap:9px}
 .brand img{width:38px;height:38px}
 .brand-word{font-size:1.2rem}
 .brand-tag{font-size:.5rem;letter-spacing:.28em}
 .header-actions{gap:7px}
 .header-btn{min-height:38px;padding:7px 12px;font-size:.88rem}
 .search-open .search-label{display:none}
 .search-open{width:40px;padding:7px}
 .tools-dropdown{width:min(318px,calc(100vw - 24px));
 max-height:calc(100dvh - 96px)}
 .tools-dropdown a{padding:9px 11px;gap:10px}
 .tools-dropdown .tool-no{width:30px;height:30px}
 .tools-dropdown .tool-styles{font-size:.76rem}
 .search-overlay{padding:12px}
 .search-panel{margin:0 auto;max-height:calc(100dvh - 24px);padding:20px 16px;
 border-radius:20px}
 .search-head h2{font-size:1.65rem}
 .search-form{gap:8px}
 .search-input{min-height:52px;font-size:1rem;padding-left:46px}
 .search-submit{padding:10px 17px}
 .search-result{padding:13px 14px}
 .hero{padding:48px 0 56px}
 .hero .grid,.split{grid-template-columns:1fr}
 .hero{padding:44px 0 56px}.hero .grid>*{min-width:0}.specimen{min-width:0}
 .specimen .board-head{flex-wrap:wrap}.hero .lead{max-width:none}.hero h1{font-size:2.35rem}
 .hero .cta .btn{padding:11px 20px}
 section{padding:52px 0}
 .cards{grid-template-columns:1fr}
 .stats{grid-template-columns:repeat(2,1fr)}
 .numrow{grid-template-columns:34px 1fr;padding:16px}.numrow .photo{grid-column:2}.numrow .body{grid-column:2}
 .numrow .photo{height:148px}
 .trust-cards{grid-template-columns:1fr}
 .style-row{flex-wrap:wrap}
 .style-row .meta{min-width:0;width:100%}
 footer .cols{grid-template-columns:1fr}
 .specimen{box-shadow:9px 9px 0 var(--lime)}
 .hero-photos{gap:10px}
 .specimen .big{padding:22px 18px 4px}.specimen .rows{margin:14px 18px 0}
 .specimen .board-foot{padding:14px 18px 16px}
}
@media(prefers-reduced-motion:reduce){
 *{transition:none!important;animation:none!important}
 .reveal{opacity:1;transform:none}
 html{scroll-behavior:auto}
}
"""

def js_engine():
    maps = json.dumps(MAPS, ensure_ascii=False)
    styles = json.dumps({k: v[1] for k, v in STYLES.items()}, ensure_ascii=False)
    return """// Text conversion engine. Runs entirely in the browser.
const MAPS = %s;
const STYLE_KIND = %s;
const GLITCH_MARKS = Array.from({length: 0x70}, (_, i) => String.fromCodePoint(0x300 + i));
function convertText(text, style) {
  const kind = STYLE_KIND[style];
  if (kind === "map") {
    const mp = MAPS[style];
    return [...text.normalize("NFD")].map(ch => mp[ch] || ch).join("");
  }
  if (kind === "flip") {
    const mp = MAPS.flip;
    return [...text].reverse().map(ch => mp[ch] || ch).join("");
  }
  if (kind.startsWith("strike:")) {
    const mark = kind.slice(7);
    return [...text].map(ch => ch === " " ? " " : ch + mark).join("");
  }
  if (kind.startsWith("glitch:")) {
    const n = parseInt(kind.slice(7), 10);
    let out = "";
    [...text].forEach((ch, i) => {
      out += ch;
      if (ch !== " ") for (let j = 0; j < n; j++)
        out += GLITCH_MARKS[(i * 7 + j * 13) %% GLITCH_MARKS.length];
    });
    return out;
  }
  return text;
}
const REVERSE = {};
Object.values(MAPS).forEach(mp => Object.entries(mp).forEach(([k, v]) => {
  if (!(v in REVERSE) && /^[A-Za-z0-9]$/.test(k) && !/^[A-Za-z0-9]$/.test(v)) REVERSE[v] = k;
}));
function unstyleText(text) {
  return [...text].filter(ch => !/[\u0300-\u036f]/.test(ch))
    .map(ch => REVERSE[ch] || ch).join("");
}
if (typeof module !== "undefined") module.exports = { convertText, unstyleText };
""" % (maps, styles)

TOOL_JS = """
function saveHistory(text) {
  try {
    var h = JSON.parse(localStorage.getItem("smalltext-history") || "[]");
    h = [text].concat(h.filter(function (x) { return x !== text; })).slice(0, 10);
    localStorage.setItem("smalltext-history", JSON.stringify(h));
  } catch (e) {}
  renderHistory();
}
function renderHistory() {
  document.querySelectorAll("[data-history]").forEach(function (box) {
    var h = [];
    try { h = JSON.parse(localStorage.getItem("smalltext-history") || "[]"); } catch (e) {}
    box.hidden = !h.length;
    var ul = box.querySelector("ul"); ul.innerHTML = "";
    h.forEach(function (text) {
      var li = document.createElement("li");
      var span = document.createElement("span"); span.textContent = text;
      var btn = document.createElement("button");
      btn.className = "btn small"; btn.type = "button"; btn.textContent = "Copy";
      btn.setAttribute("data-copy-text", text);
      li.appendChild(span); li.appendChild(btn); ul.appendChild(li);
    });
  });
}
document.querySelectorAll("[data-tool]").forEach(function (root) {
  var input = root.querySelector("textarea");
  var rows = root.querySelectorAll(".style-row");
  try {
    var saved = sessionStorage.getItem("smalltext-input");
    if (saved) input.value = saved;
  } catch (e) {}
  function render() {
    var text = input.value;
    try { sessionStorage.setItem("smalltext-input", text); } catch (e) {}
    rows.forEach(function (row) {
      row.querySelector(".out").textContent =
        convertText(text, row.getAttribute("data-style"));
    });
    var n = [...text].length;
    root.querySelectorAll("[data-count]").forEach(function (el) {
      el.textContent = n + " characters";
    });
    root.querySelectorAll("[data-limit]").forEach(function (el) {
      var left = parseInt(el.getAttribute("data-limit"), 10) - n;
      el.textContent = el.getAttribute("data-name") + ": " + left + " left";
      el.classList.toggle("over", left < 0);
    });
  }
  input.addEventListener("input", render);
  render();
  var clear = root.querySelector("[data-clear]");
  if (clear) clear.addEventListener("click", function () {
    input.value = ""; render(); input.focus();
  });
  var unstyle = root.querySelector("[data-unstyle]");
  if (unstyle) unstyle.addEventListener("click", function () {
    input.value = unstyleText(input.value); render(); input.focus();
  });
  root.querySelectorAll(".tab").forEach(function (tab) {
    tab.addEventListener("click", function () {
      root.querySelectorAll(".tab").forEach(function (t) {
        t.setAttribute("aria-selected", t === tab ? "true" : "false");
      });
      var want = tab.getAttribute("data-filter");
      var shown = 0;
      rows.forEach(function (row) {
        var show = want === "all" || row.getAttribute("data-style") === want;
        row.style.display = show ? "" : "none";
        if (show) {
          row.classList.remove("row-in");
          void row.offsetWidth;
          row.style.animationDelay = (shown++ * 0.07) + "s";
          row.classList.add("row-in");
        }
      });
    });
  });
  rows.forEach(function (row) {
    row.querySelector(".out").addEventListener("click", function () {
      row.querySelector("[data-copy]").click();
    });
  });
});
document.addEventListener("click", function (ev) {
  var btn = ev.target.closest("[data-copy],[data-copy-text]");
  if (!btn) return;
  var row = btn.closest(".style-row");
  var text = btn.getAttribute("data-copy-text") ||
    (row ? row.querySelector(".out").textContent : btn.getAttribute("data-copy"));
  if (!text) return;
  function done() {
    var toast = document.querySelector(".toast");
    toast.textContent = "Copied to clipboard";
    toast.classList.add("show");
    setTimeout(function () { toast.classList.remove("show"); }, 1800);
    var old = btn.textContent; btn.textContent = "Copied";
    setTimeout(function () { btn.textContent = old; }, 1800);
    saveHistory(text);
  }
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(done, function () { fallback(); });
  } else { fallback(); }
  function fallback() {
    var ta = document.createElement("textarea");
    ta.value = text; document.body.appendChild(ta);
    ta.select(); document.execCommand("copy"); ta.remove(); done();
  }
});
document.querySelectorAll("[data-history-clear]").forEach(function (btn) {
  btn.addEventListener("click", function () {
    try { localStorage.removeItem("smalltext-history"); } catch (e) {}
    renderHistory();
  });
});
renderHistory();
function countUp(el) {
  var target = parseInt(el.getAttribute("data-countup"), 10);
  var suffix = el.getAttribute("data-suffix") || "";
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    el.textContent = target + suffix; return;
  }
  var start = null;
  function step(ts) {
    if (!start) start = ts;
    var k = Math.min((ts - start) / 1100, 1);
    el.textContent = Math.round(target * (1 - Math.pow(1 - k, 3))) + suffix;
    if (k < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}
var io = "IntersectionObserver" in window ? new IntersectionObserver(function (es) {
  es.forEach(function (e) {
    if (e.isIntersecting) {
      e.target.classList.add("in");
      e.target.querySelectorAll("[data-countup]").forEach(countUp);
      if (e.target.hasAttribute("data-countup")) countUp(e.target);
      io.unobserve(e.target);
    }
  });
}, { threshold: 0.08, rootMargin: '0px 0px -6% 0px' }) : null;
document.querySelectorAll("[data-countup]").forEach(function (el) {
  el.classList.add("reveal");
});
document.querySelectorAll(
  ".eyebrow,.steps li,.faq details,.stat,.example"
).forEach(function (el) {
  if (el.classList.contains("reveal")) return;
  var sibs = el.parentElement ? Array.prototype.indexOf.call(
    el.parentElement.children, el) : 0;
  el.style.setProperty("--d", Math.min(sibs, 5) * 0.09 + "s");
  if (el.getBoundingClientRect().top > window.innerHeight * 0.92) {
    el.classList.add("reveal");
  }
});
document.querySelectorAll(".reveal").forEach(function (el) {
  if (io) io.observe(el); else el.classList.add("in");
});
var headerEl = document.querySelector("header");
if (headerEl) {
  var onScroll = function () {
    headerEl.classList.toggle("scrolled", window.scrollY > 24);
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();
}
var consent = document.querySelector("[data-consent]");
if (consent) {
  if (!localStorage.getItem("smalltext-cookie-consent")) consent.hidden = false;
  consent.querySelector("button").addEventListener("click", function () {
    localStorage.setItem("smalltext-cookie-consent", "ok");
    consent.hidden = true;
  });
}
"""


HEADER_JS = r"""
// Header navigation and site search. The search index is generated at
// build time from every published page, then ranked here in the browser.
const SEARCH_SYNONYMS = {
  tiny: ["small", "superscript", "subscript"],
  small: ["tiny", "caps"],
  blackletter: ["gothic", "fraktur"],
  fraktur: ["gothic", "blackletter"],
  script: ["cursive"],
  handwriting: ["cursive", "script"],
  slant: ["italic"],
  slanted: ["italic"],
  cross: ["strikethrough"],
  crossed: ["strikethrough"],
  strike: ["strikethrough"],
  raised: ["superscript"],
  exponent: ["superscript"],
  lowered: ["subscript"],
  formula: ["subscript", "superscript"],
  chemistry: ["subscript"],
  flip: ["upside", "down"],
  flipped: ["upside", "down"],
  rotated: ["upside", "down"],
  zalgo: ["glitch"],
  corrupt: ["glitch"],
  corrupted: ["glitch"],
  bio: ["username", "caption"],
  username: ["bio", "name"]
};
const SEARCH_STOPWORDS = new Set([
  "a", "an", "and", "are", "can", "do", "for", "how", "i", "in", "is",
  "me", "my", "of", "on", "or", "the", "to", "what", "with"
]);

function normalizeSearchText(value) {
  return String(value || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/&/g, " and ")
    .replace(/[^a-z0-9]+/g, " ")
    .trim()
    .replace(/\s+/g, " ");
}

function searchTokens(query) {
  return [...new Set(normalizeSearchText(query).split(" ")
    .filter(token => token && !SEARCH_STOPWORDS.has(token)))];
}

function editDistance(a, b) {
  if (Math.abs(a.length - b.length) > 2) return 99;
  const row = Array.from({length: b.length + 1}, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    let previous = row[0];
    row[0] = i;
    for (let j = 1; j <= b.length; j++) {
      const old = row[j];
      row[j] = Math.min(
        row[j] + 1,
        row[j - 1] + 1,
        previous + (a[i - 1] === b[j - 1] ? 0 : 1)
      );
      previous = old;
    }
  }
  return row[b.length];
}

function wordList(value) {
  return normalizeSearchText(value).split(" ").filter(Boolean);
}

function tokenFieldScore(token, value, exactScore) {
  const words = wordList(value);
  if (words.includes(token)) return exactScore;
  if (words.some(word => word.startsWith(token))) return exactScore * 0.72;
  if (normalizeSearchText(value).includes(token)) return exactScore * 0.45;
  return 0;
}

function scoreSearchEntry(entry, query) {
  const phrase = normalizeSearchText(query);
  const tokens = searchTokens(query);
  if (!phrase || !tokens.length) return 0;
  const title = normalizeSearchText(entry.title);
  const keywords = normalizeSearchText((entry.keywords || []).join(" "));
  const category = normalizeSearchText(entry.category);
  const description = normalizeSearchText(entry.description);
  const headings = normalizeSearchText((entry.headings || []).join(" "));
  const body = normalizeSearchText(entry.body);
  let score = 0;
  if (title === phrase) score += 140;
  else if (title.includes(phrase)) score += 90;
  if (keywords.includes(phrase)) score += 58;
  if (description.includes(phrase)) score += 36;
  if (headings.includes(phrase)) score += 32;
  if (body.includes(phrase)) score += 20;

  tokens.forEach(token => {
    score += tokenFieldScore(token, title, 34);
    score += tokenFieldScore(token, keywords, 20);
    score += tokenFieldScore(token, category, 12);
    score += tokenFieldScore(token, description, 11);
    score += tokenFieldScore(token, headings, 10);
    const occurrences = body.split(token).length - 1;
    score += Math.min(occurrences, 6) * 2;

    (SEARCH_SYNONYMS[token] || []).forEach(synonym => {
      score += tokenFieldScore(synonym, title, 15);
      score += tokenFieldScore(synonym, keywords, 9);
      score += tokenFieldScore(synonym, description, 5);
    });

    if (token.length >= 4) {
      const candidates = [...wordList(title), ...wordList(keywords)];
      const fuzzy = candidates.some(word =>
        editDistance(token, word) <= (token.length > 6 ? 2 : 1));
      if (fuzzy) score += 24;
    }
  });
  if (entry.category === "Tool") score += 4;
  return score;
}

function searchEntries(entries, query, limit = 8) {
  const clean = String(query || "").trim();
  if (!clean) {
    return entries.filter(entry => entry.category === "Tool").slice(0, 10)
      .map(entry => ({...entry, score: 0}));
  }
  const ranked = entries
    .map(entry => ({...entry, score: scoreSearchEntry(entry, clean)}))
    .filter(entry => entry.score > 0)
    .sort((a, b) => b.score - a.score ||
      String(a.title).localeCompare(String(b.title)));
  if (!ranked.length || ranked[0].score < 20) return [];
  const cutoff = Math.max(20, ranked[0].score * 0.2);
  return ranked.filter(entry => entry.score >= cutoff).slice(0, limit);
}

function makeSearchSnippet(entry, query) {
  const tokens = searchTokens(query);
  const description = String(entry.description || "");
  const body = String(entry.body || "");
  const normalizedDescription = normalizeSearchText(description);
  if (!tokens.length || tokens.some(token => normalizedDescription.includes(token))) {
    return description;
  }
  const normalizedBody = normalizeSearchText(body);
  let index = -1;
  tokens.forEach(token => {
    const found = normalizedBody.indexOf(token);
    if (found >= 0 && (index < 0 || found < index)) index = found;
  });
  if (index < 0) return description;
  const start = Math.max(0, index - 72);
  const end = Math.min(body.length, index + 150);
  return (start ? "…" : "") + body.slice(start, end).trim() +
    (end < body.length ? "…" : "");
}

if (typeof module !== "undefined") {
  module.exports = {
    normalizeSearchText, searchTokens, scoreSearchEntry,
    searchEntries, makeSearchSnippet
  };
}

if (typeof document !== "undefined") {
  const header = document.querySelector("[data-site-header]");
  const toolsMenu = document.querySelector("[data-tools-menu]");
  const toolsButton = document.querySelector("[data-tools-button]");
  const toolsDropdown = document.querySelector("[data-tools-dropdown]");
  const searchOpen = document.querySelector("[data-search-open]");
  const searchOverlay = document.querySelector("[data-search-overlay]");
  const searchPanel = document.querySelector("[data-search-panel]");
  const searchForm = document.querySelector("[data-search-form]");
  const searchInput = document.querySelector("[data-search-input]");
  const searchResults = document.querySelector("[data-search-results]");
  const searchStatus = document.querySelector("[data-search-status]");
  const searchClose = document.querySelector("[data-search-close]");
  const root = header ? (header.getAttribute("data-root") || "./") : "./";
  const indexUrl = header ? header.getAttribute("data-search-index") : "";
  let indexPromise = null;
  let activeIndex = -1;
  let currentResults = [];
  let lastFocused = null;
  let searchTimer = null;

  function setToolsOpen(open) {
    if (!toolsMenu || !toolsButton || !toolsDropdown) return;
    toolsMenu.classList.toggle("open", open);
    toolsButton.setAttribute("aria-expanded", open ? "true" : "false");
    toolsDropdown.hidden = !open;
  }

  if (toolsButton && toolsDropdown) {
    toolsButton.addEventListener("click", event => {
      event.stopPropagation();
      setToolsOpen(toolsDropdown.hidden);
    });
    toolsDropdown.addEventListener("click", event => {
      if (event.target.closest("a")) setToolsOpen(false);
    });
    document.addEventListener("click", event => {
      if (!toolsMenu.contains(event.target)) setToolsOpen(false);
    });
    toolsMenu.addEventListener("keydown", event => {
      if (event.key === "Escape") {
        setToolsOpen(false);
        toolsButton.focus();
      }
      if (event.key === "ArrowDown" && event.target === toolsButton) {
        event.preventDefault();
        setToolsOpen(true);
        const first = toolsDropdown.querySelector("a");
        if (first) first.focus();
      }
    });
  }

  function fallbackEntries() {
    if (!toolsDropdown) return [];
    return [...toolsDropdown.querySelectorAll("a")].map(link => {
      const name = link.querySelector(".tool-name");
      const title = name ? name.textContent.trim() : link.textContent.trim();
      let url = link.getAttribute("href") || "";
      if (url.startsWith(root)) url = url.slice(root.length);
      return {
        title, url, category: "Tool",
        description: "Open this free copy-and-paste text tool.",
        keywords: [title], headings: [], body: title
      };
    });
  }

  function loadSearchIndex() {
    if (indexPromise) return indexPromise;
    if (!indexUrl || typeof fetch !== "function") {
      indexPromise = Promise.resolve(fallbackEntries());
      return indexPromise;
    }
    indexPromise = fetch(indexUrl, {credentials: "same-origin"})
      .then(response => {
        if (!response.ok) throw new Error("Search index unavailable");
        return response.json();
      })
      .then(data => Array.isArray(data.entries) ? data.entries : fallbackEntries())
      .catch(() => fallbackEntries());
    return indexPromise;
  }

  function appendHighlighted(parent, text, query) {
    const tokens = searchTokens(query).filter(token => token.length >= 2)
      .sort((a, b) => b.length - a.length);
    if (!tokens.length) {
      parent.textContent = text;
      return;
    }
    const pattern = new RegExp("(" + tokens.map(token =>
      token.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|") + ")", "ig");
    let last = 0;
    String(text).replace(pattern, (match, _group, offset) => {
      if (offset > last) parent.append(document.createTextNode(text.slice(last, offset)));
      const mark = document.createElement("mark");
      mark.textContent = match;
      parent.append(mark);
      last = offset + match.length;
      return match;
    });
    if (last < text.length) parent.append(document.createTextNode(text.slice(last)));
  }

  function setActive(index) {
    const links = [...searchResults.querySelectorAll(".search-result")];
    if (!links.length) {
      activeIndex = -1;
      searchInput.removeAttribute("aria-activedescendant");
      return;
    }
    activeIndex = (index + links.length) % links.length;
    links.forEach((link, i) => {
      link.classList.toggle("active", i === activeIndex);
      link.setAttribute("aria-selected", i === activeIndex ? "true" : "false");
    });
    searchInput.setAttribute("aria-activedescendant", links[activeIndex].id);
    links[activeIndex].scrollIntoView({block: "nearest"});
  }

  function renderSearch(entries, query) {
    currentResults = searchEntries(entries, query, query.trim() ? 8 : 10);
    searchResults.innerHTML = "";
    activeIndex = -1;
    if (!query.trim()) {
      searchStatus.textContent = "Browse all 10 tools, or type to search every page.";
    } else if (currentResults.length) {
      searchStatus.textContent = currentResults.length +
        (currentResults.length === 1 ? " result" : " results") +
        " for “" + query.trim() + "”";
    } else {
      searchStatus.textContent = "No results for “" + query.trim() + "”.";
    }
    if (!currentResults.length) {
      const empty = document.createElement("div");
      empty.className = "search-empty";
      empty.textContent = "Try “gothic”, “tiny”, “cursive”, “H2O” or “zalgo”.";
      searchResults.append(empty);
      return;
    }
    currentResults.forEach((entry, i) => {
      const link = document.createElement("a");
      link.className = "search-result";
      link.id = "site-search-result-" + i;
      link.href = root + (entry.url || "");
      link.setAttribute("role", "option");
      link.setAttribute("aria-selected", "false");
      const top = document.createElement("span");
      top.className = "search-result-top";
      const title = document.createElement("span");
      title.className = "search-result-title";
      appendHighlighted(title, entry.title, query);
      const category = document.createElement("span");
      category.className = "search-result-category";
      category.textContent = entry.category || "Page";
      top.append(title, category);
      const snippet = document.createElement("span");
      snippet.className = "search-result-snippet";
      appendHighlighted(snippet, makeSearchSnippet(entry, query), query);
      link.append(top, snippet);
      link.addEventListener("mouseenter", () => setActive(i));
      searchResults.append(link);
    });
    if (query.trim()) setActive(0);
  }

  function runSearch() {
    const query = searchInput.value;
    searchStatus.textContent = "Searching…";
    if (!indexPromise) {
      searchResults.setAttribute("aria-busy", "true");
      searchResults.innerHTML =
        '<div class="search-skeleton"></div><div class="search-skeleton"></div><div class="search-skeleton"></div>';
    }
    loadSearchIndex().then(entries => {
      searchResults.removeAttribute("aria-busy");
      if (searchOverlay.hidden) return;
      renderSearch(entries, query);
    });
  }

  function openSearch(initialQuery) {
    if (!searchOverlay || !searchInput) return;
    setToolsOpen(false);
    lastFocused = document.activeElement;
    searchOverlay.hidden = false;
    document.body.classList.add("search-open");
    if (searchOpen) searchOpen.setAttribute("aria-expanded", "true");
    if (typeof initialQuery === "string") searchInput.value = initialQuery;
    runSearch();
    window.setTimeout(() => {
      searchInput.focus();
      searchInput.select();
    }, 30);
  }

  function closeSearch() {
    if (!searchOverlay || searchOverlay.hidden) return;
    searchOverlay.hidden = true;
    document.body.classList.remove("search-open");
    if (searchOpen) searchOpen.setAttribute("aria-expanded", "false");
    if (lastFocused && typeof lastFocused.focus === "function") lastFocused.focus();
  }

  if (searchOpen) searchOpen.addEventListener("click", () => openSearch());
  if (searchClose) searchClose.addEventListener("click", closeSearch);
  if (searchOverlay) {
    searchOverlay.addEventListener("click", event => {
      if (event.target === searchOverlay) closeSearch();
    });
  }
  if (searchInput) {
    searchInput.addEventListener("input", () => {
      window.clearTimeout(searchTimer);
      searchTimer = window.setTimeout(runSearch, 70);
    });
    searchInput.addEventListener("keydown", event => {
      if (event.key === "ArrowDown") {
        event.preventDefault();
        setActive(activeIndex + 1);
      } else if (event.key === "ArrowUp") {
        event.preventDefault();
        setActive(activeIndex - 1);
      }
    });
  }
  if (searchForm) {
    searchForm.addEventListener("submit", event => {
      event.preventDefault();
      const links = searchResults.querySelectorAll(".search-result");
      const target = links[activeIndex >= 0 ? activeIndex : 0];
      if (target) window.location.href = target.href;
      else runSearch();
    });
  }
  document.addEventListener("keydown", event => {
    const target = event.target;
    const typing = target && (target.matches("input, textarea, select") ||
      target.isContentEditable);
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      openSearch();
    } else if (event.key === "/" && !typing) {
      event.preventDefault();
      openSearch();
    } else if (event.key === "Escape" && searchOverlay && !searchOverlay.hidden) {
      closeSearch();
    } else if (event.key === "Tab" && searchOverlay && !searchOverlay.hidden &&
               searchPanel) {
      const focusable = [...searchPanel.querySelectorAll(
        "button, input, a[href]")].filter(el => !el.disabled && el.offsetParent);
      if (!focusable.length) return;
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }
  });

  const initialQuery = new URLSearchParams(window.location.search).get("q");
  if (initialQuery) openSearch(initialQuery);
}
"""

SVG_MAIL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5zm2.3.3L12 11l7.7-5.7H4.3zM20 7.2l-8 5.9-8-5.9V19h16V7.2z"/></svg>'
SVG_WA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.2 14.2c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.4-.7-2.9-1.2-4.7-4.1-4.9-4.3-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.9 2.1c.1.2.1.4 0 .6l-.4.6-.4.5c-.1.1-.3.3-.1.6.2.3.8 1.4 1.8 2.2 1.2 1.1 2.3 1.5 2.6 1.6.3.1.5.1.7-.1l1-1.2c.2-.3.4-.2.7-.1l2.1 1c.3.2.5.3.6.4 0 .1 0 .7-.2 1.2z"/></svg>'
SVG_CALL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15.9 15.9 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.24 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.6a1 1 0 0 1-.25 1l-2.22 2.2z"/></svg>'

def contact_btns():
    return ('<div class="contact-btns">'
            f'<a class="cb-mail" href="{MAIL}" aria-label="Email us">{SVG_MAIL}</a>'
            f'<a class="cb-wa" href="{WA}" aria-label="WhatsApp us" target="_blank" rel="noopener">{SVG_WA}</a>'
            f'<a class="cb-call" href="{TEL}" aria-label="Call us">{SVG_CALL}</a></div>')

SVG_SEARCH = ('<svg viewBox="0 0 24 24" aria-hidden="true">'
              '<circle cx="11" cy="11" r="7"></circle>'
              '<path d="m20 20-3.8-3.8"></path></svg>')

def header(prefix, current=""):
    root = prefix or "./"
    tool_links = []
    for i, tool in enumerate(TOOLS, 1):
        href = f"{prefix}{tool['slug']}/"
        current_attr = (' aria-current="page"'
                        if current == tool["slug"] + "/" else "")
        styles = ", ".join(STYLES[s][0] for s in TOOL_STYLES[tool["slug"]])
        tool_links.append(
            f'<a href="{href}" role="menuitem"{current_attr}>'
            f'<span class="tool-no">{i:02d}</span>'
            f'<span><span class="tool-name">{esc(tool["name"])}</span>'
            f'<span class="tool-styles">{esc(styles)}</span></span></a>')
    home_btn = "" if not current else f'<a class="header-btn" href="{prefix}./">Home</a>' 
    tools_active = " is-active" if any(
        current == tool["slug"] + "/" for tool in TOOLS) else ""
    return f"""<header data-site-header data-root="{root}"
data-search-index="{prefix}assets/search-index.json?v=20261227j">
<div class="nav">
<a class="brand" href="{prefix}./" aria-label="{SITE} home"><img src="{prefix}assets/logo.svg?v=20261227k" alt="{SITE} logo" width="44" height="44"><span class="brand-text"><span class="brand-word"><b>small</b><span class="lt">text</span><span class="dot">.</span></span><span class="brand-tag">Text Generator</span></span></a>
<nav class="header-actions" aria-label="Main">
{home_btn}
<div class="tools-menu" data-tools-menu>
<button class="header-btn{tools_active}" type="button" data-tools-button
aria-haspopup="true" aria-expanded="false" aria-controls="tools-dropdown">
Tools <span class="tools-chevron" aria-hidden="true">&#9662;</span></button>
<div class="tools-dropdown" id="tools-dropdown" data-tools-dropdown
role="menu" aria-label="All tools" hidden>{''.join(tool_links)}</div>
</div>
<button class="header-btn search-open" type="button" data-search-open
aria-haspopup="dialog" aria-expanded="false" aria-controls="site-search"
aria-label="Search this site" title="Search (Ctrl+K)">{SVG_SEARCH}
<span class="search-label">Search</span></button>
</nav>
</div>
</header>
<div class="search-overlay" data-search-overlay hidden>
<div class="search-panel" id="site-search" data-search-panel role="dialog"
aria-modal="true" aria-labelledby="site-search-title">
<div class="search-head"><div>
<h2 id="site-search-title">Search</h2>
<p>Find a tool, style or guide across this site.</p>
</div>
<button class="search-close" type="button" data-search-close
aria-label="Close search">&times;</button></div>
<form class="search-form" data-search-form role="search">
<label class="sr-only" for="site-search-input">Search this site</label>
<div class="search-input-wrap">{SVG_SEARCH}
<input class="search-input" id="site-search-input" data-search-input
type="search" name="q" placeholder="Try gothic, tiny, cursive or H2O"
autocomplete="off" spellcheck="false" aria-controls="site-search-results"
aria-autocomplete="list"></div>
<button class="btn search-submit" type="submit">Search</button>
</form>
<p class="search-status" data-search-status aria-live="polite">
Browse all 10 tools, or type to search every page.</p>
<div class="search-results" id="site-search-results" data-search-results
role="listbox" aria-label="Search results"></div>
<p class="search-hint">Use <kbd>&uarr;</kbd> <kbd>&darr;</kbd> to choose,
<kbd>Enter</kbd> to open and <kbd>Esc</kbd> to close.</p>
</div>
</div>"""

def footer(prefix):
    tool_links = "".join(
        f'<li><a href="{prefix}{t["slug"]}/">{t["name"]}</a></li>' for t in TOOLS[:6])
    company = [("About", "about/"), ("Contact", "contact/"),
               ("Privacy Policy", "privacy/"), ("Terms of Use", "terms/"),
               ("Cookie Policy", "cookie-policy/"), ("Disclaimer", "disclaimer/"),
               ("Methodology", "methodology/"), ("Sources", "sources/")]
    company_links = "".join(
        f'<li><a href="{prefix}{href}">{label}</a></li>' for label, href in company)
    return f"""<footer><div class="wrap"><div class="cols">
<div><a class="brand footer-brand" href="{prefix}./" aria-label="{SITE} home"><img src="{prefix}assets/logo.svg?v=20261227k" alt="{SITE} logo" width="44" height="44"><span class="brand-text"><span class="brand-word"><b>small</b><span class="lt">text</span><span class="dot">.</span></span><span class="brand-tag">Text Generator</span></span></a>
<p>Free copy-and-paste text styles: small, tiny, gothic, cursive and more.
Every conversion runs in your browser.</p>
{contact_btns()}</div>
<div><h3>Popular tools</h3><ul>{tool_links}</ul></div>
<div><h3>Company</h3><ul>{company_links}</ul></div>
</div>
<div class="foot-note">&copy; 2026 {OWNER}. Independent tool site, not affiliated
with Instagram, TikTok, Discord or any platform named on these pages.</div>
</div></footer>
<div class="toast" role="status" aria-live="polite"></div>
<div data-consent hidden style="position:fixed;left:18px;bottom:18px;max-width:360px;
background:#fff;border:1px solid var(--line);border-radius:16px;padding:18px 20px;
box-shadow:var(--shadow);z-index:98">
<p style="margin:0 0 12px">This site sets no tracking cookies. Your browser may
store one small preference when you dismiss this notice, and fonts load from Google.</p>
<button class="btn small" type="button">Got it</button></div>
<script src="{prefix}assets/text.js" defer></script>
<script src="{prefix}assets/tool.js?v=20261227g" defer></script>
<script src="{prefix}assets/header.js?v=20261230a" defer></script>"""

def shell(prefix, title, desc, body, schema, current=""):
    canon = f"{BASE}/{current}" if BASE else ("./" if not current else f"../{current}")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{prefix}assets/og-image.svg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{prefix}assets/favicon.svg?v=20261227k" type="image/svg+xml">
<link rel="apple-touch-icon" href="{prefix}assets/favicon.svg?v=20261227k">
<link rel="manifest" href="{prefix}manifest.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Oswald:wght@500;600&display=swap" rel="stylesheet">
<script>document.documentElement.classList.add("js")</script>
<link rel="stylesheet" href="{prefix}assets/style.css?v=20261230a">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head>
<body>
{header(prefix, current)}
{body}
{footer(prefix)}
</body>
</html>
"""

def tool_widget(slug, example):
    styles = TOOL_STYLES[slug]
    tabs = ['<button class="tab" type="button" data-filter="all" aria-selected="true">All styles</button>']
    for s in styles:
        tabs.append(f'<button class="tab" type="button" data-filter="{s}" '
                    f'aria-selected="false">{STYLES[s][0]}</button>')
    rows = []
    for s in styles:
        rows.append(
            f'<div class="style-row" data-style="{s}">'
            f'<div class="meta"><b>{STYLES[s][0]}</b><span>Copy and paste</span></div>'
            f'<div class="out">{esc(convert(example, s))}</div>'
            f'<button class="btn small copy" type="button" data-copy>Copy</button></div>')
    return f"""<div class="toolcard" data-tool>
<label for="input-{slug}">Your text</label>
<textarea id="input-{slug}" rows="3" maxlength="2000">{esc(example)}</textarea>
<div class="toolmeta"><span class="pill" data-count></span>
<span class="pill" data-limit="150" data-name="Instagram bio"></span>
<span class="pill" data-limit="80" data-name="TikTok bio"></span>
<span class="pill" data-limit="280" data-name="X post"></span>
<button class="tab" type="button" data-unstyle>Remove styling</button>
<button class="tab" type="button" data-clear>Clear</button></div>
<div class="tabs" role="tablist" aria-label="Text styles">{''.join(tabs)}</div>
{''.join(rows)}
<div class="history" data-history hidden><h3>Recent copies (only in your browser)</h3>
<ul></ul><p><button class="tab" type="button" data-history-clear>Clear history</button></p></div>
</div>"""

def faq_html(faqs):
    items = "".join(
        f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>"
        for q, a in faqs)
    return f'<div class="faq">{items}</div>'

def faq_schema(faqs):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q,
         "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}

HOME_FAQS = [
 ("What is a Small Text Generator?",
  "A Small Text Generator is a free online tool that changes ordinary text into smaller-looking Unicode characters. It provides styles such as small caps, superscript and subscript that you can copy and paste into social media profiles, captions, usernames and messages."),
 ("Is small text a font?",
  "No. Small text is made from Unicode characters, not a special font or a simple font-size adjustment. Each converted letter is a separate character. This is why the appearance can travel with copied text into applications that support the relevant Unicode characters."),
 ("Where can I use small text?",
  "You can use small Unicode text in most applications that support the characters, including Instagram, TikTok, Discord, WhatsApp and X. It is commonly used in bios, captions, usernames and chats. However, compatibility depends on the application, device and available font support."),
 ("Why do some apps show boxes instead of small letters?",
  "Empty boxes usually mean the application or device cannot display a particular Unicode character. Try another style from the generator. Different styles use different Unicode character blocks, so an alternative may work even when your first choice does not."),
 ("Can screen readers read small text?",
  "Not always correctly. Screen readers may read small caps letter by letter or skip certain Unicode characters. Search engines may also treat styled characters differently from normal letters. Keep important information in plain text to improve accessibility and searchability."),
 ("Is this Small Text Generator free? Do I need to sign up?",
  "Yes. The generator is completely free to use. No account, registration or sign-up is required, and copied text has no watermark. Conversion happens entirely in your browser, so your text is never uploaded to a server."),
]

HOME_CONTENT = """
<section><div class="wrap prose">
<span class="eyebrow">Guide</span>
<h2 class="two-tone reveal">What is small text? <span class="lime">Understanding Unicode small letters</span></h2>
<p>Small text is normal text converted into smaller-looking Unicode characters. It is not simply regular text displayed at a reduced font size. Instead, the generator replaces supported letters with separate characters from the Unicode standard.</p>
<p>For example, small caps use characters from phonetic alphabets, while superscript uses Unicode modifier letters. Subscript characters come from mathematical and chemical notation.</p>
<p>The generator also handles accented letters. For example, a word such as café is converted sensibly rather than requiring you to remove its accent first.</p>

<h2 class="two-tone reveal">Small caps vs superscript vs subscript: <span class="lime">which style should you choose?</span></h2>
<h3>Small caps</h3>
<p>Small caps are a good choice when you want a compact, uppercase-style appearance without making your text look like ordinary capital letters.</p>
<p class="example-line">Example: ʜᴇʟʟᴏ ᴡᴏʀʟᴅ</p>
<p>Use it for short profile descriptions, names, headings and captions. Unicode has no complete small-letter alphabet, so some letters use the closest available look-alikes.</p>
<h3>Superscript</h3>
<p>Superscript places smaller-looking characters in an elevated position relative to normal text.</p>
<p class="example-line">Example: ˢᵐᵃˡˡ ᵗᵉˣᵗ</p>
<p>It can be useful for decorative profile text, short labels and creative messages.</p>
<h3>Subscript</h3>
<p>Subscript characters appear lower than ordinary text. They are commonly associated with mathematical expressions and chemical notation.</p>
<p class="example-line">Example: ₕ₂ₒ</p>
<p>Choose subscript for a technical or scientific appearance. Unicode has no true subscript forms for b, c, d, f, g, q, w, y and z, so some words cannot be converted completely.</p>
<h3>Other homepage styles</h3>
<p>The homepage also includes Bold, Circled and Underline. Use the filter tabs to display one style at a time.</p>

<h2 class="two-tone reveal">Where can you <span class="lime">use small text?</span></h2>
<ul>
<li><strong>Instagram bios:</strong> Give a short profile description a distinctive appearance. Keep important account information readable.</li>
<li><strong>TikTok bios:</strong> Style a short introduction or profile label while keeping within the platform's character allowance.</li>
<li><strong>Social media captions:</strong> Highlight a short phrase or create visual separation between parts of a caption.</li>
<li><strong>Usernames and display names:</strong> Add a different appearance to supported profile names, where the platform allows the characters.</li>
<li><strong>Discord messages:</strong> Use Unicode styles in messages, descriptions and profile text.</li>
<li><strong>WhatsApp chats:</strong> Copy styled text into conversations without installing another keyboard or font.</li>
<li><strong>X posts:</strong> Give selected words a different appearance in posts, while keeping essential information easy to read.</li>
</ul>
<p>The website also provides related tools for other text transformations: <a href="tiny-text-generator/">Tiny Text Generator</a>, <a href="gothic-text-generator/">Gothic Text Generator</a>, <a href="italic-text-generator/">Italic Text Generator</a>, <a href="strikethrough-text-generator/">Strikethrough Text Generator</a>, <a href="superscript-generator/">Superscript Text Generator</a>, <a href="subscript-generator/">Subscript Text Generator</a>, <a href="cursive-text-generator/">Cursive Text Generator</a>, <a href="upside-down-text-generator/">Upside Down Text Generator</a> and <a href="glitch-text-generator/">Glitch Text Generator</a>.</p>

<h2 class="two-tone reveal">Limitations, compatibility <span class="lime">and readability</span></h2>
<p><strong>Not every letter has a small Unicode equivalent.</strong> Unicode was not designed to provide a complete matching alphabet for every decorative text style. Some characters therefore use the closest available look-alike. Subscript has even more gaps, with several letters having no true subscript form.</p>
<p><strong>Some devices display empty boxes.</strong> An application or phone may not have the font support needed to display a particular Unicode character. Instead of the intended character, you might see a square or empty box. If this happens, return to the generator and try another style. Different styles use different Unicode blocks, so another option may display correctly.</p>
<p><strong>Screen readers may have difficulty reading small text.</strong> Accessibility is another important consideration. Screen readers may pronounce small caps letter by letter or skip some characters altogether. This can make a profile or message difficult for people who use assistive technology.</p>
<p><strong>Search engines may not recognise styled words as normal text.</strong> Unicode small characters are different from ordinary A–Z letters. A name or keyword written entirely in small text may not match a search for its normal spelling. The same issue can affect copying, searching and text processing.</p>
<p>For these reasons, keep essential information, contact details, instructions and important keywords in plain text. Use decorative Unicode characters only where they improve appearance without making the message harder to understand.</p>

<h2 class="two-tone reveal">How to use small text <span class="lime">effectively</span></h2>
<ul>
<li><strong>Keep decorative text short.</strong> Small caps and superscript are often more useful for a name, heading, short phrase or profile label than for a long paragraph.</li>
<li><strong>Create a clear visual hierarchy.</strong> Use a decorative style for selected words while keeping the main message in ordinary text.</li>
<li><strong>Preview at phone size.</strong> A style that looks clear on a desktop may be harder to read on a small mobile screen.</li>
<li><strong>Check the destination app.</strong> If characters appear as boxes or look inconsistent, try a different style.</li>
<li><strong>Remember character limits.</strong> The homepage includes a character counter showing remaining space for Instagram bios (150), TikTok bios (80) and X posts (280).</li>
<li><strong>Keep important words searchable.</strong> If people need to find your name or account through search, keep those details in normal letters.</li>
</ul>

<h2 class="two-tone reveal">How to use the <span class="lime">Small Text Generator</span></h2>
<ol class="steps">
<li><strong>Type or paste your text:</strong> Enter ordinary text into the generator's input area. You can start with a word, username, caption or longer phrase.</li>
<li><strong>Watch the styles update live:</strong> The generator automatically displays the available conversions as you type. Use the filter tabs to show one style at a time. There is no convert button.</li>
<li><strong>Copy your preferred result:</strong> Press the Copy button beside a result, or simply click the result itself. If you want to return to normal text, use Remove styling. Use Clear to empty the input.</li>
<li><strong>Paste your text:</strong> Open Instagram, TikTok, Discord, WhatsApp, X or another supported app and paste your copied result. If you see empty boxes, return and copy a different style.</li>
</ol>
<p>Your Recent copies list also keeps your last 10 copied results in your browser, making it easier to access recently used text. This information stays in your browser and is not uploaded to the website's server.</p>
</div></section>
"""

SMALL_INTRO = [
 "Type or paste your text into the Small Text Generator to instantly create small letters you can copy and paste into a bio, caption, username, display name or chat. Choose from six styles: Small caps, Superscript, Subscript, Bold, Circled and Underline. All six update automatically as you type, so you can compare the results and copy the style that looks best.",
 "This free small letters generator works directly in your browser. There is no convert button, sign-up, watermark or installation required. Your text is never uploaded to a server. Select a style, copy your result and paste it into your preferred app. If one style does not display correctly, try another.",
]

SMALL_CONTENT = """
<div class="reveal"><h2>Choose the right small letter style</h2>
<p>The best style depends on where you plan to use your text. Small caps, superscript and subscript all create smaller-looking letters, but their appearance and character support are different.</p>
<h3>Small caps: best for bios and display names</h3>
<p>Small caps are a practical choice when you want your text to look compact while remaining relatively easy to recognise. They work well for short profile descriptions, display names, captions and headings.</p>
<p class="example-line">Example: ʜᴇʟʟᴏ ᴡᴏʀʟᴅ</p>
<p>This style uses characters from phonetic alphabets. Unicode does not contain a complete small-letter alphabet, so a few characters use the closest available look-alike rather than a true miniature letter. Choose small caps when readability matters more than making every character look dramatically different.</p>
<h3>Superscript: best for decorative small text</h3>
<p>Superscript characters sit higher than ordinary letters. They are useful when you want a noticeably smaller appearance for short phrases, profile text or creative captions.</p>
<p class="example-line">Example: ᴴᵉˡˡᵒ ʷᵒʳˡᵈ</p>
<p>Superscript uses Unicode modifier letters. This style covers every letter in the tool, although some characters are visual approximations rather than exact miniature versions.</p>
<h3>Subscript: best for technical-looking text</h3>
<p>Subscript characters sit lower than normal letters. They are commonly associated with chemistry and mathematical notation, but they can also create a distinctive appearance in short social media text.</p>
<p class="example-line">Example: ₕₑₗₗₒ wₒᵣₗd</p>
<p>Notice that the letters w and d remain full size. Unicode does not provide true subscript forms for every letter, so some characters cannot be converted into smaller-looking versions. Check the complete result before copying it, because subscript may look uneven when your text contains unsupported letters.</p></div>

<div class="reveal"><h2>Bold, circled and underline: three more styles</h2>
<p><strong>Bold</strong> uses characters from Unicode's mathematical alphanumeric character sets. It is useful when you want selected words to stand out in a caption, profile description or message, but avoid converting long paragraphs because they may be less convenient to read or process.</p>
<p><strong>Circled</strong> text uses enclosed Unicode characters. It is useful for short labels, decorative headings and selected words that need a different visual treatment. Character availability varies, so check the result before using it in a profile or message.</p>
<p><strong>Underline</strong> uses a combining mark placed beneath each character rather than replacing every letter with a separate small-letter equivalent. Its appearance may vary between applications and fonts, so preview the pasted result before publishing.</p></div>

<div class="reveal"><h2>How to keep small letters readable</h2>
<ul>
<li><strong>Keep converted text short.</strong> Small letters are generally easier to recognise in names, headings, short captions and profile labels than in long paragraphs.</li>
<li><strong>Mix small letters with normal text.</strong> Keep the main message in ordinary letters and use a decorative style for selected words.</li>
<li><strong>Preview at phone size.</strong> Paste the result into the intended app and check the actual appearance before saving your profile or publishing a post.</li>
<li><strong>Keep important information accessible.</strong> Screen readers may pronounce small caps letter by letter or skip some Unicode characters, and search engines treat these characters differently from ordinary A–Z letters.</li>
<li><strong>Avoid mixing too many styles.</strong> Choose one main style and use ordinary text where clarity matters.</li>
</ul></div>

<div class="reveal"><h2>Missing letters, numbers and accented characters</h2>
<p>Unicode does not provide a complete set of miniature characters for every alphabet, so some converted text can contain a mixture of small and normal-sized letters. Subscript has the most noticeable gaps: b, c, d, f, g, q, w, y and z have no true subscript forms and stay at normal size. Small caps and superscript cover every letter in this tool, but a few characters are the closest available look-alikes.</p>
<p>Digits convert in superscript, subscript, bold and circled styles, while punctuation mostly stays in its normal form. Accented letters are supported sensibly: café keeps its accent when converted rather than requiring you to remove it first. If a word looks uneven, try another style with better character coverage.</p></div>

<div class="reveal"><h2>Where can you copy and paste small letters?</h2>
<ul>
<li><strong>Instagram bios and captions:</strong> style short descriptions, selected words and profile text.</li>
<li><strong>TikTok bios:</strong> create a different appearance for your introduction or display text.</li>
<li><strong>Usernames and display names:</strong> try decorative characters where the platform's rules allow them.</li>
<li><strong>Discord and WhatsApp:</strong> paste styled text into supported messages, descriptions and conversations.</li>
<li><strong>X posts:</strong> add selected styled words while keeping the main message readable.</li>
</ul>
<p>Compatibility depends on the application, device and available fonts. Some phones or apps may show empty boxes when they cannot display a particular Unicode character. If that happens, return to the tool and copy another style.</p>
<p>The website also provides other text tools, including <a href="../tiny-text-generator/">Tiny Text Generator</a>, <a href="../gothic-text-generator/">Gothic Text Generator</a>, <a href="../italic-text-generator/">Italic Text Generator</a>, <a href="../strikethrough-text-generator/">Strikethrough Text Generator</a>, <a href="../superscript-generator/">Superscript Generator</a>, <a href="../subscript-generator/">Subscript Generator</a>, <a href="../cursive-text-generator/">Cursive Text Generator</a>, <a href="../upside-down-text-generator/">Upside Down Text Generator</a> and <a href="../glitch-text-generator/">Glitch Text Generator</a>.</p></div>
"""

SMALL_STEPS = [
 "Type or paste your text. Enter up to 2,000 characters into the input area: a name, caption, bio, username or any other text you want to style.",
 "Watch the six styles update live. Small caps, superscript, subscript, bold, circled and underline results appear automatically. Use the filter tabs to view one style at a time or select All styles to compare every result together.",
 "Copy your preferred result. Press the Copy button beside the style you want, or click the result itself. Use Remove styling to turn styled text back into plain text, or Clear to empty the input.",
 "Paste it into your chosen app. Open your Instagram bio, TikTok profile, caption, username field or chat and paste the copied text. If characters appear as empty boxes, return to the generator and copy a different style.",
]

SMALL_NOTE = ("The character counter also shows remaining space for Instagram bios (150), "
              "TikTok bios (80) and X posts (280). Your Recent copies list stores your "
              "last 10 copies in your browser, and your typed text is kept during the "
              "current browser tab session so it follows you between this website's tool "
              "pages. Neither is uploaded to a server.")

SMALL_FAQS = [
 ("Is this Small Text Generator free?",
  "Yes. The tool is completely free, with no sign-up, watermark or installation required. You can enter up to 2,000 characters, choose from six styles and copy your results directly from your browser."),
 ("Why do some subscript letters stay full size?",
  "Unicode does not provide true subscript characters for every letter. The letters b, c, d, f, g, q, w, y and z have no true subscript forms, so they remain normal size. This is why some subscript words look uneven."),
 ("Why do some apps show empty boxes instead of small letters?",
  "Empty boxes usually mean the app or device does not have font support for a particular Unicode character. Try another style from the generator. Since the six styles come from different Unicode blocks, another style will often display correctly."),
 ("Can I use small letters in a username?",
  "You can try copying small Unicode letters into a username or display name, but acceptance depends on the platform's rules. Some services restrict which characters usernames can contain. Test your chosen style before relying on it."),
 ("Does this Small Text Generator work on Instagram and TikTok?",
  "You can copy and paste the generated characters into supported Instagram and TikTok text fields, including bios and captions. Display depends on the app and device. Always preview your text after pasting, especially when using subscript or other less widely supported characters."),
 ("Will screen readers read small letters properly?",
  "Not always. Screen readers may read small caps letter by letter or skip certain Unicode characters. For better accessibility, keep important information, account names and essential messages in ordinary text rather than converting everything into decorative characters."),
]

TINY_INTRO = [
 "Need tiny letters that look raised or lowered beside ordinary text? This Tiny Text Generator turns a short phrase into superscript, subscript or small caps so you can copy it into a chat, caption, bio, username or compact label. Superscript sits above the normal line, subscript sits below it, and small caps gives you a smaller but easier-to-read alternative.",
 "All three styles update instantly as you type. Choose a style, copy the result with its Copy button or by clicking the result itself, and paste it where you need it. The tool is free, has no sign-up, watermark or installation, and processes your text entirely in your browser. Nothing you type is uploaded.",
]

TINY_CONTENT = """
<div class="reveal"><h2>Tiny text vs small text: which style should you choose?</h2>
<p>Tiny text creates a whisper-like effect. Its letters are smaller than ordinary text and sit above or below the normal writing line, so a phrase looks like a quiet aside rather than another full-sized sentence.</p>
<p>Small caps look different. Their letters sit on the normal baseline at roughly two-thirds of the height of regular capitals. They do not have the same raised or lowered appearance, but they are generally easier to read, which makes small caps a useful comparison when superscript or subscript looks too miniature.</p>
<ul>
<li><strong>Superscript:</strong> raised letters for a light, floating appearance.</li>
<li><strong>Subscript:</strong> lowered letters for text that sits beneath the normal line.</li>
<li><strong>Small caps:</strong> smaller baseline letters for a more readable compact look.</li>
</ul>
<p>For a short whisper in a chat or caption, superscript or subscript may give you the effect you want. For a miniature profile line or label that people still need to read, small caps may be the better choice.</p></div>

<div class="reveal"><h2>Superscript vs subscript: raised or lowered letters</h2>
<p>Superscript characters sit above the writing line. The tool uses Unicode modifier letters and phonetic extensions to represent the letters. It covers every letter in this tool, although a few characters are the closest available look-alikes rather than exact miniature versions.</p>
<p class="example-line">Example: ᵗⁱⁿʸ ᵇᵘᵗ ᵐⁱᵍʰᵗʸ</p>
<p>Subscript characters sit below the writing line. These characters come from Unicode forms used in chemistry and mathematical notation. The available alphabet is incomplete, so some letters remain at normal size.</p>
<p class="example-line">Example: ₜᵢₙy bᵤₜ ₘᵢgₕₜy</p>
<p>Notice that the y in &ldquo;tiny&rdquo;, the b in &ldquo;but&rdquo;, and the g and y in &ldquo;mighty&rdquo; remain full size. Unicode does not provide true subscript forms for those letters, which is why some subscript words look uneven even when the rest of the phrase is lowered.</p>
<p>Small caps provide a more consistent-looking alternative:</p>
<p class="example-line">Example: ᴛɪɴʏ ʙᴜᴛ ᴍɪɢʜᴛʏ</p>
<p>These characters come from phonetic alphabets. They sit on the baseline rather than above or below it, making them easier to follow in longer phrases.</p></div>

<div class="reveal"><h2>Good uses for tiny letters</h2>
<p>Tiny letters work best when they add a visual detail without carrying the main message. A short phrase can look like a whisper beside normal text, making superscript or subscript useful for informal chats and captions. You can also try a tiny phrase as a miniature tag in a social media bio or username, or as a compact label in a caption or profile line.</p>
<p>Keep the phrase short. Tiny characters can be harder to read, and not every platform supports every Unicode character. Most apps allow you to copy and paste Unicode text, but the appearance can vary between devices, fonts and platforms. Always check how the result looks after pasting it.</p>
<p>If you want a different visual treatment, the site also provides the <a href="../small-text-generator/">Small Text Generator</a>, <a href="../gothic-text-generator/">Gothic Text Generator</a>, <a href="../italic-text-generator/">Italic Text Generator</a>, <a href="../strikethrough-text-generator/">Strikethrough Text Generator</a>, <a href="../superscript-generator/">Superscript Generator</a>, <a href="../subscript-generator/">Subscript Generator</a>, <a href="../cursive-text-generator/">Cursive Text Generator</a>, <a href="../upside-down-text-generator/">Upside Down Text Generator</a> and <a href="../glitch-text-generator/">Glitch Text Generator</a>.</p></div>

<div class="reveal"><h2>Why tiny words can look uneven</h2>
<p>Unicode does not contain a complete set of raised and lowered versions of every ordinary letter. The difference is especially noticeable with subscript, which has no true forms for <strong>b, c, d, f, g, q, w, y and z</strong>. Those letters stay normal size, while supported letters become smaller and lower, so a word containing several unsupported letters may look mixed rather than uniformly tiny.</p>
<ul>
<li><strong>Digits:</strong> numbers convert in superscript and subscript, but stay full size in small caps.</li>
<li><strong>Punctuation:</strong> most punctuation remains normal size in all three styles.</li>
<li><strong>Capital letters:</strong> superscript keeps a raised capital form — for example, H becomes ᴴ. Subscript and small caps lower capitals to their available small forms.</li>
<li><strong>Accented letters:</strong> accents are handled where supported; café converts sensibly while keeping its accent.</li>
</ul></div>

<div class="reveal"><h2>Readability, compatibility and accessibility</h2>
<p>Tiny text is a visual effect, not a good replacement for ordinary writing. Use it for a brief aside, decorative tag or short label, rather than an important instruction, full paragraph or essential name. Keep enough contrast between the text and its background, and choose small caps when readability matters more than the raised or lowered effect.</p>
<p>Some phones and apps may show empty boxes when their fonts do not contain the Unicode characters. If that happens, try another style: superscript, subscript and small caps use different Unicode character blocks, so one may display correctly when another does not. Check the pasted result instead of assuming it will look identical everywhere.</p>
<p>Screen readers may skip or garble tiny characters, and search engines treat these Unicode characters as different from ordinary A–Z letters. Keep essential information, searchable names and important messages in plain text.</p></div>
"""

TINY_STEPS = [
 "Type or paste a phrase. Enter the words you want to shrink in the input area, and keep the phrase short for easier reading.",
 "Compare the three styles. Superscript, subscript and small caps update live as you type. Use the filter tabs to view one style at a time, or choose All styles to see every result together.",
 "Copy your preferred result. Press the Copy button beside a result, or click the result itself to copy it.",
 "Paste and check the appearance. Try the copied text in your chat, caption, bio or username field. If you see empty boxes or uneven letters, return to the tool and copy a different style.",
]

TINY_NOTE = ("The Remove styling button turns styled text back into plain text and Clear "
             "removes the current input. A character count shows the remaining counts "
             "for an Instagram bio (150), TikTok bio (80) and X post (280). The Recent "
             "copies list keeps the last 10 copies in your browser, your typed text is "
             "retained for the current browser tab session so it can follow you between "
             "this site's tool pages, and the input limit is 2,000 characters. Nothing "
             "is uploaded.")

TINY_FAQS = [
 ("What is the difference between tiny text and small text?",
  "Tiny text usually refers to raised superscript or lowered subscript characters that sit above or below the normal writing line. Small caps are smaller characters that stay on the baseline. They look compact but are generally easier to read."),
 ("Why are some subscript letters not tiny?",
  "Unicode does not provide true subscript forms for every letter. The letters b, c, d, f, g, q, w, y and z have no true subscript forms in this tool, so they remain normal size. This can make some words look uneven."),
 ("Can I make numbers tiny too?",
  "Yes. Digits convert into superscript and subscript forms. They stay full size in small caps. Most punctuation also remains at its normal size across all three styles."),
 ("Where can I paste tiny text?",
  "You can try it in chats, social media captions, bios, usernames and short labels. Most apps support many Unicode characters, but display depends on the app, device and font. Check the result after pasting."),
 ("Is tiny text bad for accessibility?",
  "It can create problems for readability and screen readers. Some assistive technologies may skip or garble tiny characters. Keep important information, instructions and searchable names in ordinary text."),
 ("Do I need to install a font or an app?",
  "No. The generator works in your browser and uses Unicode characters rather than a special font or font-size setting. It is free, requires no sign-up and has nothing to install."),
]

GOTHIC_INTRO = [
 "Give a name, username or short phrase a gothic blackletter look with this Gothic Text Generator. It changes ordinary typing into two Unicode fraktur styles: Gothic fraktur and Bold gothic. Use the lighter style for decorative names and titles, or choose Bold gothic when your text needs stronger strokes that remain easier to see on a phone.",
 "Both results update as you type. Select a style, copy it with the Copy button or by clicking the result, then paste it into a bio, display name, caption or design draft. The tool is free, needs no sign-up or installation, and processes everything in your browser. Your text is never uploaded.",
]

GOTHIC_CONTENT = """
<div class="reveal"><h2>What is gothic or blackletter text?</h2>
<p>Gothic lettering, often called blackletter, is a writing style recognised by its dense strokes, angular shapes and ornate letterforms. Fraktur is one of the best-known blackletter styles, and it gives ordinary words a traditional, dramatic appearance that differs from modern sans-serif lettering.</p>
<p>Blackletter was the standard writing style across northern Europe from the twelfth century. Although everyday writing later moved towards other letterforms, blackletter remained visible in distinctive settings: newspaper nameplates, metal album covers, brewery labels, university crests and tattoo lettering.</p>
<p>When people search for a gothic font, they often mean this fraktur appearance rather than the rounded sans-serif typefaces that designers also describe as gothic. This generator creates the blackletter look using Unicode characters, so the result is text you can copy and paste, not a font file or an image.</p></div>

<div class="reveal"><h2>Gothic fraktur vs bold gothic: which should you choose?</h2>
<p>The tool provides two styles. Both cover the full alphabet in uppercase and lowercase, but their stroke weight gives them a different feel.</p>
<p>Gothic fraktur is the lighter, more ceremonial option. It suits names, titles and short quotations where the ornate letter shapes are part of the design, though the details may become harder to distinguish when displayed very small.</p>
<p class="example-line">Example: 𝔇𝔞𝔯𝔨 𝔈𝔩𝔢𝔤𝔞𝔫𝔠𝔢</p>
<p>Bold gothic uses thicker strokes. The stronger shapes make it the safer choice for usernames, bios and display names that people will view on phones, and it generally holds its appearance better at smaller sizes than the lighter style.</p>
<p class="example-line">Example: 𝕯𝖆𝖗𝖐 𝕰𝖑𝖊𝖌𝖆𝖓𝖈𝖊</p>
<p>The two styles use real Unicode mathematical fraktur characters. A few ornate capitals come from the Letterlike Symbols block because mathematical fraktur never defined those particular capital forms; characters such as ℭ, ℌ, ℑ, ℜ and ℨ are normal parts of Unicode behaviour, not conversion errors. Compare both results at the size where people will actually see them: Gothic fraktur for a lighter decorative treatment, Bold gothic when visibility matters more.</p></div>

<div class="reveal"><h2>Where gothic text works best</h2>
<p>Blackletter lettering makes a strong visual statement, so it is most useful for short text rather than long passages.</p>
<ul>
<li><strong>Bios and display names:</strong> a short name or decorative heading gives a profile a distinctive style; Bold gothic is usually the more practical choice at phone size.</li>
<li><strong>Usernames:</strong> try the copied result in the actual username field before relying on it, because platform rules and character support vary.</li>
<li><strong>Band and clan names:</strong> fraktur can suit a dramatic identity, especially as a title rather than a long description.</li>
<li><strong>Poster drafts:</strong> compare both weights while planning a heading, and check the result at the intended display size.</li>
<li><strong>Tattoo wording previews:</strong> explore the mood and wording before discussing the design with a tattoo artist; it is only a preview, and the artist should redraw the lettering with suitable size and spacing for skin.</li>
</ul>
<p>For a different text treatment, the site also provides the <a href="../small-text-generator/">Small Text Generator</a>, <a href="../tiny-text-generator/">Tiny Text Generator</a>, <a href="../italic-text-generator/">Italic Text Generator</a>, <a href="../strikethrough-text-generator/">Strikethrough Text Generator</a>, <a href="../superscript-generator/">Superscript Generator</a>, <a href="../subscript-generator/">Subscript Generator</a>, <a href="../cursive-text-generator/">Cursive Text Generator</a>, <a href="../upside-down-text-generator/">Upside Down Text Generator</a> and <a href="../glitch-text-generator/">Glitch Text Generator</a>.</p></div>

<div class="reveal"><h2>How to keep blackletter readable</h2>
<p>Blackletter can be harder to recognise than ordinary lettering because some shapes are unfamiliar to modern readers. Lowercase s and f can look alike, while ornate capital letters may need a second look, especially in unfamiliar names.</p>
<p>Short, familiar words in title case are generally easier to read than long paragraphs or text written entirely in capitals. For a username or bio, choose a short phrase and test it at phone size; Bold gothic is often the more readable of the two styles when the display is small.</p>
<p>Numbers and punctuation do not become fraktur. Mathematical fraktur defines letters, not matching decorative forms for digits and punctuation, so dates, prices and other number-heavy text keep their normal appearance and can make a phrase look mixed. Accented letters are handled; for example, café converts sensibly while keeping its accent.</p>
<p>Some phones and apps may show empty boxes if their fonts do not support particular characters. If this happens, try the other weight: the two styles use different Unicode characters, so one may display when the other does not. Check the actual username, bio or caption after pasting rather than assuming it will look the same everywhere.</p></div>

<div class="reveal"><h2>Meaning, context and accessibility</h2>
<p>Blackletter has a long visual history, but its meaning depends on where and how it is used. It appears in traditional publishing, music artwork, crests and decorative lettering, and it also has later historical associations, including misuse in twentieth-century propaganda. Consider the context before using it on official material or anywhere its appearance could carry an unintended message.</p>
<p>There are practical accessibility and search considerations too. Screen readers may read fraktur characters inconsistently or skip them, and search engines treat these characters as different from ordinary A–Z letters, so a decorative name may not be as easy to search, recognise or read aloud.</p>
<p>Keep essential information, contact details and searchable names in plain text. If you use gothic characters in a social media bio, keep a plain version there as well, and use blackletter as decoration rather than the only way to communicate something important.</p></div>
"""

GOTHIC_STEPS = [
 "Type or paste your text. Enter a name, title or short phrase in the input area; the maximum input length is 2,000 characters.",
 "Compare both styles. Gothic fraktur and Bold gothic update live as you type. Use the filter tabs to view one style at a time, or select All styles to see both together.",
 "Copy your preferred result. Press the Copy button beside the result, or click the result itself to copy it.",
 "Paste and check it at phone size. Try the text in its intended app or field. If characters appear as empty boxes, copy the other weight and test again.",
]

GOTHIC_NOTE = ("The tool also includes a Remove styling button to turn styled text back "
               "into plain text, a Clear button and a character count showing the "
               "remaining limits for an Instagram bio (150), TikTok bio (80) and X post "
               "(280). Recent copies keeps the last 10 copied results in your browser. "
               "Your typed text stays available for the current browser tab session as "
               "you move between this site's tool pages. It is never uploaded.")

GOTHIC_FAQS = [
 ("Is gothic text a font I need to install?",
  "No. The generator uses Unicode mathematical fraktur characters, not a downloadable font or an image. You can copy and paste the result without installing anything. How it appears depends on the characters supported by the receiving app and device."),
 ("What is the difference between fraktur and bold fraktur?",
  "Gothic fraktur has a lighter, more ceremonial appearance suited to names, titles and short quotations. Bold gothic uses thicker strokes, making it a safer option for small display sizes, usernames and bios."),
 ("Can I use gothic letters in a username?",
  "You can try copying them into a username or display-name field, but acceptance depends on the platform. Some services restrict Unicode characters, and some devices may show boxes. Test the name in the actual field before using it."),
 ("Why do numbers stay normal?",
  "Mathematical fraktur provides decorative forms for letters, not matching forms for digits and punctuation. Numbers and most punctuation therefore keep their ordinary appearance in both styles."),
 ("Is gothic text good for tattoo lettering?",
  "It can help you preview the wording and overall mood, but it is not a final tattoo design. Ask your tattoo artist to redraw the lettering at the right size and spacing for skin."),
 ("Why is blackletter hard to read?",
  "Some letter shapes are unfamiliar, and lowercase s and f can look similar. Ornate capitals also take longer to recognise. Short, familiar phrases in title case are usually easier to read than long passages or all-capital text."),
]

ITALIC_INTRO = [
 "Need italic text in a caption, chat or bio where there is no italic button? This Italic Text Generator turns normal typing into slanted Unicode letters you can copy and paste. Choose from three styles: classic Italic, heavier Bold italic or clean Sans italic, each keeping the familiar slanted appearance with a different look.",
 "The results update instantly as you type. Copy a style using its Copy button or click the result itself, then paste it into your chosen app. The tool is free, requires no sign-up or installation, and runs entirely in your browser. Your text is never uploaded.",
]

ITALIC_CONTENT = """
<div class="reveal"><h2>Why use an italic text generator?</h2>
<p>In a document editor, italic formatting is usually a button or keyboard shortcut: it changes how ordinary text is displayed without changing the underlying letters. Many social media fields, chat boxes and profile editors do not offer that formatting option.</p>
<p>This generator takes a different approach. It converts ordinary letters into Unicode mathematical alphanumeric characters that already have an italic appearance, so the result is actual text characters rather than Markdown, an image or formatting applied to ordinary letters.</p>
<p>That distinction makes copy and paste possible in many places where a normal italic control is unavailable. Most apps can display these characters, but support depends on the platform and the fonts installed on a device, so check the pasted result before using it in an important profile or message.</p></div>

<div class="reveal"><h2>Italic vs bold italic vs sans italic</h2>
<p>The tool offers three styles. All three cover the full alphabet in uppercase and lowercase, but their letter shapes and stroke weights differ.</p>
<p><strong>Italic</strong> is the classic serifed mathematical italic. Its slanted letterforms look closest to italic type in a printed book, so choose it for quotations, titles, foreign phrases and gentle emphasis.</p>
<p class="example-line">Example: 𝐻𝑒𝑙𝑙𝑜 𝑤𝑜𝑟𝑙𝑑</p>
<p><strong>Bold italic</strong> combines the same general slant with heavier strokes. The extra weight helps a short phrase stand out in a busy feed or remain noticeable at phone size, making it the safer choice when one line needs attention.</p>
<p class="example-line">Example: 𝑯𝒆𝒍𝒍𝒐 𝒘𝒐𝒓𝒍𝒅</p>
<p><strong>Sans italic</strong> uses a clean sans-serif design with a slant. It has a more contemporary appearance and can suit modern profile layouts, short captions and display text.</p>
<p class="example-line">Example: 𝘏𝘦𝘭𝘭𝘰 𝘸𝘰𝘳𝘭𝘥</p>
<p>Compare all three at the size where your audience will see them: classic Italic for refined emphasis, Bold italic for visibility, and Sans italic for a clean modern look.</p></div>

<div class="reveal"><h2>Use italic letters for emphasis, titles and tone</h2>
<p>Italic text works best when it has a clear purpose. A small amount can change the tone of a sentence without making the whole message feel decorative.</p>
<ul>
<li><strong>Captions and chats:</strong> emphasise one word or phrase, add a stressed thought, or create a whispered aside.</li>
<li><strong>Book, film and song titles:</strong> give a title a distinct appearance inside a caption or sentence.</li>
<li><strong>Foreign phrases:</strong> set a short phrase apart from the surrounding text.</li>
<li><strong>Bios and profile lines:</strong> add a slanted visual detail to a short description.</li>
<li><strong>Student notes:</strong> distinguish species names or variables in informal notes.</li>
</ul>
<p>A phrase at a time usually looks polished. Turning an entire paragraph into generated italic makes reading harder, especially on a narrow phone screen, so keep the main content plain and reserve the slant for the words that need emphasis.</p></div>

<div class="reveal"><h2>Where can you copy and paste italic text?</h2>
<p>You can try the results in social media captions, chat messages, bios, comments and display names. Many apps support Unicode italic characters, but the final appearance depends on the receiving platform, device and font.</p>
<p>Usernames need particular care. Some platforms accept italic letters in display names but do not allow them in the underlying account handle, and a handle that people cannot easily type or search for may be difficult to find. Test it in the actual username field before changing an account name.</p>
<p>For a caption or chat, paste the text into the intended field and check the spacing and appearance. If the letters show as empty boxes, return to the generator and try another style: the three styles use different Unicode characters, so one may display correctly when another does not.</p>
<p>For other text effects, the site also provides the <a href="../small-text-generator/">Small Text Generator</a>, <a href="../tiny-text-generator/">Tiny Text Generator</a>, <a href="../gothic-text-generator/">Gothic Text Generator</a>, <a href="../strikethrough-text-generator/">Strikethrough Text Generator</a>, <a href="../superscript-generator/">Superscript Generator</a>, <a href="../subscript-generator/">Subscript Generator</a>, <a href="../cursive-text-generator/">Cursive Text Generator</a>, <a href="../upside-down-text-generator/">Upside Down Text Generator</a> and <a href="../glitch-text-generator/">Glitch Text Generator</a>.</p></div>

<div class="reveal"><h2>Unicode limits, accessibility and search</h2>
<p>Italic characters are not available for every type of character. Digits and punctuation stay upright in all three styles because Unicode mathematical alphanumeric characters define the italic alphabet, not matching italic forms for numbers and punctuation, so a date or price can look mixed beside italic letters. Accented letters are handled; for example, café converts sensibly while keeping its accent.</p>
<p>There is also one unusual letter worth knowing about. Italic lowercase h uses the Planck constant character ℎ from the Letterlike Symbols block, because mathematical italic did not define its own lowercase h. That is normal Unicode behaviour rather than a conversion error.</p>
<p>Some devices or apps may lack the characters needed to display a result and show empty boxes instead; try another style if that happens. Screen readers may read mathematical italic inconsistently, announce the characters or spell them out, and search engines treat these Unicode letters as different from ordinary A–Z text.</p>
<p>For that reason, keep important information, essential keywords and searchable names in plain text, and use generated italic for visual emphasis rather than as a replacement for the words people need to read, search or understand.</p></div>
"""

ITALIC_STEPS = [
 "Type or paste a phrase. Enter the word, title or short sentence you want to make italic; the input accepts up to 2,000 characters.",
 "Compare the three styles. Italic, Bold italic and Sans italic update live as you type. Use the filter tabs to view one style at a time, or select All styles to see every result together.",
 "Copy your preferred version. Press the Copy button beside a result, or click the result itself to copy it.",
 "Paste and check it at phone size. Try the text in the intended app or field. If you see empty boxes or the letters are difficult to read, return and copy another style.",
]

ITALIC_NOTE = ("The page also includes a Remove styling button that turns generated text "
               "back into plain text, plus a Clear button. Its character count shows "
               "remaining counts for an Instagram bio (150), TikTok bio (80) and X post "
               "(280). Recent copies keeps the last 10 copied results in your browser. "
               "Your typed text is retained for the current browser tab session so it "
               "follows you between this site's tool pages. It is never uploaded.")

ITALIC_FAQS = [
 ("How is this different from pressing an italic button?",
  "An ordinary italic button changes the formatting of existing text in an editor. This generator converts letters into Unicode characters with an italic appearance, so you can copy and paste them into many fields without an italic formatting control."),
 ("Which italic style should I use?",
  "Choose Italic for quotations, titles and gentle emphasis. Bold italic is better when a short phrase needs to stand out at phone size. Sans italic offers a clean, modern slant for contemporary profile designs."),
 ("Why are numbers not italic?",
  "Unicode mathematical alphanumeric characters provide italic letter forms, but not matching italic forms for digits and most punctuation. Numbers and punctuation therefore remain upright in all three styles."),
 ("Will italic text hurt search visibility?",
  "Search engines treat Unicode italic characters as different from ordinary A–Z letters. Keep important keywords, searchable names and essential information in plain text rather than converting an entire profile or page."),
 ("Can screen readers read italic text?",
  "Screen readers may handle mathematical italic inconsistently. They might announce the characters differently or spell them out. Keep important messages and accessibility-critical information in ordinary text."),
 ("Is the generator free?",
  "Yes. It is free to use, with no sign-up, watermark or installation required. Conversion runs in your browser, and your typed text is never uploaded."),
]


STRIKE_INTRO = [
 "Want to cross out words in a chat, caption or plain-text post without an editing toolbar? This Strikethrough Text Generator adds a visible line through your words so you can copy and paste crossed-out text wherever ordinary formatting options are unavailable. Choose the standard Strikethrough, heavier Double strike or diagonal Slash strike to match the message.",
 "All three styles update live as you type. Copy a result with its Copy button or click the result itself, then paste it into your chosen app. The generator is free, needs no sign-up or installation, and processes your text entirely in your browser. Nothing you type is uploaded.",
]

STRIKE_CONTENT = """
<div class="reveal"><h2>What strikethrough says without words</h2>
<p>A line through text communicates that something has been removed, changed or rejected, but the meaning depends on the context.</p>
<p>In a correction, strikethrough shows the original wording rather than silently replacing it. In a joke, it lets readers see the first thought and the pretend deletion together. In a price comparison, it can distinguish an old price from the replacement beside it.</p>
<p>That visible contrast is what makes crossed-out text useful: it can add honesty to a correction or comic timing to a chat, and a revised caption or playful bio line can use a short strike to suggest that a thought has been withdrawn.</p>
<p>Keep the purpose clear. The reader should understand whether the crossed-out words are an old version, a joke or something that should no longer be followed, and if the replacement matters, put it immediately beside the crossed-out text.</p></div>

<div class="reveal"><h2>How the strikethrough line works</h2>
<p>This generator does not replace ordinary letters with a different alphabet; the letters themselves stay the same. Instead, it attaches a combining Unicode mark after each character, and the mark is displayed over the character, creating the appearance of a line through the text.</p>
<ul>
<li><strong>Strikethrough:</strong> uses U+0336, a single horizontal overlay mark.</li>
<li><strong>Double strike:</strong> uses the same horizontal mark twice for a heavier line.</li>
<li><strong>Slash strike:</strong> uses U+0338, a diagonal overlay mark.</li>
</ul>
<p>Because the combining marks render over the characters before them, the line appears to run through the word. Spaces between words are left clean in all three styles, so the result remains separated into readable phrases.</p>
<p>This approach also means digits and punctuation receive the strike, not just letters. Accented characters are handled too; for example, café converts sensibly while keeping its accent.</p></div>

<div class="reveal"><h2>Strikethrough vs double strike vs slash strike</h2>
<p>The tool provides three ways to cross out text, each with a different visual weight and a slightly different tone.</p>
<p><strong>Strikethrough</strong> uses one horizontal line. It is the standard editorial style and the easiest to read through, so choose it for everyday corrections, revised captions and jokes where the original words should remain clear.</p>
<p class="example-line">Example: d\u0336e\u0336f\u0336i\u0336n\u0336i\u0336t\u0336e\u0336l\u0336y\u0336 n\u0336o\u0336t\u0336 c\u0336a\u0336n\u0336c\u0336e\u0336l\u0336l\u0336e\u0336d\u0336</p>
<p><strong>Double strike</strong> places two horizontal marks over each character. It looks heavier and more deliberate, making it suitable for an old price beside a new one or a joke where the deletion itself is the punchline.</p>
<p class="example-line">Example: d\u0336\u0336e\u0336\u0336f\u0336\u0336i\u0336\u0336n\u0336\u0336i\u0336\u0336t\u0336\u0336e\u0336\u0336l\u0336\u0336y\u0336\u0336 n\u0336\u0336o\u0336\u0336t\u0336\u0336 c\u0336\u0336a\u0336\u0336n\u0336\u0336c\u0336\u0336e\u0336\u0336l\u0336\u0336l\u0336\u0336e\u0336\u0336d\u0336\u0336</p>
<p><strong>Slash strike</strong> draws a diagonal line through the characters. It suggests rejection or cancellation more than an ordinary revision, almost like a censor's mark, and it is the hardest style to read through, so use it for very short phrases.</p>
<p class="example-line">Example: d\u0338e\u0338f\u0338i\u0338n\u0338i\u0338t\u0338e\u0338l\u0338y\u0338 n\u0338o\u0338t\u0338 c\u0338a\u0338n\u0338c\u0338e\u0338l\u0338l\u0338e\u0338d\u0338</p>
<p>For most messages, start with the single horizontal line. Choose Double strike when you want a stronger visual effect, and Slash strike when the crossed-out phrase is short and rejection is the intended meaning.</p></div>

<div class="reveal"><h2>Where crossed-out text works best</h2>
<p>Strikethrough is most effective when the reader can understand the original words at a glance.</p>
<ul>
<li><strong>Chats:</strong> show a correction or add comic timing by letting the reader see the thought you supposedly deleted.</li>
<li><strong>Captions:</strong> make a revised phrase visible instead of quietly removing the earlier wording.</li>
<li><strong>Old prices:</strong> cross out the previous price beside the replacement in a plain-text post, and make sure the new price is clearly identified.</li>
<li><strong>Bios:</strong> add a playful line or a brief sign that a thought has been withdrawn.</li>
</ul>
<p>Keep the crossed-out part short. A few words can make a joke or correction clearer; a whole paragraph becomes difficult to read and loses its effect. If the message contains important replacement information, keep that information immediately beside the crossed-out version.</p>
<p>For other text effects, the site also provides the <a href="../small-text-generator/">Small Text Generator</a>, <a href="../tiny-text-generator/">Tiny Text Generator</a>, <a href="../gothic-text-generator/">Gothic Text Generator</a>, <a href="../italic-text-generator/">Italic Text Generator</a>, <a href="../superscript-generator/">Superscript Generator</a>, <a href="../subscript-generator/">Subscript Generator</a>, <a href="../cursive-text-generator/">Cursive Text Generator</a>, <a href="../upside-down-text-generator/">Upside Down Text Generator</a> and <a href="../glitch-text-generator/">Glitch Text Generator</a>.</p></div>

<div class="reveal"><h2>Character limits, display and accessibility</h2>
<p>Combining marks add characters to the copied text. A single strikethrough mark is attached to each character, so the copied result is roughly twice as long in character count as the original; Double strike adds the mark twice, making the result roughly three times as long. This matters in fields with strict character limits, even though the visible words look unchanged.</p>
<p>The line can also appear slightly too high or too low in some fonts. That is a font-rendering difference, not a change to the underlying text, and another app will usually position it differently, so check the pasted result at phone size and try another style if the line looks poorly placed.</p>
<p>Screen readers may announce crossed-out text as ordinary text or skip it unpredictably, so the meaning must remain understandable without relying on the line. Never strike the only copy of information someone needs, such as a changed meeting time, unless the replacement is placed immediately beside it.</p>
<p>Avoid decorative strikethrough in contracts, official documents and instructions. In formal settings it can look careless or create uncertainty about what is still valid; use tracked changes or a clear plain-text correction instead.</p></div>
"""

STRIKE_STEPS = [
 "Type or paste your words. Enter the phrase you want to cross out in the input area; the maximum input length is 2,000 characters.",
 "Compare the three styles. Strikethrough, Double strike and Slash strike update live as you type. Use the filter tabs to view one style at a time, or select All styles to see every result together.",
 "Copy your preferred result. Press the Copy button beside a result, or click the result itself to copy it.",
 "Paste and check the line. Try the text in your intended app and check that the line sits well at phone size. If it looks poorly positioned or difficult to read, return and copy another style.",
]

STRIKE_NOTE = ("The tool also includes a Remove styling button to turn crossed-out text "
               "back into plain text, a Clear button and a character count showing "
               "remaining counts for an Instagram bio (150), TikTok bio (80) and X post "
               "(280). Recent copies keeps the last 10 copied results in your browser. "
               "Typed text stays available for the current browser tab session as you "
               "move between this site's tool pages. It is never uploaded.")

STRIKE_FAQS = [
 ("How does strikethrough text work without a formatting button?",
  "The generator attaches combining Unicode overlay marks to ordinary characters. These marks render as lines over the letters, allowing you to copy and paste the result into many plain-text fields without using an editor's formatting toolbar."),
 ("Which strike style should I use?",
  "Use Strikethrough for everyday corrections and readable jokes. Double strike gives old prices or punchlines a heavier appearance. Slash strike suggests rejection, but is harder to read, so keep it short."),
 ("Why does the line sit high or low in some apps?",
  "Different fonts position combining marks differently. The line may appear slightly above or below the centre of a character. Try another style or check the result in a different app."),
 ("Does strikethrough count double toward character limits?",
  "Approximately. A single overlay mark is added to each character, making the copied text roughly twice as long. Double strike adds two marks and makes it roughly three times as long."),
 ("Can screen readers read crossed-out text?",
  "Screen readers may read it as ordinary text or skip it unpredictably. Keep the meaning clear without depending on the line, and never cross out essential information without showing its replacement."),
 ("Is the generator free?",
  "Yes. It is free, with no sign-up, watermark or installation required. Conversion runs entirely in your browser, and your typed text is never uploaded."),
]

SUPER_INTRO = [
 "Need raised letters or numbers for an exponent, unit, footnote marker or short bio tag? This Superscript Generator converts ordinary typing into Unicode characters that sit above the normal writing line. It also includes Small caps as a more readable comparison when you want miniature text without the raised effect.",
 "Both styles update instantly as you type. Copy your preferred result with its Copy button or click the result itself, then paste it into notes, messages, captions or profile fields. The tool is free, requires no sign-up or installation, and works entirely in your browser. Nothing you type is uploaded.",
]

SUPER_CONTENT = """
<div class="reveal"><h2>What is superscript used for?</h2>
<p>Superscript places characters above the normal text line. It is useful when you need a raised character in a plain-text space that does not offer a formatting toolbar.</p>
<ul>
<li><strong>Exponents:</strong> show powers and simple mathematical expressions in notes or messages.</li>
<li><strong>Units:</strong> write raised numbers in scientific or measurement notes where a formatted editor is unavailable.</li>
<li><strong>Footnote-style markers:</strong> add a small raised reference marker after a sentence.</li>
<li><strong>Ordinal endings:</strong> make the letters in an ordinal such as 1st appear raised.</li>
<li><strong>Profile tags:</strong> add a short decorative raised detail after a name in a bio or display name.</li>
</ul>
<p>For example, the input &ldquo;x2 + y2 = z2&rdquo; becomes:</p>
<p class="example-line">Example: ˣ² ⁺ ʸ² ⁼ ᶻ²</p>
<p>The generator also handles ordinal endings. For the input &ldquo;1st&rdquo;, the result is:</p>
<p class="example-line">Example: ¹ˢᵗ</p>
<p>These characters are real Unicode modifier letters and superscript characters, not a font or formatting applied to ordinary letters. You can copy and paste them into many apps and text fields, although display depends on the characters supported by the receiving device and font.</p></div>

<div class="reveal"><h2>Superscript vs small caps: which should you choose?</h2>
<p>This page offers two styles with different purposes.</p>
<p><strong>Superscript</strong> creates the raised, floating appearance. It covers the full alphabet in uppercase and lowercase, all digits from 0 to 9, and raised plus, minus, equals and parentheses. Choose it when the vertical position matters, such as for exponents, footnote-style markers and ordinal endings.</p>
<p class="example-line">Example: ᴴᵉˡˡᵒ ʷᵒʳˡᵈ</p>
<p><strong>Small caps</strong> uses smaller letters that sit on the normal writing line. It does not raise characters, but the baseline position makes it easier to read as a miniature label. It is a useful alternative for a short bio tag or display name when readability matters more than the raised effect.</p>
<p class="example-line">Example: ʜᴇʟʟᴏ ᴡᴏʀʟᴅ</p>
<p>The important difference is numbers. Superscript raises digits and the supported mathematical symbols, while small caps leaves digits at their normal size. If you are writing a formula, choose Superscript; if you want a compact text label, compare Small caps.</p></div>

<div class="reveal"><h2>Writing formulas and units in plain text</h2>
<p>A superscript generator can help make simple formulas easier to recognise when you are writing in a message, note or field without mathematical formatting.</p>
<p>The tool raises digits and the supported symbols +, −, =, ( and ), which is enough for many short, linear expressions. However, most other punctuation remains on the normal baseline, so a formula containing unsupported symbols may look mixed.</p>
<p>Keep formulas straightforward. Long or nested exponents can become ambiguous when written in a single line of plain text, so for detailed mathematical work use an editor with proper equation formatting rather than relying on Unicode characters alone.</p>
<p>The same principle applies to units. Superscript can provide a raised appearance for a short numerical part of a note, but make sure the meaning remains clear to someone reading it on a different device. Accented letters are handled too; for example, café converts sensibly while keeping its accent.</p></div>

<div class="reveal"><h2>Raised tags in bios, names and display text</h2>
<p>Superscript can add a small decorative detail to a profile without changing the rest of the name. It can work for a short tag after a display name, a brief bio detail or a compact label in a caption.</p>
<p>Keep the raised text brief. A whole raised sentence is tiring to read, especially on a phone, and if your goal is a miniature label rather than a mathematical effect, Small caps may be easier to follow.</p>
<p>Test usernames before relying on them. Some platforms accept raised Unicode letters in display names but do not allow them in the underlying account handle, and even when a platform accepts the characters, people may find a handle difficult to type or search for. Keep important or searchable names in ordinary text.</p>
<p>Most apps support many Unicode characters, but not every font contains every character. If a raised letter appears as an empty box, try Small caps or reword the text to avoid the unsupported character.</p></div>

<div class="reveal"><h2>Superscript limits, accessibility and search</h2>
<p>Although the generator covers the full alphabet and digits, some characters have special Unicode behaviour. Raised uppercase Q and lowercase q both use the same modifier letter small q character, 𐞥. It is a newer Unicode character, so older fonts may not display it and may show an empty box instead.</p>
<p>Most punctuation stays on the normal baseline, except the supported raised plus, minus, equals and parentheses. This can make a longer formula look uneven, so keep expressions short and check how they appear after pasting.</p>
<p>Screen readers may read raised characters oddly or skip them, and search engines treat superscript characters as different from ordinary A–Z letters and digits. Keep essential information, searchable names and important numbers in plain text, and use superscript as a visual aid, not as the only way to communicate a measurement, instruction or important value.</p>
<p>For other text effects, the site also provides the <a href="../small-text-generator/">Small Text Generator</a>, <a href="../tiny-text-generator/">Tiny Text Generator</a>, <a href="../gothic-text-generator/">Gothic Text Generator</a>, <a href="../italic-text-generator/">Italic Text Generator</a>, <a href="../strikethrough-text-generator/">Strikethrough Text Generator</a>, <a href="../subscript-generator/">Subscript Generator</a>, <a href="../cursive-text-generator/">Cursive Text Generator</a>, <a href="../upside-down-text-generator/">Upside Down Text Generator</a> and <a href="../glitch-text-generator/">Glitch Text Generator</a>.</p></div>
"""

SUPER_STEPS = [
 "Type or paste your text. Enter a formula, unit, footnote marker, tag or short phrase in the input area; the maximum input length is 2,000 characters.",
 "Compare both styles. Superscript and Small caps update live as you type. Use the filter tabs to view one style at a time, or select All styles to see both together.",
 "Copy your preferred result. Press the Copy button beside a result, or click the result itself to copy it.",
 "Paste and check the appearance. Try the text in your intended app or field at phone size. If raised letters show empty boxes, try Small caps or adjust the wording.",
]

SUPER_NOTE = ("The tool also includes a Remove styling button to turn converted text "
              "back into plain text, a Clear button and a character count showing "
              "remaining counts for an Instagram bio (150), TikTok bio (80) and X post "
              "(280). Recent copies keeps the last 10 copied results in your browser. "
              "Your typed text stays available for the current browser tab session as "
              "you move between this site's tool pages. It is never uploaded.")

SUPER_FAQS = [
 ("Can I write exponents with this generator?",
  "Yes. Superscript raises digits and supported mathematical symbols, making it useful for simple powers and linear formulas in plain-text notes or messages. Keep longer or nested expressions in a proper equation editor to avoid ambiguity."),
 ("Does superscript include the full alphabet and numbers?",
  "Yes. The tool covers uppercase and lowercase letters and all digits from 0 to 9. It also raises plus, minus, equals and parentheses. The raised Q and q share one newer Unicode character that some older fonts may not display."),
 ("What is the difference between superscript and small caps?",
  "Superscript characters sit above the normal line and include raised numbers. Small caps sit on the baseline at a smaller height, making them easier to read as miniature labels, but their digits remain full size."),
 ("Why does the raised q sometimes show as a box?",
  "Both raised Q and q use the modifier letter small q character 𐞥. Because it is a newer Unicode character, some older fonts do not support it. Try Small caps or change the wording if it does not display."),
 ("Will search engines find superscript text?",
  "Search engines treat superscript characters as different from ordinary letters and digits. Keep important keywords, searchable names and essential numbers in plain text so they remain easier to recognise and search."),
 ("Is the generator free?",
  "Yes. It is free to use, with no sign-up, watermark or installation required. Conversion happens entirely in your browser, and your typed text is never uploaded."),
]

SUB_INTRO = [
 "Need a subscript generator for a chemical formula, a maths variable or a small lowered tag? Enter your text and the tool converts available letters, numbers and symbols into real Unicode subscript characters. You can copy and paste the result into plain-text notes, messages, bios and other places without a formatting toolbar.",
 "This page offers exactly two styles: Subscript and Superscript. Both update instantly as you type, with no convert button. Choose a result, copy it and paste it where you need it. The generator is free, requires no sign-up, adds no watermark and runs entirely in your browser. Your text is never uploaded.",
]

SUB_CONTENT = """
<div class="reveal"><h2>What is subscript text used for?</h2>
<p>Subscript places a character below the normal writing line. It is commonly used in chemical formulas, mathematical notation and other text where a smaller, lowered character carries meaning.</p>
<p>A chemical formula is one of the clearest uses. In a plain-text note or message, subscript numbers can make a formula easier to recognise without relying on a rich-text editor. For example, enter &ldquo;H2O&rdquo; and the Subscript result is:</p>
<p class="example-line">Example: ₕ₂ₒ</p>
<p>Subscript is also useful for mathematical variables with numbered indexes. Enter &ldquo;x1 + x2&rdquo; and the tool produces:</p>
<p class="example-line">Example: ₓ₁ ₊ ₓ₂</p>
<p>The lowered numbers help distinguish indexed variables from ordinary text. The tool also works for short decorative uses, such as a miniature lowered tag in a bio or display name; keep these phrases brief so they remain readable.</p>
<p>Subscript has a practical advantage over manually formatting text: the output consists of Unicode characters. You can copy and paste those characters into places that do not provide a subscript formatting button.</p></div>

<div class="reveal"><h2>Why some letters stay at normal size</h2>
<p>Unicode does not provide a complete subscript alphabet. There are true lowered forms for all digits from 0 to 9, along with plus, minus, equals and parentheses. However, only some lowercase letters have subscript equivalents.</p>
<p>The available lowercase letters are <strong>a, e, h, i, j, k, l, m, n, o, p, r, s, t, u, v and x</strong>. There are no true subscript forms for <strong>b, c, d, f, g, q, w, y and z</strong>, so those missing letters remain at normal lowercase size. Capital letters are lowered to their available small forms, but the incomplete alphabet still affects how words look.</p>
<p>For example, entering &ldquo;Hello world&rdquo; produces this Subscript result:</p>
<p class="example-line">Example: ₕₑₗₗₒ wₒᵣₗd</p>
<p>The letters w and d remain full size because Unicode has no subscript forms for them. This is a character-set limitation, not a problem with the generator.</p>
<p>If a word contains several unavailable letters, the result can look uneven. You can shorten the phrase, reword it to use available characters, or switch to the Superscript style when a raised appearance is acceptable. Superscript is not a true replacement for lowered notation, especially in chemical formulas.</p></div>

<div class="reveal"><h2>Subscript vs superscript: which style should you choose?</h2>
<p>Both styles make characters smaller, but they place them in different positions.</p>
<ul>
<li><strong>Subscript:</strong> characters sit below the normal writing line. Use this for chemical formulas, indexed variables and lowered markers.</li>
<li><strong>Superscript:</strong> characters sit above the normal writing line. Use this for raised markers and decorative text when the subscript alphabet does not contain the letters you need.</li>
</ul>
<p>The difference matters when the position carries meaning. A chemical formula needs the lowered appearance, so replacing its subscripts with superscripts would change the notation. For a short decorative tag, however, a raised style may be an acceptable visual alternative.</p>
<p>Superscript is also a more uniform fallback for words. It covers the full alphabet in uppercase and lowercase, as well as all digits. For the input &ldquo;Hello world&rdquo;, its result is:</p>
<p class="example-line">Example: ᴴᵉˡˡᵒ ʷᵒʳˡᵈ</p>
<p>Compare that with the Subscript result: w and d stay at normal size in the lowered version, while the superscript version can represent the whole word consistently. The tool displays both styles together under the All styles tab, so you can compare them before copying. Use Subscript when the lowered position is important; choose Superscript when you need a more complete alphabet for a decorative tag.</p></div>

<div class="reveal"><h2>Writing clear formulas in plain text</h2>
<p>Unicode subscript characters are useful for short, linear formulas in notes and messages. They help distinguish numbers and available letters from the surrounding text without requiring a formatting toolbar.</p>
<p>Keep formulas simple. Long or nested formulas can become ambiguous when written in plain text because the characters do not provide the full structure of a mathematical or chemical typesetting system. A short formula is usually easier to understand than a complicated expression squeezed into one line.</p>
<p>Some punctuation also remains on the normal writing line. Most punctuation marks do not have subscript forms; the supported lowered symbols include plus, minus, equals and parentheses. Do not expect every operator or punctuation mark to move below the line.</p>
<p>Accented letters are handled where the base letter can convert. For example, café converts sensibly while keeping its accent, although c and f remain full size because they have no subscript forms.</p>
<p>For technical work where exact notation and clarity matter, use a proper equation editor or chemistry editor when one is available. The generator is most useful for short formulas and simple text that needs to be copied into a plain-text field.</p></div>

<div class="reveal"><h2>Limits, accessibility and search considerations</h2>
<p>Subscript characters depend on the fonts and Unicode support of the app or device displaying them. Most apps can show many of these characters, but some phones or platforms may display empty boxes when a required character is missing from their fonts. If that happens, try Superscript for a decorative tag or reword the text to avoid the unsupported character.</p>
<p>Screen readers may read lowered Unicode characters in unexpected ways or skip them. For accessibility, keep essential information understandable in ordinary text rather than relying on the lowered appearance alone.</p>
<p>Search engines also treat Unicode subscript characters as different from ordinary A–Z letters and digits. A name or keyword written entirely in subscript may not be found in the same way as its plain-text version, so keep searchable names, important numbers and essential information in standard text.</p>
<p>If you want to use lowered characters in a username, test the platform first. Some services accept them in display names but do not allow them in the underlying account handle.</p>
<p>If you need a different appearance, the site also provides the <a href="../small-text-generator/">Small Text Generator</a>, <a href="../tiny-text-generator/">Tiny Text Generator</a>, <a href="../gothic-text-generator/">Gothic Text Generator</a>, <a href="../italic-text-generator/">Italic Text Generator</a>, <a href="../strikethrough-text-generator/">Strikethrough Text Generator</a>, <a href="../superscript-generator/">Superscript Generator</a>, <a href="../cursive-text-generator/">Cursive Text Generator</a>, <a href="../upside-down-text-generator/">Upside Down Text Generator</a> and <a href="../glitch-text-generator/">Glitch Text Generator</a>.</p></div>
"""

SUB_STEPS = [
 "Type or paste your text. Enter a chemical formula, indexed variable, short tag or phrase in the input area; the maximum input length is 2,000 characters.",
 "Compare the styles. Both Subscript and Superscript update live as you type. Use the filter tabs to view one style at a time, or select All styles to see both together.",
 "Copy your result. Press the Copy button beside the style you want, or click the result itself to copy it.",
 "Paste and check it. Paste the text into your note, message, bio or other destination and check how it looks at phone size. If lowered letters appear as boxes or make a word look uneven, try Superscript or reword the phrase.",
]

SUB_NOTE = ("You can use Remove styling to turn the converted text back into plain "
            "text, or Clear to empty the input. The character count shows how many "
            "characters remain for Instagram bios (150), TikTok bios (80) and X posts "
            "(280). Recent copies keeps the last 10 copies in your browser only. Your "
            "typed text is also kept for the current browser tab session, so it "
            "follows you between this site's tool pages; it is never uploaded.")

SUB_FAQS = [
 ("Can I write chemical formulas with this generator?",
  "Yes. It converts available letters and numbers into Unicode subscript characters for copying into plain-text notes and messages. For example, H2O becomes ₕ₂ₒ. Keep formulas short and check the result, especially if the notation is complex."),
 ("Why do some letters stay full size?",
  "Unicode does not contain a true subscript character for every letter. When a letter has no lowered equivalent, the generator keeps it at normal lowercase size rather than substituting an unrelated character."),
 ("Which letters have no subscript form?",
  "The lowercase letters without true subscript forms are b, c, d, f, g, q, w, y and z. Other supported letters can be lowered, along with all digits from 0 to 9 and the supported mathematical symbols."),
 ("What is the difference between subscript and superscript?",
  "Subscript characters sit below the writing line and are useful for formulas and indexed variables. Superscript characters sit above the line. Superscript covers the full alphabet in upper and lower case, making it a more uniform fallback for decorative text."),
 ("Will search engines find subscript text?",
  "Search engines treat Unicode subscript characters differently from ordinary letters and digits. Keep important keywords, searchable names and essential information in plain text so they remain easy to recognise and search."),
 ("Is the generator free?",
  "Yes. It is free to use, with no sign-up, watermark or installation required. Conversion runs entirely in your browser, and your text is never uploaded."),
]

CURSIVE_INTRO = [
 "Turn a name, greeting or short phrase into elegant cursive text you can copy and paste into a bio, display name, invitation draft, caption or signature-style sign-off. This cursive text generator offers two looks: Cursive script for a light, delicate finish and Bold cursive for thicker letters that are easier to read at phone size.",
 "Both styles update as you type, so you can compare them immediately without a convert button. Copy the version you prefer and paste it into most apps that support the Unicode characters. The generator is free, needs no sign-up or installation, adds no watermark and processes everything in your browser. Your text is never uploaded.",
]

CURSIVE_CONTENT = """
<div class="reveal"><h2>What is cursive text?</h2>
<p>Cursive lettering takes its look from flowing handwriting. In traditional cursive, letters are joined together, allowing a pen to move across a word without lifting from the page after every character. This connected style became familiar in formal writing, certificates, wedding invitations and shop signage.</p>
<p>Today, people often search for a cursive font when they want that same flowing, elegant appearance in a social media bio, message or display name. This generator creates the look using Unicode mathematical script characters. They are actual text characters, not a font file, handwritten lettering or an image, so you can copy and paste the result into places where you cannot select a script font or use a formatting toolbar.</p>
<p>Unicode&rsquo;s mathematical script characters were originally intended for mathematical notation, such as distinguishing sets and transforms. They can also give ordinary words a decorative script appearance. Both styles on this page cover the full alphabet in uppercase and lowercase, making them suitable for names, greetings and short phrases.</p></div>

<div class="reveal"><h2>Cursive script vs bold cursive: which should you choose?</h2>
<p>The two styles create different visual weights. The best choice depends on where the text will appear and how easily people need to read it.</p>
<p>Cursive script is the lighter, more delicate option. It suits names, greetings and short quotations when you want a ceremonial or elegant appearance, and it works best at a display size where the fine details have room to show.</p>
<p>Bold cursive thickens every stroke. Its stronger appearance makes it the safer choice for bios, display names and captions, particularly when people will view the text on a phone or against a busy background.</p>
<p>Compare the exact output for &ldquo;With Love&rdquo;:</p>
<p class="example-line">Cursive script: 𝒲𝒾𝓉𝒽 ℒℴ𝓋ℯ</p>
<p class="example-line">Bold cursive: 𝓦𝓲𝓽𝓱 𝓛𝓸𝓿𝓮</p>
<p>For &ldquo;Hello world&rdquo;, the results are:</p>
<p class="example-line">Cursive script: ℋℯ𝓁𝓁ℴ 𝓌ℴ𝓇𝓁𝒹</p>
<p class="example-line">Bold cursive: 𝓗𝓮𝓵𝓵𝓸 𝔀𝓸𝓻𝓵𝓭</p>
<p>If your priority is a soft, formal mood, start with Cursive script. If the text must remain clearer at a smaller size, try Bold cursive first. Preview the actual result on the device where people will see it rather than choosing only by how it looks in the generator.</p></div>

<div class="reveal"><h2>Where to use cursive script letters</h2>
<p>Cursive text works well when appearance and mood matter more than compact, everyday readability. A short bio line can give a profile a more personal style. A display name can stand out visually, provided the platform accepts the characters. A greeting, caption or signature-style sign-off can also benefit from the flowing script appearance.</p>
<p>You can use the generator to prepare wording for an invitation, including a wedding invitation draft. However, treat the copied result as a wording preview, not finished print artwork: the characters have fixed spacing and do not join like real pen handwriting. For a final printed invitation, a designer or calligrapher should set the type properly so the spacing and letter connections look intentional.</p>
<p>Cursive script is best kept to a few words. A long paragraph in decorative lettering takes more effort to read, especially on a small screen. For a greeting or invitation message, consider using cursive for a short heading or sign-off and ordinary text for the main details.</p></div>

<div class="reveal"><h2>Unusual letters and other limits</h2>
<p>Some letters in the lighter Cursive script style come from Unicode&rsquo;s Letterlike Symbols block rather than the mathematical script alphabet. This is normal Unicode behaviour, not a conversion error.</p>
<p>The affected capital letters are <strong>B, E, F, H, I, L, M and R</strong>. Their Unicode forms are ℬ, ℰ, ℱ, ℋ, ℐ, ℒ, ℳ and ℛ. The lowercase letters e, g and o also use Letterlike Symbols: ℯ, ℊ and ℴ.</p>
<p>These characters can look more like ornate symbols than familiar handwriting to readers who do not recognise them. If a name begins with one of the unusual capitals, preview it at its actual display size before using it.</p>
<p>Digits and punctuation stay upright and plain in both styles because mathematical script defines letters only, so dates and prices can look mixed when placed beside cursive lettering. Accented letters are handled; for example, café converts sensibly while keeping its accent.</p>
<p>There is another important difference from real handwriting: the letters do not truly connect. Each Unicode character is separate, with fixed spacing that cannot be adjusted or kerned like professional type. The result gives you a script-like wording preview, not a substitute for custom lettering or final print design.</p></div>

<div class="reveal"><h2>Readability, accessibility and search</h2>
<p>Cursive is the least legible style family on this site, particularly for readers with dyslexia or low vision. Keep decorative script to short phrases and use ordinary text for anything essential. Bold cursive may be easier to distinguish at phone size, but it is still stylised Unicode text rather than a standard typeface.</p>
<p>Most apps and phones can display many Unicode script characters, but font support varies. Some devices may show empty boxes where a font does not contain a particular character. If that happens, try the other weight, because the two styles use different Unicode characters.</p>
<p>Screen readers may read script letters inconsistently or skip them. Search engines also treat these characters as different from ordinary A–Z letters, so keep essential information, dates, prices and searchable names in plain text, with a plain version nearby.</p>
<p>Test usernames before relying on them. Some platforms accept script characters in display names but do not permit them in the underlying account handle.</p>
<p>For other text effects, the site also provides the <a href="../small-text-generator/">Small Text Generator</a>, <a href="../tiny-text-generator/">Tiny Text Generator</a>, <a href="../gothic-text-generator/">Gothic Text Generator</a>, <a href="../italic-text-generator/">Italic Text Generator</a>, <a href="../strikethrough-text-generator/">Strikethrough Text Generator</a>, <a href="../superscript-generator/">Superscript Generator</a>, <a href="../subscript-generator/">Subscript Generator</a>, <a href="../upside-down-text-generator/">Upside Down Text Generator</a> and <a href="../glitch-text-generator/">Glitch Text Generator</a>.</p></div>
"""

CURSIVE_STEPS = [
 "Type or paste your text. Enter a name, greeting or short phrase into the input area; the maximum input length is 2,000 characters.",
 "Compare both styles. Cursive script and Bold cursive update live as you type. Use the filter tabs to view one style at a time, or choose All styles to see both together.",
 "Copy your preferred result. Press its Copy button or click the result itself to copy the text.",
 "Paste and check the appearance. Try the result in your bio, message or other destination and view it at phone size. If characters appear as empty boxes, try the other weight.",
]

CURSIVE_NOTE = ("You can use Remove styling to return converted text to plain text, "
                "or Clear to empty the input. The character count shows the "
                "remaining space for Instagram bios (150), TikTok bios (80) and "
                "X posts (280). Recent copies keeps your last 10 copies in your "
                "browser only. Typed text stays available during the current "
                "browser tab session as you move between this site's tool pages; "
                "it is never uploaded.")

CURSIVE_FAQS = [
 ("Is cursive text a font I need to install?",
  "No. The generator uses Unicode mathematical script characters, which are copied as text. You do not need to install a font, download an image or use a special formatting toolbar."),
 ("Which cursive style is more readable?",
  "Bold cursive is generally the safer choice for small displays, bios and captions because its strokes are thicker. Cursive script has a lighter, more delicate appearance and is better suited to short wording shown at a larger size."),
 ("Why do some capital letters look unusual?",
  "In the lighter Cursive script style, capitals B, E, F, H, I, L, M and R use characters from Unicode's Letterlike Symbols block. These ornate forms are part of the character set, not a bug. Preview names beginning with these letters at their intended size."),
 ("Can I use cursive for wedding invitations?",
  "Yes, you can use it to preview invitation wording or create a short decorative heading. For final printed invitations, have a designer or calligrapher set the type properly, because the generated characters have fixed spacing and do not connect like real handwriting."),
 ("Will people find my name if it is in cursive?",
  "Not necessarily. Search engines treat Unicode script letters differently from ordinary A–Z characters. Keep a plain-text version of your name nearby, and test whether the platform accepts script letters in a display name or username."),
 ("Is the generator free?",
  "Yes. It is free, with no sign-up, watermark or installation required. Conversion runs entirely in your browser, and your text is never uploaded."),
]


UPSIDE_INTRO = [
 "Want to make a chat message, bio or caption look upside down? This Upside Down Text Generator flips ordinary typing into reversed Unicode characters you can copy and paste. It is useful for visual jokes, playful profile lines, usernames and casual spoiler hiding. Short phrases are easiest to decode: friends can tilt their phones or turn their heads to read the message.",
 "The tool has one style: Upside down. Your result updates instantly as you type, with no convert button. Copy it using the Copy button or by clicking the result, then paste it into most apps that support the characters. It is free, needs no sign-up or installation, has no watermark and runs entirely in your browser. Your text is never uploaded.",
]

UPSIDE_CONTENT = """
<div class="reveal"><h2>How does upside down text work?</h2>
<p>Upside down text is not simply a normal sentence rotated as an image. The generator replaces letters with Unicode characters that resemble rotated versions of the originals, then reverses the order of the entire string.</p>
<p>For example, the lowercase letter a becomes ɐ, e becomes ǝ and h becomes ɥ. These look-alike characters come from Unicode phonetic alphabets and turned-letter blocks. Since turning a complete line over also swaps its left-to-right order, the generator reverses the character sequence after applying the replacements.</p>
<p>Punctuation changes direction too. A question mark becomes ¿, while an exclamation mark becomes ¡. This helps punctuation appear correctly when the flipped sentence is viewed upside down. Digits rotate into rough equivalents, so numbers remain recognisable in the flipped line.</p>
<p>Here are three examples from the tool:</p>
<p class="example-line">&ldquo;turn me over&rdquo; becomes ɹǝʌo ǝɯ uɹnʇ</p>
<p class="example-line">&ldquo;Hello world!&rdquo; becomes ¡plɹoʍ ollǝH</p>
<p class="example-line">&ldquo;What?&rdquo; becomes ¿ʇɐɥM</p>
<p>The result is actual Unicode text rather than a picture. You can select it, copy it and paste it into a message or profile field without needing an image editor.</p></div>

<div class="reveal"><h2>Why flip text? Jokes, spoilers and profile signatures</h2>
<p>The main appeal of upside down writing is the moment it takes someone to recognise the message. A short line in a group chat can create a visual joke because readers have to pause, tilt their heads and work out what it says.</p>
<p>It can also make a playful bio line or caption look different from ordinary text. Some people use flipped characters for a signature-style line, clan tags or usernames, provided the platform accepts the Unicode characters. You can also put answers at the bottom of a worksheet to make them less immediately visible.</p>
<p>Another use is casual spoiler hiding. In an app without a dedicated spoiler tag, flipped text can make an answer or plot detail less obvious at first glance. It is a visual effect, not a security feature: anyone who recognises the trick can decode it.</p>
<p>The generator is designed for short messages and decorative text rather than long passages. A few words can be fun to decipher; a large block of upside down writing quickly becomes difficult to follow.</p></div>

<div class="reveal"><h2>Keep flipped text easy to read</h2>
<p>A good upside down message should be a small puzzle, not a reading test. Five or six words usually provide enough of a challenge without making the reader work through a full paragraph. Short captions and punchlines are generally more effective than long explanations.</p>
<p>Some rotated letters can resemble other letters. For example, p and d can swap roles visually, as can b and q. This can make a word confusing even when the character mapping is correct. If a word looks ambiguous when flipped, try a synonym that produces a clearer shape.</p>
<p>Do not judge the result only while looking at it upright on your screen. Paste the text where you plan to use it, then physically tilt your phone and see whether the message reads naturally. Your eyes are the final judge of whether the joke lands.</p>
<p>The tool also handles accented letters where the base character can be converted. For example, café converts sensibly while keeping its accent. A few capital letters do not have true rotated forms, so they remain recognisable rather than appearing perfectly turned.</p></div>

<div class="reveal"><h2>Spoilers and playful hiding: a curtain, not a lock</h2>
<p>Upside down text can hide a message from a casual glance, but it does not protect private information. It is more like a curtain than a lock. Anyone can copy the flipped characters and paste them back into this generator to reveal the original wording.</p>
<p>Flipping back is straightforward for the letters and digits produced by this tool. When you paste those flipped characters into the input box, the letter mapping reverses and restores the original phrase. However, punctuation such as ¡ and ¿ does not automatically return to its original orientation, so a restored sentence may keep its upside down punctuation marks.</p>
<p>Use the effect for jokes, casual spoilers and playful presentation. Do not use it to conceal passwords, personal details or genuinely sensitive information. If a platform provides a proper spoiler feature, that is a better choice when you want to control what other people see.</p></div>

<div class="reveal"><h2>Compatibility, accessibility and search limits</h2>
<p>Most apps that support the relevant Unicode characters can display upside down text, but compatibility varies. Some apps and older game clients may not have fonts containing particular phonetic characters. These can appear as empty boxes instead of letters. Short phrases using common characters have the best chance of displaying correctly.</p>
<p>Screen readers may announce flipped characters by their phonetic names or skip them. That makes this style unsuitable for essential instructions or information that everyone needs to understand. Keep an upright, plain-text version nearby when clarity matters.</p>
<p>Search engines also treat flipped Unicode characters differently from ordinary A–Z letters. A name or keyword written upside down may not be recognised or searched like its normal spelling, so keep important information and searchable names upright.</p>
<p>If you want to use flipped characters in a username, test the platform first. Some services allow Unicode in display names but reject it in the underlying account handle.</p>
<p>For other text effects, the site also provides the <a href="../small-text-generator/">Small Text Generator</a>, <a href="../tiny-text-generator/">Tiny Text Generator</a>, <a href="../gothic-text-generator/">Gothic Text Generator</a>, <a href="../italic-text-generator/">Italic Text Generator</a>, <a href="../strikethrough-text-generator/">Strikethrough Text Generator</a>, <a href="../superscript-generator/">Superscript Generator</a>, <a href="../subscript-generator/">Subscript Generator</a>, <a href="../cursive-text-generator/">Cursive Text Generator</a> and <a href="../glitch-text-generator/">Glitch Text Generator</a>.</p></div>
"""

UPSIDE_STEPS = [
 "Type or paste a short phrase. Enter the message, joke, caption or profile wording you want to flip; the input limit is 2,000 characters.",
 "Watch the result update live. The generator replaces letters with rotated Unicode look-alikes and reverses their order automatically. There is no separate conversion step.",
 "Copy the flipped text. Press the Copy button or click the result itself to copy it.",
 "Paste and check the effect. Put the text into your chat, bio or caption, then tilt your phone to check that the wording is readable and the joke works.",
]

UPSIDE_NOTE = ("You can use Remove styling to turn the converted text back into "
               "plain text, or Clear to empty the input. The character count shows "
               "remaining space for Instagram bios (150), TikTok bios (80) and "
               "X posts (280). Recent copies stores the last 10 copies in your "
               "browser only. Your typed text stays available during the current "
               "browser tab session as you move between this site's tool pages; "
               "it is never uploaded.")

UPSIDE_FAQS = [
 ("How do you flip text upside down?",
  "The generator replaces letters with rotated-looking Unicode characters and reverses their order. It also changes punctuation where a flipped version is available, producing text that can be read by tilting your head or turning your phone."),
 ("Can I flip upside down text back to normal?",
  "Yes. Paste the flipped letters and digits from this generator into its input box, and the character mapping restores the original phrase. Flipped punctuation such as ¡ and ¿ may remain upside down."),
 ("Why does the word order reverse?",
  "Turning a complete line of writing upside down swaps its left-to-right direction. Reversing the character order helps the result read correctly when viewed from the opposite orientation."),
 ("Where can I paste upside down text?",
  "You can try it in chats, social media bios, captions, display names and other text fields that support the Unicode characters. Compatibility varies, so check the pasted result. Some platforms accept flipped letters in display names but not in account handles."),
 ("Is upside down text accessible?",
  "Not reliably. Screen readers may read the characters by their phonetic names or skip them. Keep important instructions, essential information and searchable names in ordinary upright text."),
 ("Is the generator free?",
  "Yes. It is free to use, with no sign-up, watermark or installation required. Conversion runs entirely in your browser, and your text is never uploaded."),
]


GLITCH_INTRO = [
 "Want corrupted-looking text for a gaming profile, clan tag, horror title, music post or joke about technology breaking? This Glitch Text Generator adds stacked Unicode marks to ordinary letters, creating the distorted appearance known as glitch or zalgo text. Choose Light glitch for a name people still need to recognise, Medium glitch for the classic corrupted look, or Heavy glitch for a more extreme effect.",
 "All three styles update instantly as you type, with no convert button. Copy a result using its Copy button or click the result itself. The generator is free, requires no sign-up or installation, adds no watermark and runs entirely in your browser. Your text is never uploaded.",
]

GLITCH_CONTENT = f"""
<div class="reveal"><h2>What is glitch text or zalgo text?</h2>
<p>Glitch text, often called zalgo text, is ordinary writing covered with unusual marks that appear above, below and through the letters. The effect became popular through an internet meme and is now used to imitate corrupted files, failing screens and broken digital messages.</p>
<p>The letters themselves remain ordinary. The generator attaches combining Unicode diacritical marks after each character. These marks stack around the original letter, creating the distorted appearance without replacing the underlying alphabet.</p>
<p>The three intensities control how many marks are attached to each character:</p>
<ul>
<li><strong>Light glitch:</strong> 2 combining marks per character.</li>
<li><strong>Medium glitch:</strong> 5 combining marks per character.</li>
<li><strong>Heavy glitch:</strong> 10 combining marks per character.</li>
</ul>
<p>Unicode allows combining marks to stack without a strict limit, which is why a single letter can appear surrounded by a tower of accents and strokes. Spaces between words stay clean in all three styles. Digits and punctuation receive marks too, because the effect attaches to characters rather than only letters.</p>
<p>Accented letters are handled as well. For example, café converts sensibly, keeping its accent underneath the additional marks.</p></div>

<div class="reveal"><h2>Light vs medium vs heavy glitch</h2>
<p>The right intensity depends on whether your priority is recognition or visual distortion. More marks create a stronger corrupted appearance, but they also make the original wording harder to read.</p>
<p>Light glitch looks unstable while remaining readable at a glance. It is the best option for usernames and display names that people still need to recognise. If you want a small corrupted effect without losing the word, start here.</p>
<p>Medium glitch creates the classic zalgo appearance. Marks extend above and below the writing line, making the text look more chaotic. Readability drops, and the distorted mood becomes more important than quick recognition. It works well for a horror or music title and a short dramatic message.</p>
<p>Heavy glitch pushes the effect towards abstraction. Its dense marks can become difficult to read and may overlap neighbouring lines in some apps. Use it for a single word or title rather than instructions, names people must identify or important information.</p>
<p>Here is the exact output for &ldquo;Hello world&rdquo; in all three styles:</p>
<p class="example-line">Light glitch: {convert("Hello world", "glitchLight")}</p>
<p class="example-line">Medium glitch: {convert("Hello world", "glitchMedium")}</p>
<p class="example-line">Heavy glitch: {convert("Hello world", "glitchHeavy")}</p>
<p>If the text needs to remain recognisable, choose Light. For a stronger horror-style appearance, compare Medium and Heavy before copying.</p></div>

<div class="reveal"><h2>Where glitch text works best</h2>
<p>Glitch lettering is most effective when it has a clear purpose. It can give a gaming profile or clan tag a corrupted-machine identity, make a character name look unusual, or add an unsettling title to a horror or electronic music post.</p>
<p>In a chat, one corrupted word can work like a sound effect for a voice breaking up or a system malfunctioning. A short bio line can also use the effect to create a broken-machine mood. Heavy glitch is better suited to a single title or word than a full profile description.</p>
<p>Restraint is part of the design. One glitched word inside a normal sentence attracts attention because the surrounding text is clean. A whole corrupted paragraph is much harder to read, and many readers will simply skip it.</p>
<p>Think about the purpose before choosing the intensity. If someone needs to recognise your gaming name, use Light glitch. If the text is only there to create atmosphere, Medium or Heavy may suit it better.</p></div>

<div class="reveal"><h2>Why glitch text looks different in each app</h2>
<p>The copied Unicode characters are the same, but apps and devices do not necessarily render stacked marks in the same way. Each app uses its own fonts and text layout behaviour, which affects how far the marks can extend beyond the normal letter height.</p>
<p>Some apps clip tall stacks to the line height. This cuts off the upper or lower parts of the effect. Other apps allow marks to overflow into the lines above or below, making neighbouring text overlap. A result that looks dramatic in one text field may look crowded or incomplete somewhere else.</p>
<p>This is why checking the pasted result matters. Preview it in the actual app, especially at phone size. Look at the line spacing as well as the individual letters. If the marks are clipped or overlap nearby text, move down from Heavy to Medium or Light.</p></div>

<div class="reveal"><h2>Character limits, accessibility and search</h2>
<p>Glitch text can be much longer than the original input because every character carries additional combining marks. For &ldquo;Hello world&rdquo;, 11 characters typed become 31 copied characters in Light glitch, 61 in Medium and 111 in Heavy. This matters when a platform limits the length of a bio, username or post.</p>
<p>Screen readers may announce every combining mark or give up entirely. Glitch text is also difficult for readers with visual sensitivities, making it the least accessible style on this site. Keep essential instructions and information in ordinary text.</p>
<p>Search engines treat marked characters differently from standard A–Z letters. Important keywords and searchable names should stay plain, with a normal spelling kept nearby in your bio or profile.</p>
<p>Usernames need particular care. Platforms may reject combining marks, strip them out or display them inconsistently across devices. Test the exact name on the platform before relying on it, and prefer Light glitch when recognition matters.</p>
<p>For other text effects, the site also provides the <a href="../small-text-generator/">Small Text Generator</a>, <a href="../tiny-text-generator/">Tiny Text Generator</a>, <a href="../gothic-text-generator/">Gothic Text Generator</a>, <a href="../italic-text-generator/">Italic Text Generator</a>, <a href="../strikethrough-text-generator/">Strikethrough Text Generator</a>, <a href="../superscript-generator/">Superscript Generator</a>, <a href="../subscript-generator/">Subscript Generator</a>, <a href="../cursive-text-generator/">Cursive Text Generator</a> and <a href="../upside-down-text-generator/">Upside Down Text Generator</a>.</p></div>
"""

GLITCH_STEPS = [
 "Type or paste your text. Enter a word or short phrase in the input area; the maximum input length is 2,000 characters.",
 "Compare the three intensities. Light glitch, Medium glitch and Heavy glitch update live as you type. Use the filter tabs to view one style at a time, or select All styles to see every result together.",
 "Copy your preferred result. Press its Copy button or click the result itself to copy the corrupted text.",
 "Paste and check the display. Try it in your gaming profile, chat, bio or caption. Check readability and line spacing at phone size. If the marks clip or overlap, choose a lower intensity.",
]

GLITCH_NOTE = ("You can use Remove styling to strip the marks and return to "
               "plain text, or Clear to empty the input. The character count "
               "shows remaining space for Instagram bios (150), TikTok bios "
               "(80) and X posts (280). Recent copies stores the last 10 "
               "copies in your browser only. Typed text stays available "
               "during the current browser tab session as you move between "
               "this site's tool pages; it is never uploaded.")

GLITCH_FAQS = [
 ("What is zalgo or glitch text?",
  "Zalgo text is ordinary writing with stacked Unicode combining marks attached to its characters. The marks extend above, below and through letters to create a corrupted or distorted appearance. The original letters remain underneath the effect."),
 ("Which glitch level should I use?",
  "Choose Light glitch when people need to recognise the text, especially for usernames and display names. Medium gives the classic zalgo appearance, while Heavy creates a dense effect best kept to a single word or title."),
 ("Why does glitch text look different in each app?",
  "Apps handle stacked Unicode marks differently. Some clip the marks to the line height, while others allow them to overflow into neighbouring lines. Paste the result into your intended app and check it before using it."),
 ("Can I use glitch text in a username?",
  "You can try it, but platform support varies. Some services reject combining marks, remove them or display them inconsistently. Test the exact username on the platform and start with Light glitch for better recognition."),
 ("Is glitch text accessible?",
  "Not reliably. Screen readers may announce every mark or skip the text, and dense stacks can be difficult for readers with visual sensitivities. Keep essential information and searchable names in plain text."),
 ("Is the generator free?",
  "Yes. It is free to use, with no sign-up, watermark or installation required. Conversion runs entirely in your browser, and your text is never uploaded."),
]


def home_page():
    import base64 as _hb64
    _hero=[("typewriter","Close-up of typewriter letter keys"),
           ("specimen","Historic type specimen page"),
           ("press","Metal printing press letters"),
           ("calligraphy","Handwritten calligraphy on coloured paper")]
    hero_photos="".join(
        f'<span class="photo"><img src="data:image/webp;base64,'
        f'{_hb64.b64encode((pathlib.Path(ROOT)/"assets"/"cards"/f"{n}.webp").read_bytes()).decode()}" '
        f'alt="{a}" width="560" height="560" decoding="async" '
        f'{"fetchpriority=\"high\"" if i==0 else "loading=\"lazy\""}></span>'
        for i,(n,a) in enumerate(_hero))
    numbered = []
    for i, t in enumerate(TOOLS, 1):
        style = TOOL_STYLES[t["slug"]][0]
        tags = "".join(f'<span class="ptag">{esc(STYLES[x][0])}</span>'
                       for x in TOOL_STYLES[t["slug"]][:3])
        side = "from-left" if i % 2 else "from-right"
        photos=["phone","typewriter","specimen","laptop","press","neon","chemistry","calligraphy","reflection","glitch"]
        alts=["Typing a message on a smartphone","Close-up of a typewriter key","Historic type specimen page","Typing on a vintage typewriter","Metal printing press letters","Neon letter sign","Researcher preparing a reaction in a small test tube","Handwritten calligraphy on coloured paper","Monument reflected upside down in still water at night","Glitched text on a train station display"]
        pi=i-1; ph=photos[pi]
        import base64 as _b64
        img=_b64.b64encode((pathlib.Path(ROOT)/"assets"/"cards"/f"{ph}.webp").read_bytes()).decode()
        numbered.append(
            f'<a class="numrow reveal {side}" style="--d:{(i % 3) * 0.08:.2f}s" href="{t["slug"]}/">'
            f'<span class="no">{i:02d}</span>'
            f'<span class="photo"><img src="data:image/webp;base64,{img}" alt="{alts[pi]}" loading="lazy" decoding="async" width="560" height="240">'
            f'<span class="sample">{esc(convert(t["example"], style))}</span></span>'
            f'<span class="body"><h3>{t["name"]}</h3><p>{esc(t["desc"])}</p>'
            f'<span class="ptags">{tags}</span>'
            f'<span class="more">Open Tool</span></span></a>')
    body = f"""
<main>
<div class="hero"><div class="wrap"><div class="grid">
<div>
<h1>Small text<br>that <span class="lime">stands out</span><br>anywhere.</h1>
<p class="lead">Type once and get small caps, tiny letters, gothic, cursive
and six more copy-and-paste styles. Free, instant, and nothing you type
leaves your browser.</p>
<div class="cta"><a class="btn" href="#tool">Make small text <span class="arr">&rarr;</span></a>
<a class="btn ghost" href="#tools">See all 10 tools</a></div>
</div>
<div class="hero-photos">{hero_photos}</div>
</div></div></div>

<section id="tool"><div class="wrap">
<span class="eyebrow">Try it now</span>
<h2 class="two-tone reveal"><span class="lime">Type it.</span> Copy it. Paste it.</h2>
<p>Type or paste your normal text into the Small Text Generator and instantly turn it into smaller-looking Unicode characters. Choose from small caps, superscript, subscript, bold, circled or underlined styles, then copy and paste your result into your Instagram bio, TikTok profile, caption, username or chat. Your text updates live as you type, so there is no convert button to press.</p>
{tool_widget('small-text-generator', 'Hello world')}
<p>This free Small Text Generator works directly in your browser. There is no sign-up, no watermark and nothing to install. Your text is never uploaded to a server. Pick a style, click Copy or select a result to copy it, and use your new text wherever you want.</p>
<div class="stats">
<div class="stat"><b data-countup="10">10</b><span>free text tools</span></div>
<div class="stat"><b data-countup="20">20</b><span>copy-paste styles</span></div>
<div class="stat"><b>0</b><span>sign-ups or watermarks</span></div>
<div class="stat"><b data-countup="100" data-suffix="%">100%</b><span>converted in your browser</span></div>
</div>
</div></section>

<section class="alt" id="tools"><div class="wrap">
<span class="eyebrow">All tools</span>
<h2 class="two-tone reveal"><span class="lime">What we do.</span> How we help.</h2>
<p>One family of Unicode text styles, each with its own page, honest limits
and examples generated by the same engine that powers the tool.</p>
<div class="rows-list">{''.join(numbered)}</div>
</div></section>

{HOME_CONTENT}

<section class="dark"><div class="wrap">
<span class="eyebrow">Why people trust it</span>
<h2 class="two-tone reveal"><span class="lime">Small text,</span> made honestly.</h2>
<div class="wide-panel reveal"><div class="big">{esc(convert('Type it. Copy it. Paste it anywhere.', 'smallCaps'))}</div>
<div class="ptags" style="justify-content:center"><span class="ptag">Free</span><span class="ptag">No sign-up</span><span class="ptag">In your browser</span><span class="ptag">Copy &amp; paste</span></div></div>
<div class="trust-cards">
<div class="trust-card reveal from-left"><div class="dot">1</div><h3>Private by design</h3><p>Conversion happens in your browser. Your text is never uploaded, stored on a server or seen by us.</p></div>
<div class="trust-card reveal" style="--d:.1s"><div class="dot">2</div><h3>Honest limits</h3><p>Where Unicode has no true small letter, each tool page says so plainly instead of silently dropping characters.</p></div>
<div class="trust-card reveal from-right" style="--d:.2s"><div class="dot">3</div><h3>Built to keep</h3><p>Real Unicode characters travel with your text into bios, captions and chats — no font to install, nothing to expire.</p></div>
</div>
</div></section>

<section class="alt"><div class="wrap">
<span class="eyebrow">Questions</span>
<h2 class="two-tone reveal">Frequently <span class="lime">asked questions</span></h2>
{faq_html(HOME_FAQS)}
</div></section>
</main>"""
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "name": SITE, "url": f"{BASE}/",
         "publisher": {"@type": "Person", "name": OWNER}},
        {"@type": "WebApplication", "name": SITE,
         "applicationCategory": "UtilitiesApplication",
         "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0"}},
        faq_schema(HOME_FAQS)]}
    return shell("", "Small Text Generator — Small, Tiny, Gothic and Cursive Text",
                 "Free small text generator with 10 copy-and-paste tools: small caps, "
                 "tiny text, gothic, italic, strikethrough, superscript, subscript, "
                 "cursive, upside down and glitch text.",
                 body, schema, "")

def tool_page(t):
    slug = t["slug"]
    styles = TOOL_STYLES[slug]
    sections = []
    for i, (h, paras) in enumerate(t["sections"]):
        ps = "".join(f"<p>{esc(p)}</p>" for p in paras)
        sections.append(f'<div class="reveal"><h2>{esc(h)}</h2>{ps}</div>')
        if i == 1:
            ex_rows = "".join(
                f'<div>{STYLES[s][0]}: <span class="out">{esc(convert(t["example"], s))}</span></div>'
                for s in styles)
            sections.append(
                f'<div class="example"><p class="in">Example input: '
                f'&ldquo;{esc(t["example"])}&rdquo;</p>{ex_rows}</div>')
    if slug == "small-text-generator":
        sections = [SMALL_CONTENT]
        step_items, faqs, intro_paras = SMALL_STEPS, SMALL_FAQS, SMALL_INTRO
        note = f"<p>{esc(SMALL_NOTE)}</p>"
    elif slug == "tiny-text-generator":
        sections = [TINY_CONTENT]
        step_items, faqs, intro_paras = TINY_STEPS, TINY_FAQS, TINY_INTRO
        note = f"<p>{esc(TINY_NOTE)}</p>"
    elif slug == "gothic-text-generator":
        sections = [GOTHIC_CONTENT]
        step_items, faqs, intro_paras = GOTHIC_STEPS, GOTHIC_FAQS, GOTHIC_INTRO
        note = f"<p>{esc(GOTHIC_NOTE)}</p>"
    elif slug == "italic-text-generator":
        sections = [ITALIC_CONTENT]
        step_items, faqs, intro_paras = ITALIC_STEPS, ITALIC_FAQS, ITALIC_INTRO
        note = f"<p>{esc(ITALIC_NOTE)}</p>"
    elif slug == "strikethrough-text-generator":
        sections = [STRIKE_CONTENT]
        step_items, faqs, intro_paras = STRIKE_STEPS, STRIKE_FAQS, STRIKE_INTRO
        note = f"<p>{esc(STRIKE_NOTE)}</p>"
    elif slug == "superscript-generator":
        sections = [SUPER_CONTENT]
        step_items, faqs, intro_paras = SUPER_STEPS, SUPER_FAQS, SUPER_INTRO
        note = f"<p>{esc(SUPER_NOTE)}</p>"
    elif slug == "subscript-generator":
        sections = [SUB_CONTENT]
        step_items, faqs, intro_paras = SUB_STEPS, SUB_FAQS, SUB_INTRO
        note = f"<p>{esc(SUB_NOTE)}</p>"
    elif slug == "cursive-text-generator":
        sections = [CURSIVE_CONTENT]
        step_items, faqs, intro_paras = CURSIVE_STEPS, CURSIVE_FAQS, CURSIVE_INTRO
        note = f"<p>{esc(CURSIVE_NOTE)}</p>"
    elif slug == "upside-down-text-generator":
        sections = [UPSIDE_CONTENT]
        step_items, faqs, intro_paras = UPSIDE_STEPS, UPSIDE_FAQS, UPSIDE_INTRO
        note = f"<p>{esc(UPSIDE_NOTE)}</p>"
    elif slug == "glitch-text-generator":
        sections = [GLITCH_CONTENT]
        step_items, faqs, intro_paras = GLITCH_STEPS, GLITCH_FAQS, GLITCH_INTRO
        note = f"<p>{esc(GLITCH_NOTE)}</p>"
    else:
        step_items, faqs, intro_paras, note = t["steps"], t["faqs"], t["intro"], ""
    steps = "".join(f"<li>{esc(s)}</li>" for s in step_items)
    others = [x for x in TOOLS if x["slug"] != slug]
    idx = TOOLS.index(t)
    related = [others[(idx + k) % len(others)] for k in range(3)]
    cards = "".join(
        f'<a class="card reveal" href="../{r["slug"]}/">'
        f'<div class="sample">{esc(convert(r["example"], TOOL_STYLES[r["slug"]][0]))}</div>'
        f'<h3>{r["name"]}</h3><p>{esc(r["desc"])}</p></a>' for r in related)
    intro = "".join(f"<p>{esc(p)}</p>" for p in intro_paras)
    body = f"""
<main><div class="wrap">
<p class="crumbs"><a href="../">Home</a> &rsaquo; {t['name']}</p>
<section style="padding-top:26px">
<span class="eyebrow">Free tool</span>
<h1>{esc(t['h1'])}</h1>
{intro}
{tool_widget(slug, t['example'])}
</section>
<section class="alt" style="border-radius:24px;padding-left:34px;padding-right:34px">
{''.join(sections)}
<h2>How to use it</h2>
<ol class="steps">{steps}</ol>
{note}
</section>
<section>
<span class="eyebrow">Questions</span>
<h2>{t['name']} FAQ</h2>
{faq_html(faqs)}
<h2>Keep going</h2>
<div class="cards">{cards}</div>
</section>
</div></main>"""
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebApplication", "name": t["name"],
         "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any",
         "offers": {"@type": "Offer", "price": "0"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE}/"},
            {"@type": "ListItem", "position": 2, "name": t["name"],
             "item": f"{BASE}/{slug}/"}]},
        faq_schema(faqs)]}
    return shell("../", t["title"], t["desc"], body, schema, slug + "/")

COMPANY = {
 "privacy": ("Privacy Policy", "What this site collects: almost nothing, and here is the detail.", [
   ("", [
     "The short version is simple: the text you type into these tools never leaves your device, there are no accounts to create, and this site sets no tracking cookies. This page explains the details in plain English, including the small amount of information your browser stores locally so the tools can work conveniently.",
     f"Small Text Generator is an independent site built and maintained by {OWNER}. It is not affiliated with Instagram, TikTok, Discord, WhatsApp or any other platform named in its guides. The related [[cookie-policy|Cookie Policy]] and [[terms|Terms of Use]] pages cover browser storage and permitted use in more detail."]),
   ("Your text stays on your device", [
     "Every conversion runs entirely in your browser using JavaScript. When you type a name, caption or phrase into a tool, the styled results are produced on your phone or computer. That text is not sent to a server, is not seen by the site owner, and is not added to any database.",
     "There are also no accounts, sign-ups, comment forms or contact form on this site. Because of that, the site does not hold your name, password, profile or a list of registered users. You can use every tool without identifying yourself."]),
   ("What is stored in your browser", [
     "Three small items are stored by your browser. First, your current typed text is kept in session storage for the current browser tab session, so the same phrase can follow you when you move between this site's tool pages. Second, the Recent copies list keeps your last 10 copied results in local storage. Those copies remain there until you clear the list with its clear button or clear this site's data in your browser settings. Third, if you dismiss the cookie notice, one small local-storage preference remembers that choice so the notice stays hidden.",
     "None of these items is transmitted anywhere by the site. They exist only in the browser you used. If you share a device with other people, remember that someone using the same browser profile may be able to see your Recent copies list. Clearing that list is the quickest way to remove it."]),
   ("Cookies", [
     "This site sets no tracking, advertising or analytics cookies of its own. The storage described above is browser storage rather than a cookie, but it is disclosed here so there is no confusion about what is saved. A cookie is normally sent back to a website with later requests; the local and session storage items used here are not sent to this site by the tools.",
     "At present the site also runs no analytics and shows no advertising. That means there are no advertising profiles, audience measurements or third-party trackers loaded by these pages."]),
   ("Third parties and your clipboard", [
     "Fonts load from Google Fonts. When your browser requests those font files, Google receives technical information such as your IP address and browser details, and handles that request under Google's own privacy policy. This is the only third-party request these pages make.",
     "The site's search works differently: it loads a search index file from this same site and matches your query inside your browser. Your search terms are not sent to an external search service. When you copy a result, it is written to your device clipboard; which other apps can read that clipboard depends on your device and its settings.",
     "As with any website, the hosting provider that serves these pages may process standard technical request data, such as an IP address and browser type, to deliver the pages and keep the service secure."]),
   ("If this ever changes", [
     "If analytics or advertising are ever added, this policy will be updated before any such service is switched on, and consent will be requested where the law requires it. The aim is that you should never discover a new tracker first and an explanation afterwards.",
     "You can remove everything this site has stored by clearing the Recent copies list and clearing browser site data for this site. The cookie notice will then simply appear once more."]),
   ("Questions about privacy", [
     f"If you have a privacy question, email mansoorchaudary71@gmail.com or use WhatsApp or phone at {PHONE}. If you contact the owner, he receives whatever you choose to send in that message. Please do not send passwords or sensitive personal information; none is needed to ask about this site."]),
 ]),
 "terms": ("Terms of Use", "The simple terms for using these free text tools.", [
   ("", [
     "By using Small Text Generator, you accept these terms. They are deliberately short: the tools are free, the text you create is yours, and you are responsible for where you paste it.",
     f"This is an independent site built and maintained by {OWNER}, offering 10 free text tools and 20 styles. It is not affiliated with Instagram, TikTok, Discord, WhatsApp or any other platform named in its guides. Data handling is explained in the [[privacy|Privacy Policy]], and the limits of styled text are explained in the [[disclaimer|Disclaimer]]."]),
   ("Using the tools and owning your output", [
     "Every tool is free of charge, with no sign-up, watermark or installation. Conversion runs entirely in your browser, so you can generate text for a bio, caption, username, chat message, poster draft or business name without creating an account.",
     "You may use the tools for personal or commercial text, without attribution. The output text is yours to paste wherever you like. The site does not claim ownership of the phrases you create, and it does not need credit when you publish them."]),
   ("Your responsibility for where you paste it", [
     "Styled Unicode text does not behave identically everywhere. Some platforms restrict special characters in usernames, remove combining marks, or treat heavily decorated text as spam. Those platforms' rules apply to your accounts, so check them before using a generated name or message in a place that matters.",
     "You are also responsible for the meaning of what you publish. A decorative style does not change the words underneath it, and using small, flipped or corrupted-looking letters does not make a statement anonymous or exempt it from a platform's rules."]),
   ("No warranty", [
     "The tools are provided as they are. Character rendering depends on fonts, apps and devices outside this site's control. A style that looks perfect here may appear as empty boxes elsewhere, lose its marks, or be rejected by a username field.",
     "Test important uses before committing to them. That includes a business name, a printed design, a tattoo wording preview or any account name that would be difficult to change later. The character maps aim to follow Unicode assignments, and corrections are applied when errors are reported, but no result can be guaranteed to display everywhere."]),
   ("Acceptable use", [
     "Do not use styled text to impersonate another person, evade platform safety filters, or hide required disclosures. Decorative text should never be the only copy of safety, price or legal information, because some readers and screen readers may not be able to interpret it.",
     "Automated scraping that degrades the site for other visitors is not permitted. Normal browsing, linking to these pages and sharing the tools with other people are welcome."]),
   ("Changes and questions", [
     "Tools and pages may be updated, added or retired at any time, and these terms may be revised as the site changes. Continuing to use the site after a revision means the revised terms apply to that later use.",
     f"Nothing on this site is sold, so there are no purchases, subscriptions or refunds to describe. If a future version ever adds a paid feature, these terms would need to explain it before anyone was asked to pay. Until then, the bargain stays exactly as stated above: free tools, your output, your responsibility for where it goes.",
     f"Questions about these terms can be sent to mansoorchaudary71@gmail.com or raised on WhatsApp or by phone at {PHONE}."]),
 ]),
 "cookie-policy": ("Cookie Policy", "No tracking cookies, and the three browser-storage items explained plainly.", [
   ("", [
     "The short version: this site sets no tracking cookies. It does use three small items of browser storage so the tools remember your current phrase, your recent copies and whether you dismissed the cookie notice. This page explains each one honestly.",
     "The wider picture, including Google Fonts and contacting the owner, is covered in the [[privacy|Privacy Policy]]."]),
   ("Cookies this site sets", [
     "This site sets no tracking, advertising or analytics cookies of its own. It currently runs no analytics and shows no advertising, so there is no advertising profile being built from your visits and no audience measurement script watching which tools you use.",
     "That does not mean your browser stores nothing at all. The items below are browser storage, which is related to cookies in purpose but different in behaviour: the site does not receive these stored values when you load a page."]),
   ("Browser storage we do use", [
     "First, dismissing the cookie notice saves one small local-storage preference. Its only job is to stop the notice reappearing on every visit. Second, the Recent copies list keeps your last 10 copied results in local storage. They stay there until you clear the list with its clear button or clear this site's data in your browser. Third, your current typed text is kept in session storage for the current browser tab session, so it can follow you between tool pages without being typed again.",
     "None of these items contains account information, because there are no accounts. None is transmitted anywhere by the site, and conversion itself runs entirely in your browser. Typed text is never uploaded. If you share a browser profile, another person using it may see the Recent copies list, so clear it when that matters."]),
   ("Third-party requests", [
     "Fonts load from Google Fonts. Google may set its own cookies or log the request under its own policies when serving those files, and it receives your IP address and browser details with the font request. That is the only third-party request these pages make.",
     "No advertising, analytics or social-media trackers are loaded by this site."]),
   ("Removing stored data", [
     "You can clear the Recent copies list from the tool pages, and clearing browser site data for this site removes the stored preference and the recent copies together. After that, the cookie notice will simply show once more, and the tools will start with an empty recent list.",
     "You do not need to accept anything to use the tools. Dismissing the notice only saves the preference described above; ignoring it does not block conversion, copying or search. Browser settings that block local storage may make the notice return and the recent list stay empty, but the generators themselves still work.",
     "If advertising or analytics are added in future, this policy will be rewritten first and consent will be requested where the law requires it."]),
 ]),
 "disclaimer": ("Disclaimer", "Limits of styled text and of the guidance on this site.", [
   ("", [
     "This disclaimer covers three honest limits: styled text is not guaranteed to render everywhere, platform guidance can age, and essential information should stay in plain text.",
     f"Small Text Generator is an independent tool site run by {OWNER}. It is not affiliated with Instagram, TikTok, Discord, WhatsApp or any other platform named in its guides; platform names appear only to explain where styled text can be pasted. Permitted use is covered by the [[terms|Terms of Use]], and how the tools are checked is covered by the [[methodology|Methodology]] page."]),
   ("Rendering is not guaranteed", [
     "Styled characters depend on the fonts and rules of the app they are pasted into. A result that displays perfectly here may appear as empty boxes, lose its marks, render unevenly or be rejected by another platform. Usernames are especially strict, because a service may accept decorative letters in a display name while refusing them in the underlying handle.",
     "Always preview important text where it will live, ideally at the size and on the device your audience will use. If one style fails, another often works, because different styles use different Unicode characters."]),
   ("Platform guidance can change", [
     "Guidance about platform behaviour reflects testing and public documentation at the time of writing. Platforms change their rules, fonts and character limits without notice, so compatibility notes are a starting point rather than a promise.",
     "Unicode itself also has gaps. Some letters have no true subscript form and therefore stay full size, while a few mathematical styles borrow characters from other blocks. The tool pages explain those gaps plainly instead of hiding them, so an uneven result is usually a character-set limit rather than a broken tool."]),
   ("Accessibility and search limits", [
     "Decorative Unicode text is often read poorly by screen readers and can be hard work for low-vision readers. Glitch and cursive styles are the most demanding, but even small caps can slow reading when used for long passages. Search engines also treat styled characters as different from ordinary letters, so a name written only in decorative characters may be difficult to find.",
     "Keep essential information, searchable names, instructions and important numbers in plain text. Styled text works best for decoration, emphasis and play, with the plain version kept nearby when recognition matters."]),
   ("Previews, not final artwork", [
     "Generated styles are a wording and mood preview for uses such as invitations or tattoo lettering, not final artwork. The characters have fixed spacing and do not join or kern like professionally set type. A designer, calligrapher or tattoo artist should set final lettering properly.",
     "Nothing in these guides is professional advice, and nothing here can promise how a third-party platform will treat a particular name or message. When the stakes are real, the platform's own current rules and a live preview are the deciding evidence.",
     "The tools themselves are free, run entirely in your browser, and never upload the text you type."]),
 ]),
 "about": ("About", "Who runs this small text generator and how it works.", [
   ("", [
     "Small Text Generator is a free set of copy-and-paste text tools for the places where formatting buttons do not exist. Type ordinary words, choose a style, copy the result, and paste it into a bio, caption, username or chat while keeping its look.",
     "The site exists because plain-text spaces removed bold, italic and size controls, but not the need for emphasis, hierarchy and play. Unicode characters fill part of that gap: they are real text, so they travel with a paste instead of depending on an editor."]),
   ("What this site is", [
     "There are 10 tools and 20 styles: small, tiny, gothic, italic, strikethrough, superscript, subscript, cursive, upside down and glitch. Some tools offer several weights or intensities, so you can compare a readable version with a more decorative one before copying.",
     "The tools are grouped by job rather than by novelty. Small and tiny styles shrink text, gothic and cursive dress it up, italic and strikethrough change its tone, superscript and subscript place it above or below the line, and upside down and glitch turn it into a joke or an effect. Each page explains the trade-offs of its own style instead of repeating a general sales pitch.",
     "Every tool runs entirely in your browser. Nothing you type is uploaded, there are no accounts or sign-ups, and the tools are free with no watermark or installation. A character count, recent copies list and remove-styling button are included because pasting styled text into real profiles needs those practical checks."]),
   ("Who runs it", [
     f"The site is built and maintained by {OWNER}. It is an independent project, not affiliated with Instagram, TikTok, Discord, WhatsApp or any other platform mentioned in the guides. Those names appear only because they are places where people paste the results.",
     "Being run by one named person also keeps the promises modest. There is no support desk pretending to be a team, and no invented company history behind the pages."]),
   ("How the tools stay honest", [
     "Worked examples on every page are generated by the same character maps that power the live tools, so the copy cannot promise output the tool does not produce. Where Unicode has gaps, such as missing subscript letters, the pages say so plainly and show the uneven result instead of hiding it.",
     "There are no fake reviews, ratings or user counts on this site. The only numbers shown are things visitors can count themselves: 10 tools and 20 styles. The [[methodology|Methodology]] page explains the checks, and the [[sources|Sources]] page lists where the characters and photographs come from."]),
   ("Corrections welcome", [
     "Small sites improve through specific reports. A note saying that a style looked wrong somewhere is hard to act on; a note naming the tool, the phrase, the app and the phone can usually be reproduced and fixed or documented the same day. Suggestions for clearer explanations are welcome too, especially where a Unicode gap surprised you.",
     "If a character renders wrongly on your device, or a guide overstates what a platform accepts, please report it through the [[contact|Contact]] page. The tool name, exact text, app and device are the details that make a correction possible."]),
 ]),
 "contact": ("Contact", "Email, WhatsApp and phone contact for Small Text Generator.", [
   ("", [
     "Questions, corrections and suggestions are welcome. Email is best for anything detailed, WhatsApp suits quick questions, and the phone number reaches the same person.",
     f"Email: mansoorchaudary71@gmail.com. Phone and WhatsApp: {PHONE}. The site is run by {OWNER}, and replies come from the owner directly. There is no support desk, ticket system or contact form behind this page."]),
   ("How to reach us", [
     "Use email when you need to paste an example, describe several steps, or report a character that rendered incorrectly. WhatsApp is easier for a short question or a screenshot from your phone. Calling is also fine when a conversation is simpler than typing.",
     "Every message is read, including short ones. Because one person runs the site, this page does not promise a reply time, opening hours or a guaranteed fix. A clear first message is the best way to get a useful answer."]),
   ("What to include in a bug report", [
     "For a rendering problem, include which tool you used, the exact text you converted, the app you pasted it into, and the phone or browser you used. A screenshot helps when the problem is visual, such as empty boxes, clipped glitch marks or letters that look uneven.",
     "That combination usually identifies the cause. A missing font, a platform restriction and a genuine bug on this site can look similar at first glance, but they need different fixes. Knowing the destination app is especially important for username problems, because display names and handles often follow different rules."]),
   ("Before you write", [
     "A short subject line helps: the tool name plus the problem, such as a gothic username showing boxes, is enough. If you are suggesting a new style, say where you would paste it and why the existing 20 styles do not cover that job. That context separates a genuine gap from a duplicate of a tool already here.",
     "Please do not send passwords or sensitive personal information. None is ever needed to report a problem with a text style. Typed tool text is never uploaded by the site, so the owner cannot see it unless you choose to include it in your message.",
     "If your question is about who runs the site, the [[about|About]] page gives the short answer. If it is about stored browser data, the [[privacy|Privacy Policy]] explains what is kept on your device and how to remove it. Writing in plain language is completely fine; technical vocabulary is not required to report a problem clearly."]),
 ]),
 "methodology": ("Methodology", "How the character maps and examples on this site are built and checked.", [
   ("", [
     "One character map per style drives both the live tool and its examples. That single decision is the whole method: if the map changes, the tool and the documentation change together.",
     "This page explains how the 20 styles across 10 tools are defined, how Unicode gaps are handled, and which checks run before anything is published. Where the characters come from is listed separately on the [[sources|Sources]] page."]),
   ("One map, everywhere", [
     "Each style is defined once as a character map. Small caps come from phonetic alphabets; superscript and subscript from modifier, phonetic and chemistry-related blocks; gothic, italic and cursive from mathematical alphanumeric symbols; strikethrough and glitch from combining marks attached to ordinary letters; and upside down from turned-letter sets with the whole string reversed.",
     "The live JavaScript engine and every worked example in the page copy are generated from those same maps at build time. Examples are therefore not typed by hand and cannot quietly drift away from what the tool produces. When a guide shows a styled phrase, that phrase is output, not an artist's impression."]),
   ("Handling Unicode gaps", [
     "Unicode does not contain a decorative version of every letter in every style. Where no character exists, the tool keeps the original letter rather than deleting it, and the tool page explains the gap. Words stay complete, even when they look uneven.",
     "Subscript is the main case: several letters have no lowered form, so they remain full size while their neighbours shrink. A few mathematical styles also borrow letters from the Letterlike Symbols block because the mathematical ranges never defined them. Those cases are noted where they affect reading, instead of being presented as conversion errors."]),
   ("Deterministic effects", [
     "Effects that could have been random are deliberately fixed. Glitch marks are placed by a repeating pattern rather than chosen at random, so the same input always produces the same output at each intensity. That makes examples verifiable exactly and lets a reported problem be reproduced.",
     "The upside-down style is deterministic too: letters are replaced with turned look-alikes and the string is reversed, because rotating a line of text also swaps left and right. Pasting flipped letters back restores the original phrase, apart from flipped punctuation, which is documented rather than concealed."]),
   ("Checks before publishing", [
     "Automated tests cover every style, including digits, punctuation, empty input and the upside-down flip-and-flip-back round trip. A site check verifies internal links, page counts, word counts and similarity between tool pages before anything is published, so a new page cannot silently duplicate an old one or link nowhere.",
     "Examples are also checked against the rendered output at phone width, because styled text fails most often on small screens: marks clip, ornate capitals become hard to recognise, and long results overflow their rows. Conversion runs entirely in the visitor's browser, so there is no server-side processing to describe or audit.",
     "Search is checked the same way. Its index is generated from the published pages at build time, then ranked in the browser, so a new or rewritten page becomes findable without sending queries to an external service. If a page is not in the index, that is a build fault to fix, not a ranking decision.",
     "Word counts and similarity are checked for a reason. Tool pages naturally share vocabulary, but each one must still answer its own search intent in its own words, and company pages must not repeat each other while appearing to say more. Length is only useful when it carries information a visitor can act on.",
     "The person behind these checks is introduced on the [[about|About]] page."]),
 ]),
 "sources": ("Sources", "The Unicode blocks and references behind these text styles.", [
   ("", [
     "Everything on this site traces back to published sources: Unicode character blocks for the styles, public platform documentation for behaviour notes, and freely licensed photographs for the cards and hero images.",
     "This page lists those sources at the level they can be verified. How the maps are built and tested is explained on the [[methodology|Methodology]] page."]),
   ("Character sources", [
     "Small caps draw on the IPA Extensions and Phonetic Extensions blocks. Superscript and subscript letters come from Modifier Letters, Phonetic Extensions and Superscripts and Subscripts. Gothic, italic and cursive styles use Mathematical Alphanumeric Symbols, including its fraktur and script ranges.",
     "Strikethrough and glitch effects use Combining Diacritical Marks, attached per character so the line or stack renders over the original letter. Upside-down text uses turned letters from IPA Extensions and related blocks, with the string reversed to complete the rotation.",
     "A few letters in some styles come from the Letterlike Symbols block because the mathematical ranges never defined them. The tool pages note these cases where they matter, such as ornate cursive capitals or the italic lowercase h."]),
   ("Reference material", [
     "Character assignments follow the Unicode Standard and its code charts, published by the Unicode Consortium at unicode.org. Those charts are the authority for which code point represents which character; this site's maps are an application of them, not a competing standard.",
     "The site is independent and is not affiliated with the Unicode Consortium. Naming the source is attribution, not endorsement."]),
   ("Platform behaviour notes", [
     "Notes about where styled text can be pasted come from the public help pages of the services named and from direct testing of pasted text. Character limits shown by the tools, such as bio and post lengths, are treated the same way: useful at the time of checking, but always subject to change.",
     "Platforms change their rules without notice. A username field that accepts decorative letters today may restrict them tomorrow, which is why the guides recommend testing important names in the real field before relying on them."]),
   ("Photographs", [
     "Tool-card and hero photographs come from Wikimedia Commons under their stated free licences, including CC BY 2.0, CC BY-SA 2.0 and 4.0, and public domain material. Images are resized and converted to WebP so pages stay fast on phones, and each carries descriptive alternative text.",
     "Fonts are the other visible ingredient. Page text is set in fonts loaded from Google Fonts, which is why that service receives a request when a page opens. The styled results themselves are Unicode characters, not font files, so they keep their appearance only where the receiving app has suitable fonts of its own.",
     "No photograph is presented as this site's own work, and no licence is claimed beyond the family stated for the source material."]),
 ]),
}

def company_page(slug):
    title, desc, sections = COMPANY[slug]
    def rich(text):
        out = esc(text)
        return re.sub(r"\[\[([a-z-]+)\|([^\]]+)\]\]",
                      r'<a href="../\1/">\2</a>', out)
    parts = []
    for h, paras in sections:
        heading = f"<h2>{esc(h)}</h2>" if h else ""
        parts.append(heading + "".join(f"<p>{rich(p)}</p>" for p in paras))
    extra = contact_btns() if slug in ("contact", "about") else ""
    body = f"""
<main><div class="wrap">
<p class="crumbs"><a href="../">Home</a> &rsaquo; {title}</p>
<section style="padding-top:26px;max-width:860px">
<span class="eyebrow">Small Text Generator</span>
<h1>{title}</h1>
<p>Last updated 27 December 2026.</p>
{''.join(parts)}
{extra}
</section></div></main>"""
    schema = {"@context": "https://schema.org", "@type": "WebPage",
              "name": title, "description": desc,
              "publisher": {"@type": "Person", "name": OWNER}}
    return shell("../", f"{title} — {SITE}", desc, body, schema, slug + "/")

LOGO = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="Small Text Generator logo">
<path d="M8 10h20M8 10v20M56 54H36M56 54V34" stroke="#a3d977" stroke-width="5" fill="none" stroke-linecap="round"/>
<text x="32" y="46" font-family="Inter,Arial,sans-serif" font-size="34" font-weight="800" fill="#fefdf2" text-anchor="middle">a</text>
</svg>
"""
FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="Small Text Generator logo">
<rect width="64" height="64" rx="14" fill="#fefdf2"/>
<path d="M8 10h20M8 10v20M56 54H36M56 54V34" stroke="#7fbf4d" stroke-width="5" fill="none" stroke-linecap="round"/>
<text x="32" y="46" font-family="Inter,Arial,sans-serif" font-size="34" font-weight="800" fill="#003b3f" text-anchor="middle">a</text>
</svg>
"""
OG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630">
<rect width="1200" height="630" fill="#003b3f"/>
<g transform="translate(920 90) scale(3.4)"><path d="M8 10h20M8 10v20M56 54H36M56 54V34" stroke="#a3d977" stroke-width="5" fill="none" stroke-linecap="round"/><text x="32" y="46" font-family="Arial,sans-serif" font-size="34" font-weight="800" fill="#fefdf2" text-anchor="middle">a</text></g>
<text x="80" y="270" font-family="Arial,sans-serif" font-size="96" font-weight="700" fill="#ffffff">SMALL TEXT</text>
<text x="80" y="380" font-family="Arial,sans-serif" font-size="96" font-weight="700" fill="#a3d977">GENERATOR</text>
<text x="80" y="470" font-family="Arial,sans-serif" font-size="40" fill="#d9ead6">Small, tiny, gothic and cursive copy-paste text</text>
</svg>
"""


SEARCH_KEYWORDS = {
    "": ["home", "all tools", "small text", "tiny text", "copy paste"],
    "small-text-generator": ["small caps", "miniature", "bio", "username"],
    "tiny-text-generator": ["tiny", "whisper", "superscript", "subscript"],
    "gothic-text-generator": ["blackletter", "fraktur", "tattoo", "medieval"],
    "italic-text-generator": ["slanted", "slant", "emphasis", "title"],
    "strikethrough-text-generator": ["cross out", "crossed out", "strike", "slash"],
    "superscript-generator": ["raised", "exponent", "power", "footnote", "ordinal"],
    "subscript-generator": ["lowered", "chemical formula", "H2O", "CO2", "chemistry"],
    "cursive-text-generator": ["script", "handwriting", "invitation", "signature"],
    "upside-down-text-generator": ["flip", "flipped", "rotated", "spoiler"],
    "glitch-text-generator": ["zalgo", "corrupted", "corrupt", "horror", "gaming"],
}

def plain_text(fragment):
    fragment = re.sub(r"<script.*?</script>|<style.*?</style>", " ",
                      fragment, flags=re.S | re.I)
    fragment = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(fragment)).strip()

def search_index():
    """Build the search backend index from the generated pages themselves."""
    specs = [("", "Home", "Page",
              "Free small text generator with 10 copy-and-paste tools: "
              "small caps, tiny text, gothic, italic, strikethrough, "
              "superscript, subscript, cursive, upside down and glitch text.",
              SEARCH_KEYWORDS[""])]
    for tool in TOOLS:
        keywords = list(SEARCH_KEYWORDS.get(tool["slug"], []))
        keywords.extend(STYLES[s][0] for s in TOOL_STYLES[tool["slug"]])
        keywords.extend([tool["example"], "copy paste", "unicode", "free"])
        specs.append((tool["slug"] + "/", tool["name"], "Tool",
                      tool["desc"], keywords))
    for slug, (title, desc, _sections) in COMPANY.items():
        specs.append((slug + "/", title, "Page", desc,
                      [title, "small text generator"]))
    entries = []
    for url, title, category, desc, keywords in specs:
        path = "index.html" if not url else url + "index.html"
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            source = f.read()
        main_match = re.search(r"<main.*?</main>", source, flags=re.S | re.I)
        main = main_match.group(0) if main_match else source
        headings = [plain_text(h) for h in re.findall(
            r"<h[123][^>]*>(.*?)</h[123]>", main, flags=re.S | re.I)]
        entries.append({
            "title": title,
            "url": url,
            "category": category,
            "description": desc,
            "keywords": keywords,
            "headings": [h for h in headings if h],
            "body": plain_text(main)[:16000],
        })
    return json.dumps({"version": DATE, "entries": entries},
                      ensure_ascii=False, separators=(",", ":")) + "\n"

def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)

def build():
    write("assets/style.css", CSS)
    write("assets/text.js", js_engine())
    write("assets/tool.js", TOOL_JS)
    write("assets/header.js", HEADER_JS)
    write("assets/logo.svg", LOGO)
    write("assets/favicon.svg", FAVICON)
    write("assets/og-image.svg", OG)
    write("index.html", home_page())
    urls = ["/"]
    for t in TOOLS:
        write(f"{t['slug']}/index.html", tool_page(t))
        urls.append(f"/{t['slug']}/")
    for slug in COMPANY:
        write(f"{slug}/index.html", company_page(slug))
        urls.append(f"/{slug}/")
    write("404.html", shell("", "Page not found — " + SITE,
          "That page does not exist. Try the small text tools instead.",
          '<main><div class="wrap"><section><h1>Page not found</h1>'
          '<p>That page does not exist. Head back to the tools.</p>'
          '<p><a class="btn" href="./">Open the generator '
          '<span class="arr">&rarr;</span></a></p></section></div></main>',
          {"@context": "https://schema.org", "@type": "WebPage",
           "name": "Page not found"}))
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sitemap.append(f"<url><loc>{BASE}{u}</loc><lastmod>{DATE}</lastmod></url>")
    sitemap.append("</urlset>")
    write("assets/search-index.json", search_index())
    write("sitemap.xml", "\n".join(sitemap) + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    write("manifest.webmanifest", json.dumps({
        "name": SITE, "short_name": "Small Text", "start_url": ".",
        "display": "standalone", "background_color": "#003b3f",
        "theme_color": "#003b3f",
        "icons": [{"src": "assets/favicon.svg", "sizes": "any",
                   "type": "image/svg+xml"}]}, indent=2) + "\n")
    write("ads.txt", "# Add the real AdSense publisher line here at launch.\n")
    print(f"Built {len(urls)} pages + 404")

if __name__ == "__main__":
    build()
