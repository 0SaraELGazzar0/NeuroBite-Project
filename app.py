"""
NeuroBite - AI Smart Kitchen & MasterChef  (Streamlit entry point)

    streamlit run app.py

This file only wires the team's modules to the interface. All algorithms live in
the squads' packages and are never edited here.
"""
from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="NeuroBite | AI Smart Kitchen & MasterChef",
    page_icon="\U0001F37D\ufe0f",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from src.UI import theme                      # noqa: E402
from src.UI import (                          # noqa: E402
    benchmark_tab,
    diet_tab,
    fridge_tab,
    search_tab,
    showdown_tab,
)

LOGO = Path(__file__).parent / "src" / "UI" / "logo.png"

PAGES = {
    "Virtual Fridge": fridge_tab.render,
    "Search Relay": search_tab.render,
    "Benchmark": benchmark_tab.render,
    "Showdown Game": showdown_tab.render,
    "Smart Diet": diet_tab.render,
}


def _container(key):
    """st.container(key=...) exists in recent Streamlit; fall back gracefully."""
    try:
        return st.container(key=key)
    except TypeError:
        return st.container()


def header():
    left, right = st.columns([3, 1])
    with left:
        with _container("brand"):
            if LOGO.exists():
                # multiply blends the logo's cream background into the page
                st.markdown(
                    "<style>.st-key-brand img{mix-blend-mode:multiply}</style>",
                    unsafe_allow_html=True,
                )
                st.image(str(LOGO), width=320)
            else:  # fallback if logo.png is missing
                theme.md("""
                <div class="nb-brand"><span class="logo">&#127869;</span>NeuroBite
                <small>AI Culinary Intelligence</small></div>""")
    with right:
        theme.md('<div style="text-align:right;padding-top:22px">'
                 '<span class="nb-ready"><i></i>Engine ready</span></div>')


def main():
    theme.inject_css()
    st.session_state.setdefault("nav", "Virtual Fridge")
    st.session_state.setdefault("fridge", [])

    header()

    with _container("topnav"):
        page = st.radio(
            "Navigate", list(PAGES), key="nav", horizontal=True, label_visibility="collapsed"
        )

    PAGES[page]()
    theme.footer()


main()