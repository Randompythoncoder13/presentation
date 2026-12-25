from __future__ import annotations

import streamlit as st

from rewind.models import MediaItem, PresentationConfig, Slide
from rewind.storage import media_file_path, media_summary_counts
from rewind.theme import esc, render_html, render_progress_bar, render_snowfall


def _render_media_item(slide: Slide, item: MediaItem) -> None:
    path = media_file_path(slide.id, item.filename)
    if not path.exists():
        st.warning(f"Missing media file: `{item.filename}`")
        return

    kind_badge = {"video": "🎬 VIDEO", "image": "🖼️ SCREENSHOT", "audio": "🔊 AUDIO"}.get(
        item.kind, "MEDIA"
    )
    render_html(
        f'<div class="rewind-stage-header">'
        f'<span class="rewind-dots">'
        f'<span class="rewind-dot" style="background:#FF5F56;"></span>'
        f'<span class="rewind-dot" style="background:#FFBD2E;"></span>'
        f'<span class="rewind-dot" style="background:#27C93F;"></span>'
        f'<span style="margin-left:8px;color:#94A3B8;">{esc(item.filename)}</span>'
        f'</span>'
        f'<span>{kind_badge}</span>'
        f'</div>'
    )

    if item.kind == "video":
        st.video(
            str(path),
            autoplay=True,
            loop=True,
            muted=True,
            width="stretch",
        )
    elif item.kind == "image":
        st.image(str(path), width="stretch")
    elif item.kind == "audio":
        render_html(
            f'<div class="rewind-audio-card">'
            f'<div style="font-size:2.4rem;margin-bottom:0.4rem;">🎙️</div>'
            f'<div style="font-family:\'Space Grotesk\',sans-serif;font-size:1.25rem;font-weight:700;color:#FFF;">'
            f'{esc(item.caption or item.filename)}</div>'
            f'<div style="color:#94A3B8;font-size:0.88rem;margin-top:0.25rem;">'
            f'Press play below to hear live audio</div>'
            f'</div>'
        )
        st.audio(str(path), autoplay=item.autoplay, loop=item.loop, width="stretch")

    if item.caption and item.kind != "audio":
        render_html(f'<div class="rewind-caption-bar">{esc(item.caption)}</div>')


def _render_media_stage(slide: Slide, compact_empty: bool = False) -> None:
    if not slide.media:
        if compact_empty:
            return
        render_html(
            f'<div class="rewind-placeholder rewind-animate">'
            f'<div class="rewind-placeholder-icon">{esc(slide.icon)}</div>'
            f'<div class="rewind-placeholder-title">Media Stage Ready</div>'
            f'<div class="rewind-placeholder-sub">'
            f'Drop gameplay videos, screenshots, GIFs, or audio clips in <b>Studio Mode</b> '
            f'— or copy files straight into this slide\'s folder:'
            f'</div>'
            f'<div class="rewind-code-pill">media/{esc(slide.id)}/</div>'
            f'</div>'
        )
        return

    if slide.media_layout == "grid" and len(slide.media) > 1:
        cols = st.columns(2, gap="medium")
        for idx, item in enumerate(slide.media):
            with cols[idx % 2]:
                _render_media_item(slide, item)
                st.write("")
        return

    # Cinema Stage mode: featured large media + clean clip selector strip
    media_key = f"active_media_{slide.id}"
    active_idx = st.session_state.get(media_key, 0)
    if active_idx >= len(slide.media):
        active_idx = 0
        st.session_state[media_key] = 0

    _render_media_item(slide, slide.media[active_idx])

    if len(slide.media) > 1:
        st.write("")
        icon_map = {"video": "🎬", "image": "🖼️", "audio": "🔊"}
        per_row = min(len(slide.media), 4)
        for row_start in range(0, len(slide.media), per_row):
            chunk = slide.media[row_start : row_start + per_row]
            btn_cols = st.columns(len(chunk), gap="small")
            for offset, item in enumerate(chunk):
                idx = row_start + offset
                label_text = item.caption or item.filename
                if len(label_text) > 22:
                    label_text = label_text[:20] + "…"
                btn_label = f"{icon_map.get(item.kind, '📎')} {idx + 1}. {label_text}"
                btn_type = "primary" if idx == active_idx else "secondary"
                if btn_cols[offset].button(
                    btn_label,
                    key=f"pick_media_{slide.id}_{idx}",
                    type=btn_type,
                    width="stretch",
                ):
                    st.session_state[media_key] = idx
                    st.rerun()


def _render_tags(tags: list[str], centered: bool = False) -> None:
    if not tags:
        return
    justify = "justify-content:center;" if centered else ""
    pills = "".join(f'<span class="rewind-tag">{esc(t)}</span>' for t in tags)
    render_html(f'<div class="rewind-tags" style="{justify}">{pills}</div>')


def _render_notes(slide: Slide, show_notes: bool) -> None:
    if not show_notes or not slide.talking_points:
        return
    bullets = "".join(f"<li>{esc(point)}</li>" for point in slide.talking_points)
    render_html(
        f'<div class="rewind-notes-box rewind-animate">'
        f'<div class="rewind-notes-title">🎤 Presenter Talking Points (Press N to hide)</div>'
        f'<ul>{bullets}</ul>'
        f'</div>'
    )


