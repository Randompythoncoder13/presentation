from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import streamlit as st

from rewind.models import ACCENT_PRESETS, PresentationConfig, Slide, StatItem
from rewind.storage import (
    MEDIA_ROOT,
    delete_media_item,
    media_file_path,
    media_summary_counts,
    reset_presentation_to_default,
    save_presentation,
    save_uploaded_files,
    slide_media_dir,
    slugify_slide_id,
    sync_all_media,
)
from rewind.theme import render_html


def _open_folder_in_explorer(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    try:
        if sys.platform.startswith("win"):
            os.startfile(str(folder))  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(folder)])
        else:
            subprocess.Popen(["xdg-open", str(folder)])
    except OSError as exc:
        st.error(f"Could not open folder automatically: {exc}")


def _find_slide_index(config: PresentationConfig, slide_id: str) -> int:
    for i, s in enumerate(config.slides):
        if s.id == slide_id:
            return i
    return 0


def render_studio_mode(config: PresentationConfig) -> None:
    render_html(
        '<div class="studio-banner">'
        '<div style="font-family:\'JetBrains Mono\',monospace;font-size:0.76rem;color:#FBBF24;'
        'letter-spacing:0.12em;text-transform:uppercase;margin-bottom:0.2rem;">'
        '2026 CODE REWIND • DRAG &amp; DROP BUILDER</div>'
        '<div style="font-family:\'Space Grotesk\',sans-serif;font-size:1.75rem;font-weight:700;color:#FFF;">'
        'Presentation Studio</div>'
        '<div style="color:#CBD5E1;font-size:0.94rem;margin-top:0.2rem;">'
        'Drag and drop videos, screenshots, GIFs, or audio clips onto any slide — or drop files '
        'directly into the <code>media/</code> folders on your PC. Everything saves automatically.'
        '</div>'
        '</div>'
    )

    # Top Studio Action Bar
    a1, a2, a3, a4 = st.columns([1.45, 1.25, 1.35, 1.25], gap="small")
    with a1:
        if st.button(
            "🎬 Present This Slide",
            type="primary",
            width="stretch",
            help="Switch to fullscreen Rewind Presentation Mode",
        ):
            selected_id = st.session_state.get("studio_slide_id")
            enabled_slides = [s for s in config.slides if s.enabled]
            target_idx = 0
            for idx, s in enumerate(enabled_slides):
                if s.id == selected_id:
                    target_idx = idx
                    break
            st.session_state["slide_idx"] = target_idx
            st.session_state["mode"] = "present"
            st.rerun()

    with a2:
        if st.button("🚀 Present From Start", width="stretch"):
            st.session_state["slide_idx"] = 0
            st.session_state["mode"] = "present"
            st.rerun()

    with a3:
        if st.button("🔄 Sync media/ Folders", width="stretch"):
            sync_all_media(config)
            save_presentation(config)
            st.toast("Synced all media folders!", icon="✅")
            st.rerun()

    with a4:
        if st.button("📁 Open media/ Folder", width="stretch"):
            _open_folder_in_explorer(MEDIA_ROOT)
            st.toast(f"Opened {MEDIA_ROOT}", icon="📁")

    # Global Deck Settings Expander
    with st.expander("⚙️ Global Presentation Settings & Backup", expanded=False):
        g1, g2, g3 = st.columns(3)
        new_title = g1.text_input("Presentation Title", value=config.title)
        new_presenter = g2.text_input("Presenter Name", value=config.presenter_name)
        new_event = g3.text_input("Event Banner", value=config.event_label)

        t1, t2, t3 = st.columns(3)
        new_snow = t1.toggle("❄️ Festive Falling Snow", value=config.snow_enabled)
        new_notes_default = t2.toggle(
            "🎤 Show Talking Points by Default",
            value=config.show_talking_points,
        )
        if t3.button("💾 Save Global Settings", type="primary", width="stretch"):
            config.title = new_title
            config.presenter_name = new_presenter
            config.event_label = new_event
            config.snow_enabled = new_snow
            config.show_talking_points = new_notes_default
            save_presentation(config)
            st.toast("Saved global settings!", icon="💾")
            st.rerun()

        st.divider()
        r_col1, r_col2 = st.columns([3, 1])
        r_col1.caption(
            "Resetting restores the default 12-slide 2026 Rewind text & order from projects.txt "
            "(files inside media/ folders are kept safe)."
        )
        if r_col2.button("♻️ Reset Default Deck", width="stretch"):
            reset_presentation_to_default()
            st.toast("Restored default 2026 deck!", icon="♻️")
            st.rerun()

    st.write("")
    deck_col, editor_col = st.columns([1.05, 2.35], gap="large")

    # Ensure valid selected slide
    if not config.slides:
        st.error("No slides found.")
        return

    selected_id = st.session_state.get("studio_slide_id", config.slides[0].id)
    selected_idx = _find_slide_index(config, selected_id)
    slide = config.slides[selected_idx]
    st.session_state["studio_slide_id"] = slide.id

    # Left Column: Slide Deck List + Reorder + Add Slide
    with deck_col:
        st.subheader(f"Slides ({len(config.slides)})")
        for idx, s in enumerate(config.slides):
            counts = media_summary_counts(s)
            total_media = counts["video"] + counts["image"] + counts["audio"]
            status_dot = "🟢" if s.enabled else "⚪"
            media_tag = f"  [{total_media} media]" if total_media else ""
            is_selected = idx == selected_idx

            if st.button(
                f"{status_dot} {idx + 1}. {s.icon} {s.title}{media_tag}",
                key=f"select_slide_{s.id}",
                type="primary" if is_selected else "secondary",
                width="stretch",
            ):
                st.session_state["studio_slide_id"] = s.id
                st.rerun()

        st.write("")
        mv1, mv2 = st.columns(2, gap="small")
        if mv1.button("⬆️ Move Up", disabled=(selected_idx == 0), width="stretch"):
            config.slides[selected_idx - 1], config.slides[selected_idx] = (
                config.slides[selected_idx],
                config.slides[selected_idx - 1],
            )
            save_presentation(config)
            st.rerun()
        if mv2.button(
            "⬇️ Move Down",
            disabled=(selected_idx >= len(config.slides) - 1),
            width="stretch",
        ):
            config.slides[selected_idx + 1], config.slides[selected_idx] = (
                config.slides[selected_idx],
                config.slides[selected_idx + 1],
            )
            save_presentation(config)
            st.rerun()

        st.divider()
        with st.popover("➕ Add New Slide", width="stretch"):
            add_title = st.text_input("Slide Title", placeholder="e.g., Bonus Demo or 2027 Teaser")
            add_kind = st.selectbox(
                "Slide Template",
                options=["project", "stats", "hero", "finale"],
                format_func=lambda k: {
                    "project": "Project Spotlight (Text + Media Stage)",
                    "stats": "Big Numbers / Highlights",
                    "hero": "Title / Chapter Banner",
                    "finale": "Interactive Finale / Q&A Grid",
                }[k],
            )
            add_icon = st.text_input("Icon Emoji", value="✨")
            if st.button("Create Slide", type="primary", width="stretch"):
                title_clean = add_title.strip() or "New Project"
                new_id = slugify_slide_id(title_clean, [s.id for s in config.slides])
                new_slide = Slide(
                    id=new_id,
                    kind=add_kind,
                    number_label=f"{len(config.slides):02d}",
                    category="BONUS HIGHLIGHT",
                    icon=add_icon.strip() or "✨",
                    title=title_clean,
                    subtitle="Add your punchy one-liner here",
                    description="Describe what you built and why it's awesome.",
                )
                insert_pos = max(0, len(config.slides) - 1)
                config.slides.insert(insert_pos, new_slide)
                save_presentation(config)
                st.session_state["studio_slide_id"] = new_slide.id
                st.toast(f"Added slide '{title_clean}'!", icon="➕")
                st.rerun()

    # Right Column: Selected Slide Workshop
    with editor_col:
        h_left, h_right = st.columns([3, 1])
        h_left.markdown(f"### {slide.icon} {slide.title}")
        if h_right.button("📁 Slide Folder", width="stretch", help=f"Open media/{slide.id}/"):
            _open_folder_in_explorer(slide_media_dir(slide.id))

        tab_media, tab_content, tab_notes, tab_settings = st.tabs(
            [
                f"📥 Drag & Drop Media ({len(slide.media)})",
                "✏️ Text, Stats & Colors",
                f"🎤 Talking Points ({len(slide.talking_points)})",
                "🛠️ Slide Options",
            ]
        )

        # TAB 1: Drag & Drop Media Manager
        with tab_media:
            st.caption(
                f"Drop videos (MP4/MOV/WebM), screenshots/GIFs (PNG/JPG/WebP/GIF), or audio (MP3/WAV/OGG) "
                f"below — or drag them straight into `media/{slide.id}/` in File Explorer."
            )

            uploader_counter_key = f"uploader_rev_{slide.id}"
            rev = st.session_state.get(uploader_counter_key, 0)
            uploaded = st.file_uploader(
                "Drag & drop files for this slide",
                type=[
                    "mp4",
                    "mov",
                    "webm",
                    "m4v",
                    "png",
                    "jpg",
                    "jpeg",
                    "webp",
                    "gif",
                    "mp3",
                    "wav",
                    "ogg",
                    "m4a",
                ],
                accept_multiple_files=True,
                key=f"uploader_{slide.id}_{rev}",
            )

            if uploaded:
                added_names = save_uploaded_files(slide, uploaded)
                save_presentation(config)
                st.session_state[uploader_counter_key] = rev + 1
                if added_names:
                    st.toast(f"Added {len(added_names)} file(s) to {slide.title}!", icon="🎉")
                else:
                    st.toast("Files already present in this slide's folder.", icon="ℹ️")
                st.rerun()

            layout_col, _ = st.columns([1.4, 1.6])
            new_layout = layout_col.radio(
                "Media Display Style",
                options=["stage", "grid"],
                index=0 if slide.media_layout == "stage" else 1,
                format_func=lambda v: (
                    "🎬 Cinema Stage (Big Hero + Clip Switcher)"
                    if v == "stage"
                    else "🖼️ Side-by-Side Gallery Grid"
                ),
                horizontal=True,
                key=f"layout_radio_{slide.id}",
            )
            if new_layout != slide.media_layout:
                slide.media_layout = new_layout
                save_presentation(config)
                st.toast("Updated media display style!", icon="✨")

            st.divider()

            if not slide.media:
                st.info(
                    f"No media added to **{slide.title}** yet. Drag files into the dropzone above "
                    f"or copy them into `media/{slide.id}/`."
                )
            else:
                for m_idx, item in enumerate(slide.media):
                    path = media_file_path(slide.id, item.filename)
                    with st.container(border=True):
                        preview_col, meta_col = st.columns([1.2, 1.5], gap="medium")
                        with preview_col:
                            if path.exists():
                                if item.kind == "video":
                                    st.video(str(path), width="stretch")
                                elif item.kind == "image":
                                    st.image(str(path), width="stretch")
                                elif item.kind == "audio":
                                    st.audio(str(path), width="stretch")
                            else:
                                st.warning(f"File missing on disk: {item.filename}")

                        with meta_col:
                            st.markdown(f"**`{item.filename}`** · _{item.kind.upper()}_")
                            new_cap = st.text_input(
                                "Caption",
                                value=item.caption,
                                key=f"cap_{slide.id}_{m_idx}_{item.filename}",
                            )
                            new_auto = item.autoplay
                            new_loop = item.loop
                            new_mute = item.muted
                            if item.kind in ("video", "audio"):
                                o1, o2, o3 = st.columns(3)
                                new_auto = o1.checkbox(
                                    "Autoplay",
                                    value=item.autoplay,
                                    key=f"auto_{slide.id}_{m_idx}_{item.filename}",
                                )
                                new_loop = o2.checkbox(
                                    "Loop",
                                    value=item.loop,
                                    key=f"loop_{slide.id}_{m_idx}_{item.filename}",
                                )
                                if item.kind == "video":
                                    new_mute = o3.checkbox(
                                        "Muted",
                                        value=item.muted,
                                        key=f"mute_{slide.id}_{m_idx}_{item.filename}",
                                    )

                            if (
                                new_cap != item.caption
                                or new_auto != item.autoplay
                                or new_loop != item.loop
                                or new_mute != item.muted
                            ):
                                item.caption = new_cap
                                item.autoplay = new_auto
                                item.loop = new_loop
                                item.muted = new_mute
                                save_presentation(config)

                            b1, b2, b3 = st.columns(3, gap="small")
                            if b1.button(
                                "⬆️ Earlier",
                                key=f"m_up_{slide.id}_{m_idx}",
                                disabled=(m_idx == 0),
                                width="stretch",
                            ):
                                slide.media[m_idx - 1], slide.media[m_idx] = (
                                    slide.media[m_idx],
                                    slide.media[m_idx - 1],
                                )
                                save_presentation(config)
                                st.rerun()
                            if b2.button(
                                "⬇️ Later",
                                key=f"m_dn_{slide.id}_{m_idx}",
                                disabled=(m_idx >= len(slide.media) - 1),
                                width="stretch",
                            ):
                                slide.media[m_idx + 1], slide.media[m_idx] = (
                                    slide.media[m_idx],
                                    slide.media[m_idx + 1],
                                )
                                save_presentation(config)
                                st.rerun()
                            if b3.button(
                                "🗑️ Remove",
                                key=f"m_del_{slide.id}_{m_idx}",
                                width="stretch",
                            ):
                                delete_media_item(slide, item.filename)
                                save_presentation(config)
                                st.toast(f"Removed {item.filename}", icon="🗑️")
                                st.rerun()

        # TAB 2: Text, Stats & Colors
        with tab_content:
            with st.form(key=f"content_form_{slide.id}"):
                c1, c2, c3 = st.columns([2.2, 1.2, 0.8])
                title_val = c1.text_input("Slide Title", value=slide.title)
                cat_val = c2.text_input("Category Badge", value=slide.category)
                num_val = c3.text_input("Number / Label", value=slide.number_label)

                s1, s2 = st.columns([3.4, 0.8])
                sub_val = s1.text_input("Punchy Tagline", value=slide.subtitle)
                icon_val = s2.text_input("Icon", value=slide.icon)

                desc_val = st.text_area("Synopsis / Description", value=slide.description, height=105)
                hook_val = st.text_area(
                    "💡 'In Plain English' Family Hook (optional — great for non-tech relatives!)",
                    value=slide.family_hook,
                    height=75,
                )
                tags_str = st.text_input(
                    "Tech / Topic Tags (comma-separated)",
                    value=", ".join(slide.tags),
                )

                st.markdown("**Highlight Stat Cards** (leave blank to hide a card)")
                stat_inputs: list[tuple[str, str]] = []
                existing_stats = slide.stats + [StatItem("", "") for _ in range(max(0, 4 - len(slide.stats)))]
                for s_i in range(4):
                    sc1, sc2 = st.columns([1, 2])
                    sv = sc1.text_input(
                        f"Stat {s_i + 1} Value",
                        value=existing_stats[s_i].value,
                        placeholder="e.g., 2,000,000",
                        key=f"sv_{slide.id}_{s_i}",
                    )
                    sl = sc2.text_input(
                        f"Stat {s_i + 1} Label",
                        value=existing_stats[s_i].label,
                        placeholder="e.g., Operations / Second",
                        key=f"sl_{slide.id}_{s_i}",
                    )
                    stat_inputs.append((sv, sl))

                st.markdown("**Slide Rewind Color Glow**")
                preset_name = st.selectbox(
                    "Quick Color Palette (optional)",
                    options=["Keep Custom Colors"] + list(ACCENT_PRESETS.keys()),
                )
                cp1, cp2 = st.columns(2)
                col1_val = cp1.color_picker("Primary Accent", value=slide.accent)
                col2_val = cp2.color_picker("Secondary Accent", value=slide.accent_secondary)

                if st.form_submit_button("💾 Save Slide Changes", type="primary", width="stretch"):
                    slide.title = title_val.strip() or slide.title
                    slide.category = cat_val.strip()
                    slide.number_label = num_val.strip()
                    slide.subtitle = sub_val.strip()
                    slide.icon = icon_val.strip() or "✨"
                    slide.description = desc_val.strip()
                    slide.family_hook = hook_val.strip()
                    slide.tags = [t.strip() for t in tags_str.split(",") if t.strip()]
                    slide.stats = [
                        StatItem(v.strip(), lbl.strip())
                        for v, lbl in stat_inputs
                        if v.strip() or lbl.strip()
                    ]
                    if preset_name != "Keep Custom Colors":
                        slide.accent, slide.accent_secondary = ACCENT_PRESETS[preset_name]
                    else:
                        slide.accent = col1_val
                        slide.accent_secondary = col2_val
                    save_presentation(config)
                    st.toast(f"Saved '{slide.title}'!", icon="💾")
                    st.rerun()

        # TAB 3: Presenter Talking Points
        with tab_notes:
            st.caption(
                "One talking point per line. During your live presentation, press **N** anytime "
                "to show or hide these cues."
            )
            with st.form(key=f"notes_form_{slide.id}"):
                notes_text = st.text_area(
                    "Talking Points",
                    value="\n".join(slide.talking_points),
                    height=220,
                    placeholder="Write bullet points to remind yourself what to mention...",
                )
                if st.form_submit_button("💾 Save Talking Points", type="primary", width="stretch"):
                    slide.talking_points = [
                        line.strip() for line in notes_text.splitlines() if line.strip()
                    ]
                    save_presentation(config)
                    st.toast("Saved talking points!", icon="🎤")
                    st.rerun()

        # TAB 4: Slide Options
        with tab_settings:
            new_enabled = st.toggle(
                "Include this slide in presentation",
                value=slide.enabled,
                key=f"en_toggle_{slide.id}",
            )
            if new_enabled != slide.enabled:
                slide.enabled = new_enabled
                save_presentation(config)
                st.rerun()

            new_kind = st.selectbox(
                "Slide Template Type",
                options=["project", "stats", "hero", "finale"],
                index=["project", "stats", "hero", "finale"].index(slide.kind)
                if slide.kind in ("project", "stats", "hero", "finale")
                else 0,
                key=f"kind_select_{slide.id}",
            )
            if new_kind != slide.kind:
                slide.kind = new_kind
                save_presentation(config)
                st.toast(f"Switched template to '{new_kind}'", icon="🎨")
                st.rerun()

            st.caption(f"Slide folder ID: `media/{slide.id}/`")
            st.divider()
            if len(config.slides) > 1:
                if st.button("🗑️ Delete This Slide", key=f"del_slide_{slide.id}"):
                    config.slides.pop(selected_idx)
                    save_presentation(config)
                    st.session_state["studio_slide_id"] = config.slides[max(0, selected_idx - 1)].id
                    st.toast("Slide deleted (media files kept on disk).", icon="🗑️")
                    st.rerun()
