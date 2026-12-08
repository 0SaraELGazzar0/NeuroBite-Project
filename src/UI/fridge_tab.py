"""
Tab 1 - Virtual Fridge  (design: 'Step 1: Stock Your Fridge').

The user ticks the ingredients they own. The selection is stored in
st.session_state["fridge"] and is used by every other tab (Search Relay,
Benchmark). Nothing is computed here except the live 'Target Feasibility'
panel, which only reads src.Data.data.MEALS through services.dish_feasibility.
"""
import streamlit as st

from src.Data.data import INGREDIENTS
from src.UI import assets, theme
from src.UI.services import dish_feasibility, surprise_fridge

MIN_ITEMS = 2


def _set_fridge(items):
    st.session_state["fridge"] = [i for i in INGREDIENTS if i in set(items)]


def _toggle(name):
    cur = set(st.session_state.get("fridge", []))
    cur.symmetric_difference_update({name})
    _set_fridge(cur)


def _clear():
    _set_fridge([])


def _surprise():
    _set_fridge(surprise_fridge())


def go_to(page):
    """on_click callback: jump to another page of the app."""
    st.session_state["nav"] = page


def _tile(name, selected):
    emoji, kcal, sub = assets.meta(name)
    photo = assets.photo(name)
    img = f'<div class="img" style="background-image:url({photo})"></div>' if photo else ""
    return theme.H(f"""
    <div class="nb-ing{' sel' if selected else ''}">
      <div class="pic"><div class="emo">{emoji}</div>{img}
        <span class="kc">{kcal} kcal</span><span class="ck">{'&#10003;' if selected else ''}</span></div>
      <div class="nm">{theme.esc(assets.pretty(name))}</div>
      <div class="sb">{theme.esc(sub)}</div>
    </div>""")


def _feasibility_panel(selected):
    if not selected:
        return theme.H("""
        <div class="nb-card"><div class="nb-eyebrow o">Live synthesis</div>
        <div class="nb-h2">Target feasibility</div>
        <p class="nb-sub">Tick a few ingredients on the left and the dishes you are closest to cooking will appear here.</p></div>""")

    rows = []
    for d in dish_feasibility(selected)[:3]:
        color = "var(--sage)" if d["ready"] else ("var(--amber)" if d["pct"] >= 60 else "var(--orange)")
        status = "Ready" if d["ready"] else (
            f"Lacks: {', '.join(assets.pretty(m) for m in d['missing'][:2])}"
            + (f" +{len(d['missing']) - 2}" if len(d["missing"]) > 2 else "")
        )
        label = "Reachable" if d["ready"] else "Feasible"
        rows.append(f"""
        <div class="nb-feas"><div class="t">{theme.esc(d['name'])}<span style="color:{color}">{d['pct']}% {label}</span></div>
          <div class="nb-bar"><i style="width:{d['pct']}%;background:{color}"></i></div>
          <div class="m"><span>{theme.esc(d['type'].capitalize())}</span><b>{theme.esc(status)}</b></div></div>""")
    return theme.H(f"""
    <div class="nb-card"><div class="nb-eyebrow o">Live synthesis</div>
    <div class="nb-h2">Target feasibility</div>
    <p class="nb-sub">Closest dishes to your current fridge.</p>{''.join(rows)}</div>""")


def render():
    theme.page_header(
        "Substrate configuration",
        "Step 1: Stock Your Fridge",
        f"Select at least {MIN_ITEMS} ingredients you have on hand. Then pick a search algorithm "
        "and watch it cook your state space.",
    )

    selected = st.session_state.setdefault("fridge", [])
    n = len(selected)

    a, b, c = st.columns([3.2, 1, 1])
    with b:
        st.button("Surprise me", key="btn_surprise", on_click=_surprise)
    with c:
        st.button("Clear selection", key="btn_clear", on_click=_clear)

    left, right = st.columns([2.2, 1], gap="large")

    with left:
        theme.md(
            f'<div class="nb-eyebrow" style="margin:6px 0 10px">Pantry &amp; chilled stocks '
            f'&middot; <span style="color:var(--orange)">{n} of {len(INGREDIENTS)} selected</span>'
            f'{"" if n >= MIN_ITEMS else " &middot; minimum " + str(MIN_ITEMS) + " items"}</div>'
        )
        for start in range(0, len(INGREDIENTS), 4):
            cols = st.columns(4)
            for col, name in zip(cols, INGREDIENTS[start:start + 4]):
                with col:
                    is_sel = name in selected
                    st.markdown(_tile(name, is_sel), unsafe_allow_html=True)
                    st.button(
                        "Remove" if is_sel else "Add to fridge",
                        key=f"ing_{name}",
                        on_click=_toggle,
                        args=(name,),
                        type="primary" if is_sel else "secondary",
                    )

    with right:
        st.markdown(_feasibility_panel(selected), unsafe_allow_html=True)
        st.write("")
        st.button(
            "Choose algorithm  \u2192",
            key="btn_begin",
            type="primary",
            disabled=n < MIN_ITEMS,
            on_click=go_to,
            args=("Search Relay",),
        )
        theme.md(
            '<div style="text-align:center;font-size:12.5px;color:var(--faint);margin-top:6px">'
            f'{"Your fridge is ready." if n >= MIN_ITEMS else "Add " + str(MIN_ITEMS - n) + " more to continue."}</div>'
        )