def _render_hero_slide(config: PresentationConfig, slide: Slide, total_slides: int) -> None:
    render_html(
        f'<div class="rewind-hero-wrap rewind-animate">'
        f'<div class="rewind-eyebrow">{esc(config.event_label)}</div>'
        f'<div class="rewind-hero-title">{esc(slide.title)}</div>'
        f'<div class="rewind-hero-sub">{esc(slide.subtitle)}</div>'
        f'<div class="rewind-hero-desc">{esc(slide.description)}</div>'
        f'<div style="font-family:\'JetBrains Mono\',monospace;font-size:0.86rem;color:#94A3B8;margin-bottom:0.8rem;">'
        f'Presented by <b style="color:#FFF;">{esc(config.presenter_name)}</b>'
        f'</div>'
        f'</div>'
    )
    _render_tags(slide.tags, centered=True)

    if slide.media:
        st.write("")
        _, mid, _ = st.columns([1, 4, 1])
        with mid:
            _render_media_stage(slide, compact_empty=True)

    st.write("")
    _, cta_col, _ = st.columns([2, 2, 2])
    with cta_col:
        if total_slides > 1 and st.button(
            "Start the 2026 Rewind  →",
            type="primary",
            width="stretch",
            key="hero_start_btn",
        ):
            st.session_state["slide_idx"] = 1
            st.rerun()


def _render_stats_slide(slide: Slide) -> None:
    render_html(
        f'<div class="rewind-animate">'
        f'<div class="rewind-eyebrow">{esc(slide.icon)} {esc(slide.category or "YEAR IN NUMBERS")}</div>'
        f'<div class="rewind-slide-title">{esc(slide.title)}</div>'
        f'<div class="rewind-slide-subtitle">{esc(slide.subtitle)}</div>'
        f'</div>'
    )

    if slide.stats:
        cards = "".join(
            f'<div class="rewind-big-stat">'
            f'<div class="rewind-big-stat-val">{esc(s.value)}</div>'
            f'<div class="rewind-big-stat-lbl">{esc(s.label)}</div>'
            f'</div>'
            for s in slide.stats
        )
        render_html(f'<div class="rewind-big-stats-grid rewind-animate">{cards}</div>')

    if slide.description:
        render_html(f'<div class="rewind-slide-desc">{esc(slide.description)}</div>')

    _render_tags(slide.tags)

    if slide.media:
        st.write("")
        _render_media_stage(slide, compact_empty=True)


def _render_project_slide(slide: Slide) -> None:
    left_col, right_col = st.columns([1.02, 1.32], gap="large")

    with left_col:
        num_html = (
            f'<span class="rewind-ghost-num">{esc(slide.number_label)}</span>'
            if slide.number_label
            else ""
        )
        cat_html = (
            f'<span class="rewind-eyebrow" style="margin-bottom:0;">{esc(slide.icon)} {esc(slide.category)}</span>'
            if slide.category
            else ""
        )
        render_html(
            f'<div class="rewind-animate">'
            f'<div class="rewind-header-row">{num_html}{cat_html}</div>'
            f'<div class="rewind-slide-title">{esc(slide.title)}</div>'
            f'<div class="rewind-slide-subtitle">{esc(slide.subtitle)}</div>'
            f'<div class="rewind-slide-desc">{esc(slide.description)}</div>'
            f'</div>'
        )

        if slide.family_hook:
            render_html(
                f'<div class="rewind-hook-card rewind-animate">'
                f'<div class="rewind-hook-label">💡 In Plain English</div>'
                f'<div class="rewind-hook-text">{esc(slide.family_hook)}</div>'
                f'</div>'
            )

        if slide.stats:
            cards = "".join(
                f'<div class="rewind-stat-card">'
                f'<div class="rewind-stat-value">{esc(s.value)}</div>'
                f'<div class="rewind-stat-label">{esc(s.label)}</div>'
                f'</div>'
                for s in slide.stats
            )
            render_html(f'<div class="rewind-stats-grid rewind-animate">{cards}</div>')

        _render_tags(slide.tags)

    with right_col:
        _render_media_stage(slide)


