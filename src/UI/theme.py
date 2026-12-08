"""
NeuroBite look & feel (from the Stitch design).

    colours : cream #F7F5EE  |  orange #D9531E  |  amber #E8972C  |  sage #5E8254  |  ink #183029
    font    : Plus Jakarta Sans (the font used in the exported screens)

Everything visual lives here so the tabs only call small helpers.
"""
import html as _html
import re

CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
:root{--ink:#183029;--muted:#3E524B;--faint:#6E7D77;--cream:#F7F5EE;--sand:#F0EDE4;--sand2:#EAE6DC;
      --orange:#D9531E;--orange-d:#C24717;--orange-s:#FCE8DF;--amber:#E8972C;--amber-s:#FDF0DC;
      --sage:#5E8254;--sage-s:#E4EFE0;--line:rgba(24,48,41,.08);--line2:rgba(24,48,41,.16)}
html,body,.stApp,.stMarkdown,.stButton button,label,input,textarea,.stRadio *,p,h1,h2,h3,h4{font-family:'Plus Jakarta Sans',system-ui,sans-serif}
.stApp,[data-testid="stAppViewContainer"]{background:var(--cream)}
[data-testid="stHeader"]{background:transparent}
#MainMenu,footer,[data-testid="stDecoration"]{visibility:hidden;height:0}
.block-container{max-width:1280px;padding:1rem 2rem 3rem}
@media(max-width:768px){.block-container{padding:.8rem 1rem 3rem}}

/* ---------- top bar + navigation ---------- */
.nb-top{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:6px 2px 4px}
.nb-brand{display:flex;align-items:center;gap:10px;font-weight:800;font-size:22px;letter-spacing:-.02em;color:var(--ink)}
.nb-brand .logo{width:38px;height:38px;border-radius:12px;background:var(--orange);color:#fff;display:flex;align-items:center;justify-content:center;font-size:20px}
.nb-brand small{font-weight:600;font-size:12px;color:var(--sage);letter-spacing:.02em;margin-left:2px}
.nb-ready{display:inline-flex;align-items:center;gap:7px;background:var(--sage-s);border-radius:999px;padding:6px 13px;font-size:12px;font-weight:700;color:var(--ink)}
.nb-ready i{width:8px;height:8px;border-radius:50%;background:var(--sage);display:inline-block}
.st-key-topnav [role="radiogroup"]{display:flex;flex-wrap:wrap;gap:4px;justify-content:center;background:var(--sand2);padding:6px;border-radius:999px;
      border:1px solid rgba(24,48,41,.07);width:fit-content;margin:0 auto 4px}
.st-key-topnav label[data-baseweb="radio"]{padding:7px 18px!important;margin:0!important;border-radius:999px;cursor:pointer;transition:.15s}
.st-key-topnav label[data-baseweb="radio"]:hover{background:rgba(24,48,41,.06)}
.st-key-topnav label[data-baseweb="radio"]:has(input:checked){background:var(--orange);box-shadow:0 2px 6px rgba(217,83,30,.3)}
.st-key-topnav label[data-baseweb="radio"]:has(input:checked) p{color:#fff!important}
.st-key-topnav label[data-baseweb="radio"] p{font-weight:600;font-size:14px;margin:0;color:var(--muted)}

/* generic pill radios (algorithm picker, game mode...) */
.stRadio [role="radiogroup"]{gap:6px;flex-wrap:wrap}
.stRadio label[data-baseweb="radio"]{background:#fff;border:1px solid var(--line2);border-radius:999px;padding:7px 16px!important;margin:0!important;cursor:pointer;transition:.15s}
.stRadio label[data-baseweb="radio"]:hover{border-color:var(--ink)}
.stRadio label[data-baseweb="radio"]:has(input:checked){background:var(--ink);border-color:var(--ink)}
.stRadio label[data-baseweb="radio"]:has(input:checked) p{color:#fff!important}
.stRadio label[data-baseweb="radio"] > div:first-child{display:none}
.stRadio label[data-baseweb="radio"] p{font-weight:600;font-size:14px;margin:0}
.st-key-topnav label[data-baseweb="radio"] > div:first-child{display:none}

/* ---------- buttons ---------- */
.stButton>button,.stDownloadButton>button{width:100%;border-radius:8px;font-weight:600;border:1px solid var(--line2);background:#fff;color:var(--ink);transition:.15s;min-height:40px}
.stButton>button:hover,.stDownloadButton>button:hover{border-color:var(--ink);background:rgba(24,48,41,.04);color:var(--ink)}
.stButton>button[kind="primary"],.stButton>button[data-testid="stBaseButton-primary"]{background:var(--orange);border-color:var(--orange);color:#fff}
.stButton>button[kind="primary"]:hover,.stButton>button[data-testid="stBaseButton-primary"]:hover{background:var(--orange-d);border-color:var(--orange-d);color:#fff}
.stButton>button:disabled{opacity:.45}
.stButton>button p{font-weight:600}

/* ---------- hero ---------- */
.nb-hero{margin:14px 0 18px}
.nb-kicker{display:inline-flex;align-items:center;gap:8px;background:var(--orange);color:#fff;border-radius:999px;padding:5px 13px;font-size:11px;font-weight:800;letter-spacing:.07em;text-transform:uppercase}
.nb-kicker.sage{background:var(--sage-s);color:var(--sage)}
.nb-hero h1{font-size:clamp(32px,4.4vw,48px);line-height:1.08;letter-spacing:-.025em;font-weight:800;margin:12px 0 8px;color:var(--ink);padding:0}
.nb-hero p{font-size:16px;color:var(--muted);max-width:760px;margin:0;line-height:1.55}
.nb-eyebrow{font-size:11px;font-weight:800;letter-spacing:.07em;text-transform:uppercase;color:var(--sage)}
.nb-eyebrow.o{color:var(--orange)}
.nb-h2{font-size:24px;font-weight:700;letter-spacing:-.01em;margin:2px 0 4px;color:var(--ink)}
.nb-sub{font-size:14px;color:var(--muted);margin:0 0 10px}

/* ---------- cards & stats ---------- */
.nb-card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:22px}
.nb-card.sand{background:var(--sand);border-color:transparent}
.nb-grid{display:grid;gap:14px;margin:6px 0 18px}
.nb-grid.g4{grid-template-columns:repeat(auto-fit,minmax(210px,1fr))}
.nb-grid.g3{grid-template-columns:repeat(auto-fit,minmax(260px,1fr))}
.nb-stat{border-radius:16px;padding:18px 20px;border:1px solid var(--line)}
.nb-stat .l{font-size:11px;font-weight:800;letter-spacing:.07em;text-transform:uppercase;opacity:.85}
.nb-stat .v{font-size:36px;font-weight:800;letter-spacing:-.02em;line-height:1.15;margin:8px 0 4px}
.nb-stat .v small{font-size:15px;font-weight:600;margin-left:3px;opacity:.85}
.nb-stat .s{font-size:12.5px;opacity:.92;line-height:1.4}
.nb-stat.orange{background:var(--orange);color:#fff;border-color:var(--orange)}
.nb-stat.amber{background:var(--amber);color:var(--ink);border-color:var(--amber)}
.nb-stat.sage{background:var(--sage);color:#fff;border-color:var(--sage)}
.nb-stat.white{background:#fff;color:var(--ink)}
.nb-chip{display:inline-flex;align-items:center;gap:5px;border-radius:999px;padding:4px 11px;font-size:12px;font-weight:700;background:var(--sand);color:var(--muted);margin:0 6px 6px 0}
.nb-chip.o{background:var(--orange-s);color:#8C2F0A}.nb-chip.a{background:var(--amber-s);color:#5c4300}
.nb-chip.s{background:var(--sage-s);color:#2d4f26}.nb-chip.k{background:var(--ink);color:#fff}
.nb-note{background:var(--sand);border-radius:12px;padding:12px 14px;font-size:13.5px;color:var(--muted);line-height:1.5}
.nb-note.o{background:var(--orange-s);color:#6a2408}.nb-note.s{background:var(--sage-s);color:#26421f}
.nb-note b{color:var(--ink)}

/* ---------- ingredient tiles (Virtual Fridge) ---------- */
.nb-ing{background:#fff;border:1.5px solid var(--line);border-radius:16px;padding:10px 10px 12px;transition:.15s}
.nb-ing.sel{border-color:var(--orange);background:var(--orange-s)}
.nb-ing .pic{position:relative;border-radius:12px;overflow:hidden;aspect-ratio:1.18;background:var(--sand)}
.nb-ing .emo{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:54px}
.nb-ing .img{position:absolute;inset:0;background-size:cover;background-position:center}
.nb-ing .kc{position:absolute;left:8px;top:8px;background:rgba(255,255,255,.92);border-radius:999px;padding:2px 9px;font-size:11px;font-weight:800;color:var(--ink)}
.nb-ing .ck{position:absolute;right:8px;top:8px;width:24px;height:24px;border-radius:50%;border:2px solid rgba(255,255,255,.9);background:rgba(24,48,41,.18);color:#fff;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:800}
.nb-ing.sel .ck{background:var(--orange);border-color:var(--orange)}
.nb-ing .nm{font-weight:800;font-size:19px;letter-spacing:-.01em;margin:10px 4px 0;color:var(--ink)}
.nb-ing .sb{font-size:12.5px;color:var(--faint);margin:0 4px 2px}

/* ---------- feasibility / bars ---------- */
.nb-feas{border:1px solid var(--line);border-radius:14px;padding:12px 14px;margin-bottom:10px;background:#fff}
.nb-feas .t{display:flex;justify-content:space-between;font-weight:700;font-size:14.5px}
.nb-feas .t span{font-size:12px;font-weight:800}
.nb-bar{height:7px;border-radius:99px;background:var(--sand2);overflow:hidden;margin:8px 0 6px}
.nb-bar i{display:block;height:100%;border-radius:99px}
.nb-feas .m{display:flex;justify-content:space-between;font-size:12px;color:var(--muted)}
.nb-feas .m b{font-weight:700}

/* ---------- steps / tables ---------- */
.nb-step{display:flex;gap:12px;align-items:flex-start;padding:10px 0;border-bottom:1px solid rgba(24,48,41,.06)}
.nb-step:last-child{border-bottom:0}
.nb-step .n{flex:0 0 26px;height:26px;border-radius:50%;background:var(--orange);color:#fff;font-size:12px;font-weight:800;display:flex;align-items:center;justify-content:center}
.nb-step .tx{font-size:14.5px;font-weight:600;color:var(--ink);line-height:1.4}
.nb-table{width:100%;border-collapse:collapse;font-size:14px}
.nb-table th{text-align:left;font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);padding:12px 14px;border-bottom:1px solid var(--line);background:#FBFAF6}
.nb-table td{padding:14px;border-bottom:1px solid var(--line);color:var(--ink);vertical-align:middle}
.nb-table tr.win td{background:var(--orange-s)}
.nb-table td small{display:block;color:var(--faint);font-size:12px;margin-top:2px}
.nb-table .good{color:var(--sage);font-weight:800}.nb-table .bad{color:#b3261e;font-weight:800}
.nb-scroll{overflow-x:auto;border:1px solid var(--line);border-radius:16px;background:#fff}
.nb-row{display:flex;align-items:center;gap:12px;margin:10px 0;font-size:13px}
.nb-row .a{flex:0 0 120px;font-weight:700}
.nb-row .b{flex:1;height:12px;border-radius:99px;background:var(--sand2);overflow:hidden}
.nb-row .b i{display:block;height:100%;border-radius:99px}
.nb-row .c{flex:0 0 130px;text-align:right;color:var(--muted);font-variant-numeric:tabular-nums}

/* ---------- meals (diet) ---------- */
.nb-meal{background:#fff;border:1px solid var(--line);border-radius:18px;overflow:hidden;height:100%}
.nb-meal .top{height:130px;display:flex;align-items:center;justify-content:center;font-size:62px;position:relative;
      background:linear-gradient(135deg,var(--orange-s),var(--amber-s))}
.nb-meal .top .ph{position:absolute;left:12px;top:12px;background:#fff;border-radius:999px;padding:4px 11px;font-size:10.5px;font-weight:800;letter-spacing:.07em;text-transform:uppercase;color:var(--ink)}
.nb-meal .bd{padding:16px 18px 14px}
.nb-meal h3{font-size:21px;font-weight:700;margin:0 0 6px;letter-spacing:-.01em;color:var(--ink);padding:0}
.nb-meal p{font-size:13px;color:var(--muted);margin:0 0 10px}

/* ---------- showdown (game) ---------- */
.nb-slot{background:#fff;border:1.5px solid var(--line);border-radius:14px;padding:12px 14px;margin-bottom:6px;min-height:112px}
.nb-slot.mine{border-color:var(--orange);background:var(--orange-s)}
.nb-slot.block{border-color:var(--amber);background:var(--amber-s)}
.nb-slot.gone{background:var(--sand);opacity:.65}
.nb-slot .tg{font-size:10px;font-weight:800;letter-spacing:.07em;text-transform:uppercase;color:var(--sage)}
.nb-slot .nm{font-size:19px;font-weight:800;margin:4px 0 2px;color:var(--ink)}
.nb-slot .ds{font-size:12.5px;color:var(--muted)}
.nb-pill{display:inline-block;border-radius:999px;font-size:10.5px;font-weight:800;letter-spacing:.05em;padding:3px 9px;text-transform:uppercase;background:var(--sand2);color:var(--muted)}
.nb-pill.o{background:var(--orange);color:#fff}.nb-pill.s{background:var(--sage);color:#fff}.nb-pill.a{background:var(--amber);color:var(--ink)}
.nb-moves{display:flex;gap:6px;margin:6px 0 10px}
.nb-moves i{flex:1;height:7px;border-radius:99px;background:var(--sand2)}
.nb-moves i.on{background:var(--orange)}
.nb-console{background:#10201b;color:#9be2a6;border-radius:12px;padding:12px 14px;font-family:ui-monospace,Menlo,monospace;font-size:12px;line-height:1.7}
.nb-console em{color:#ffb98a;font-style:normal}

/* ---------- misc ---------- */
.nb-footer{margin-top:36px;padding-top:18px;border-top:1px solid var(--line);display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;font-size:12.5px;color:var(--faint)}
.nb-footer b{color:var(--ink);font-size:16px}
[data-testid="stSlider"] label p{font-weight:700}
[data-testid="stExpander"]{background:#fff;border-radius:14px;border:1px solid var(--line)}
iframe{border:0;border-radius:16px}
"""


def inject_css():
    import streamlit as st

    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


def H(s):
    """Collapse an indented HTML snippet to one line (newlines become single spaces,
    so words that wrap across source lines never get glued together).
    (Markdown treats 4-space-indented lines as code blocks, so we never emit them.)"""
    return re.sub(r"\s*\n\s*", " ", s.strip())


def esc(x):
    return _html.escape(str(x), quote=True)


def md(html_str):
    import streamlit as st

    st.markdown(H(html_str), unsafe_allow_html=True)


def page_header(kicker, title, desc="", sage=False):
    md(f"""
    <div class="nb-hero">
      <span class="nb-kicker{' sage' if sage else ''}">{esc(kicker)}</span>
      <h1>{esc(title)}</h1>
      <p>{esc(desc)}</p>
    </div>""")


def stat_card(label, value, sub="", tone="white", unit=""):
    u = f"<small>{esc(unit)}</small>" if unit else ""
    return (
        f'<div class="nb-stat {tone}"><div class="l">{esc(label)}</div>'
        f'<div class="v">{esc(value)}{u}</div><div class="s">{esc(sub)}</div></div>'
    )


def stat_grid(cards, cols=4):
    md(f'<div class="nb-grid g{cols}">{"".join(cards)}</div>')


def chip(text, tone=""):
    return f'<span class="nb-chip {tone}">{esc(text)}</span>'


def footer():
    md("""
    <div class="nb-footer"><div><b>NeuroBite</b> &nbsp;AI Smart Kitchen &amp; MasterChef</div>
    <div>DFS &middot; BFS &middot; DLS &middot; UCS &middot; A* &middot; Minimax &middot; MCTS &middot; Genetic Algorithm</div></div>""")
