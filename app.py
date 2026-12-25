from __future__ import annotations

import streamlit as st

from rewind.presenter import render_presentation_mode
from rewind.storage import load_presentation
from rewind.studio import render_studio_mode
from rewind.theme import inject_theme


def main() -> None:
    st.set_page_config(
        page_title="2026 Code Rewind",
        page_icon="🎄",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    config = load_presentation()

    if "mode" not in st.session_state:
        query_mode = st.query_params.get("mode", "present")
        st.session_state["mode"] = "studio" if query_mode == "studio" else "present"
    if "slide_idx" not in st.session_state:
        st.session_state["slide_idx"] = 0

    mode = st.session_state["mode"]

    if mode == "studio":
        selected_id = st.session_state.get("studio_slide_id")
        active_slide = next(
            (s for s in config.slides if s.id == selected_id),
            config.slides[0] if config.slides else None,
        )
        accent = active_slide.accent if active_slide else "#FF4B6E"
        accent2 = active_slide.accent_secondary if active_slide else "#38BDF8"
        inject_theme(accent=accent, accent_secondary=accent2, present_mode=False)
        render_studio_mode(config)
    else:
        enabled_slides = [s for s in config.slides if s.enabled]
        idx = int(st.session_state.get("slide_idx", 0))
        if enabled_slides:
            idx = max(0, min(idx, len(enabled_slides) - 1))
            active_slide = enabled_slides[idx]
            accent, accent2 = active_slide.accent, active_slide.accent_secondary
        else:
            accent, accent2 = "#FF4B6E", "#FBBF24"
        inject_theme(accent=accent, accent_secondary=accent2, present_mode=True)
        render_presentation_mode(config)


if __name__ == "__main__":
    main()