def _render_finale_slide(slide: Slide, active_slides: list[Slide]) -> None:
    render_html(
        f'<div class="rewind-hero-wrap rewind-animate" style="padding-top:0.8rem;padding-bottom:0.7rem;">'
        f'<div class="rewind-eyebrow">{esc(slide.icon)} {esc(slide.category or "Q&A")}</div>'
        f'<div class="rewind-hero-title" style="font-size:clamp(2.4rem, 5vw, 4.1rem);">{esc(slide.title)}</div>'
        f'<div class="rewind-hero-sub" style="margin-bottom:0.5rem;">{esc(slide.subtitle)}</div>'
        f'</div>'
    )

    if slide.media:
        _, mid, _ = st.columns([1, 3.5, 1])
        with mid:
            _render_media_stage(slide, compact_empty=True)
        st.write("")

    project_entries = [
        (idx, s) for idx, s in enumerate(active_slides) if s.kind == "project"
    ]
    if project_entries:
        for row_start in range(0, len(project_entries), 3):
            row = project_entries[row_start : row_start + 3]
            cols = st.columns(3, gap="medium")
            for col_i, (target_idx, proj) in enumerate(row):
                counts = media_summary_counts(proj)
                media_bits = []
                if counts["video"]:
                    media_bits.append(f"🎬 {counts['video']}")
                if counts["image"]:
                    media_bits.append(f"🖼️ {counts['image']}")
                if counts["audio"]:
                    media_bits.append(f"🔊 {counts['audio']}")
                media_badge = "  ".join(media_bits) if media_bits else "Text Slide"

                with cols[col_i]:
                    render_html(
                        f'<div class="rewind-finale-card rewind-animate" style="--card-accent:{esc(proj.accent)};">'
                        f'<div class="rewind-finale-meta">{esc(proj.number_label)} • {esc(proj.category)} • {media_badge}</div>'
                        f'<div class="rewind-finale-title">{esc(proj.icon)} {esc(proj.title)}</div>'
                        f'<div class="rewind-finale-sub">{esc(proj.subtitle)}</div>'
                        f'</div>'
                    )
                    if st.button(
                        f"Jump to {proj.title} →",
                        key=f"qa_jump_{proj.id}",
                        width="stretch",
                    ):
                        st.session_state["slide_idx"] = target_idx
                        st.rerun()


def _render_presenter_sidebar(
    config: PresentationConfig, active_slides: list[Slide], idx: int, slide: Slide
) -> None:
    """Keep secondary presenter tools tucked inside the collapsed sidebar."""
    with st.sidebar:
        st.markdown("### 🎛️ Presenter Controls")
        st.caption(f"Slide **{idx + 1}** of **{len(active_slides)}** • {slide.title}")

        if st.button(
            "⚙️ Back to Studio",
            key="enter_studio_btn",
            type="primary",
            shortcut="E",
            width="stretch",
            help="Return to Studio Editor (Shortcut: E)",
        ):
            st.session_state["studio_slide_id"] = slide.id
            st.session_state["mode"] = "studio"
            st.rerun()

        show_notes = bool(st.session_state.get("show_notes", config.show_talking_points))
        notes_label = "🎤 Hide Talking Points" if show_notes else "🎤 Show Talking Points"
        if st.button(
            notes_label,
            key="toggle_notes_btn",
            shortcut="N",
            width="stretch",
            help="Toggle presenter talking points (Shortcut: N)",
        ):
            st.session_state["show_notes"] = not show_notes
            st.rerun()

        st.divider()
        st.markdown("**🧭 Jump to Slide**")
        for s_i, s_item in enumerate(active_slides):
            prefix = "▶ " if s_i == idx else ""
            if st.button(
                f"{prefix}{s_i + 1}. {s_item.icon} {s_item.title}",
                key=f"quick_jump_{s_item.id}",
                type="primary" if s_i == idx else "tertiary",
                width="stretch",
            ):
                st.session_state["slide_idx"] = s_i
                st.rerun()


def render_presentation_mode(config: PresentationConfig) -> None:
    active_slides = [s for s in config.slides if s.enabled]
    if not active_slides:
        st.warning("All slides are currently hidden. Switch to Studio Mode to enable slides.")
        if st.button("⚙️ Open Studio Mode", type="primary"):
            st.session_state["mode"] = "studio"
            st.rerun()
        return

    idx = int(st.session_state.get("slide_idx", 0))
    idx = max(0, min(idx, len(active_slides) - 1))
    st.session_state["slide_idx"] = idx
    slide = active_slides[idx]

    _render_presenter_sidebar(config, active_slides, idx, slide)

    render_snowfall(config.snow_enabled)
    render_progress_bar(active_slides, idx)

    # Minimal top bar: ONLY Previous and Next
    prev_col, _, next_col = st.columns([1.05, 5.9, 1.05], gap="small")
    with prev_col:
        if st.button(
            "← Previous",
            key="nav_prev",
            disabled=(idx == 0),
            shortcut="Left",
            width="stretch",
            help="Previous slide (Left Arrow)",
        ):
            st.session_state["slide_idx"] = max(0, idx - 1)
            st.rerun()
    with next_col:
        if st.button(
            "Next →",
            key="nav_next",
            disabled=(idx >= len(active_slides) - 1),
            type="primary" if idx < len(active_slides) - 1 else "secondary",
            shortcut="Right",
            width="stretch",
            help="Next slide (Right Arrow)",
        ):
            st.session_state["slide_idx"] = min(len(active_slides) - 1, idx + 1)
            st.rerun()

    render_html("<div style='height:0.45rem'></div>")

    # Render active slide body
    if slide.kind == "hero":
        _render_hero_slide(config, slide, len(active_slides))
    elif slide.kind == "stats":
        _render_stats_slide(slide)
    elif slide.kind == "finale":
        _render_finale_slide(slide, active_slides)
    else:
        _render_project_slide(slide)

    show_notes = bool(st.session_state.get("show_notes", config.show_talking_points))
    _render_notes(slide, show_notes)
