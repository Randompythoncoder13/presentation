from __future__ import annotations

import html
import re
import streamlit as st

from rewind.models import Slide


def _safe_hex(color: str, fallback: str) -> str:
    if re.fullmatch(r"#[0-9A-Fa-f]{6}", color.strip()):
        return color.strip()
    return fallback


def inject_theme(
    accent: str = "#FF4B6E",
    accent_secondary: str = "#FBBF24",
    present_mode: bool = True,
) -> None:
    c1 = _safe_hex(accent, "#FF4B6E")
    c2 = _safe_hex(accent_secondary, "#FBBF24")

    chrome_css = (
        """
        header[data-testid="stHeader"] {
            background: transparent !important;
        }
        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        [data-testid="stStatusWidget"],
        #MainMenu,
        footer {
            visibility: hidden !important;
            height: 0 !important;
        }
        .block-container {
            padding-top: 1.6rem !important;
            padding-bottom: 1.5rem !important;
            padding-left: 2.6rem !important;
            padding-right: 2.6rem !important;
            max-width: 1520px !important;
        }
        """
        if present_mode
        else """
        [data-testid="stDecoration"],
        footer {
            visibility: hidden !important;
            height: 0 !important;
        }
        .block-container {
            padding-top: 1.4rem !important;
            padding-bottom: 3rem !important;
            max-width: 1460px !important;
        }
        """
    )

    css = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&display=swap');

    :root {{
        --accent: {c1};
        --accent2: {c2};
        --bg-deep: #070A13;
        --glass-bg: rgba(17, 23, 41, 0.72);
        --glass-border: rgba(255, 255, 255, 0.10);
        --text-main: #F8FAFC;
        --text-muted: #94A3B8;
    }}

    {chrome_css}

    .stApp {{
        background:
            radial-gradient(ellipse 68% 52% at 14% 12%, color-mix(in srgb, var(--accent) 24%, transparent), transparent 70%),
            radial-gradient(ellipse 58% 48% at 88% 18%, color-mix(in srgb, var(--accent2) 20%, transparent), transparent 72%),
            radial-gradient(ellipse 60% 45% at 50% 96%, color-mix(in srgb, var(--accent) 12%, transparent), transparent 75%),
            linear-gradient(180deg, #070A13 0%, #0B1020 52%, #070A13 100%) !important;
        color: var(--text-main);
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }}

    @keyframes rewindFadeUp {{
        0% {{ opacity: 0; transform: translateY(16px); }}
        100% {{ opacity: 1; transform: translateY(0); }}
    }}

    @keyframes rewindGlow {{
        0%, 100% {{ box-shadow: 0 0 28px color-mix(in srgb, var(--accent) 22%, transparent); }}
        50% {{ box-shadow: 0 0 44px color-mix(in srgb, var(--accent2) 30%, transparent); }}
    }}

    .rewind-animate {{
        animation: rewindFadeUp 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
    }}

    /* Segmented Rewind Story Progress Bar */
    .rewind-progress-wrap {{
        display: flex;
        gap: 6px;
        width: 100%;
        margin-bottom: 0.9rem;
        padding: 2px 0;
    }}
    .rewind-progress-seg {{
        flex: 1;
        height: 5px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.13);
        overflow: hidden;
        transition: all 0.3s ease;
    }}
    .rewind-progress-seg.done {{
        background: linear-gradient(90deg, var(--accent), var(--accent2));
        opacity: 0.65;
    }}
    .rewind-progress-seg.active {{
        background: linear-gradient(90deg, var(--accent), var(--accent2));
        box-shadow: 0 0 12px color-mix(in srgb, var(--accent) 65%, transparent);
        height: 6px;
    }}

    /* Badges & Pills */
    .rewind-eyebrow {{
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 6px 14px;
        border-radius: 999px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #FFFFFF;
        background: linear-gradient(
            135deg,
            color-mix(in srgb, var(--accent) 32%, rgba(15, 23, 42, 0.85)),
            color-mix(in srgb, var(--accent2) 22%, rgba(15, 23, 42, 0.85))
        );
        border: 1px solid color-mix(in srgb, var(--accent) 55%, rgba(255,255,255,0.18));
        margin-bottom: 0.85rem;
    }}

    .rewind-hero-wrap {{
        text-align: center;
        padding: 2.2rem 1rem 1.4rem 1rem;
        max-width: 1080px;
        margin: 0 auto;
    }}

    .rewind-hero-title {{
        font-family: 'Space Grotesk', sans-serif;
        font-size: clamp(3rem, 6.8vw, 5.7rem);
        font-weight: 700;
        line-height: 1.02;
        letter-spacing: -0.03em;
        margin: 0.4rem 0 0.9rem 0;
        background: linear-gradient(115deg, #FFFFFF 12%, var(--accent) 56%, var(--accent2) 95%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }}

    .rewind-hero-sub {{
        font-size: clamp(1.18rem, 2.1vw, 1.55rem);
        font-weight: 500;
        color: #E2E8F0;
        max-width: 820px;
        margin: 0 auto 1.1rem auto;
        line-height: 1.45;
    }}

    .rewind-hero-desc {{
        font-size: 1.02rem;
        color: var(--text-muted);
        max-width: 720px;
        margin: 0 auto 1.4rem auto;
        line-height: 1.6;
    }}

    /* Project Spotlight Typography */
    .rewind-header-row {{
        display: flex;
        align-items: baseline;
        gap: 14px;
        margin-bottom: 0.2rem;
    }}
    .rewind-ghost-num {{
        font-family: 'Space Grotesk', sans-serif;
        font-size: clamp(2.1rem, 3.2vw, 3.1rem);
        font-weight: 700;
        line-height: 1;
        background: linear-gradient(135deg, var(--accent), var(--accent2));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        opacity: 0.92;
    }}
    .rewind-slide-title {{
        font-family: 'Space Grotesk', sans-serif;
        font-size: clamp(2.05rem, 3.5vw, 3.15rem);
        font-weight: 700;
        line-height: 1.08;
        letter-spacing: -0.025em;
        color: #FFFFFF;
        margin: 0.15rem 0 0.55rem 0;
    }}
    .rewind-slide-subtitle {{
        font-size: 1.12rem;
        font-weight: 500;
        color: color-mix(in srgb, var(--accent) 40%, #E2E8F0);
        margin-bottom: 0.95rem;
        line-height: 1.4;
    }}
    .rewind-slide-desc {{
        font-size: 1.0rem;
        color: #CBD5E1;
        line-height: 1.62;
        margin-bottom: 1.05rem;
    }}

    /* Plain-English Family Callout */
    .rewind-hook-card {{
        background: linear-gradient(
            135deg,
            rgba(255, 255, 255, 0.06),
            color-mix(in srgb, var(--accent) 10%, rgba(15, 23, 42, 0.55))
        );
        border: 1px solid rgba(255, 255, 255, 0.11);
        border-left: 4px solid var(--accent);
        border-radius: 14px;
        padding: 0.85rem 1.05rem;
        margin-bottom: 1.1rem;
    }}
    .rewind-hook-label {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: var(--accent2);
        margin-bottom: 0.25rem;
    }}
    .rewind-hook-text {{
        font-size: 0.98rem;
        color: #F1F5F9;
        line-height: 1.48;
    }}

    /* Stat Cards */
    .rewind-stats-grid {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(135px, 1fr));
        gap: 12px;
        margin: 0.85rem 0 1.15rem 0;
    }}
    .rewind-stat-card {{
        background: var(--glass-bg);
        border: 1px solid var(--glass-border);
        border-radius: 16px;
        padding: 0.95rem 1rem;
        backdrop-filter: blur(12px);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }}
    .rewind-stat-card:hover {{
        transform: translateY(-2px);
        border-color: color-mix(in srgb, var(--accent) 55%, rgba(255,255,255,0.2));
    }}
    .rewind-stat-value {{
        font-family: 'Space Grotesk', sans-serif;
        font-size: clamp(1.35rem, 2.2vw, 1.95rem);
        font-weight: 700;
        line-height: 1.12;
        background: linear-gradient(120deg, #FFFFFF 15%, var(--accent) 68%, var(--accent2) 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.25rem;
    }}
    .rewind-stat-label {{
        font-size: 0.8rem;
        font-weight: 500;
        color: var(--text-muted);
        line-height: 1.3;
    }}

    /* Big Year-In-Numbers Bento Cards */
    .rewind-big-stats-grid {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
        gap: 18px;
        margin: 1.6rem 0 1.5rem 0;
    }}
    .rewind-big-stat {{
        background: linear-gradient(
            145deg,
            rgba(18, 25, 45, 0.86),
            color-mix(in srgb, var(--accent) 14%, rgba(12, 16, 30, 0.9))
        );
        border: 1px solid color-mix(in srgb, var(--accent) 34%, rgba(255,255,255,0.12));
        border-radius: 22px;
        padding: 1.6rem 1.5rem;
        text-align: left;
        animation: rewindGlow 5s ease-in-out infinite;
    }}
    .rewind-big-stat-val {{
        font-family: 'Space Grotesk', sans-serif;
        font-size: clamp(2.2rem, 3.8vw, 3.3rem);
        font-weight: 700;
        line-height: 1.05;
        background: linear-gradient(120deg, #FFFFFF 15%, var(--accent) 60%, var(--accent2) 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.45rem;
    }}
    .rewind-big-stat-lbl {{
        font-size: 1.02rem;
        color: #E2E8F0;
        font-weight: 500;
    }}

    /* Tech Stack Pills */
    .rewind-tags {{
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 0.4rem;
    }}
    .rewind-tag {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.76rem;
        font-weight: 600;
        padding: 5px 11px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.13);
        color: #E2E8F0;
    }}

    /* Media Stage Bezel */
    .rewind-stage-header {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0.55rem 0.95rem;
        border-radius: 14px 14px 0 0;
        background: rgba(15, 23, 42, 0.85);
        border: 1px solid color-mix(in srgb, var(--accent) 38%, rgba(255,255,255,0.12));
        border-bottom: none;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.78rem;
        color: #CBD5E1;
    }}
    .rewind-dots {{
        display: inline-flex;
        gap: 6px;
        align-items: center;
    }}
    .rewind-dot {{
        width: 9px;
        height: 9px;
        border-radius: 50%;
        display: inline-block;
    }}

    .rewind-caption-bar {{
        margin-top: 0.45rem;
        padding: 0.6rem 0.9rem;
        border-radius: 12px;
        background: rgba(15, 23, 42, 0.65);
        border: 1px solid rgba(255, 255, 255, 0.09);
        color: #E2E8F0;
        font-size: 0.92rem;
    }}

    .rewind-placeholder {{
        min-height: 360px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 2.2rem 1.8rem;
        border-radius: 22px;
        background:
            radial-gradient(circle at 50% 35%, color-mix(in srgb, var(--accent) 22%, transparent), transparent 65%),
            rgba(14, 19, 36, 0.78);
        border: 1.5px dashed color-mix(in srgb, var(--accent) 50%, rgba(255,255,255,0.22));
    }}
    .rewind-placeholder-icon {{
        font-size: 3.4rem;
        margin-bottom: 0.75rem;
    }}
    .rewind-placeholder-title {{
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.35rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 0.45rem;
    }}
    .rewind-placeholder-sub {{
        font-size: 0.94rem;
        color: #94A3B8;
        max-width: 420px;
        line-height: 1.55;
    }}
    .rewind-code-pill {{
        display: inline-block;
        margin-top: 0.9rem;
        padding: 6px 12px;
        border-radius: 8px;
        background: rgba(0, 0, 0, 0.42);
        border: 1px solid rgba(255, 255, 255, 0.14);
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.82rem;
        color: var(--accent2);
    }}

    /* Audio Showcase Card */
    .rewind-audio-card {{
        padding: 1.6rem 1.4rem;
        border-radius: 18px;
        background: linear-gradient(
            135deg,
            rgba(15, 23, 42, 0.9),
            color-mix(in srgb, var(--accent) 18%, rgba(15, 23, 42, 0.92))
        );
        border: 1px solid color-mix(in srgb, var(--accent) 45%, rgba(255,255,255,0.14));
        text-align: center;
        margin-bottom: 0.75rem;
    }}

    /* Presenter Talking Points Drawer */
    .rewind-notes-box {{
        margin-top: 1.1rem;
        padding: 1rem 1.25rem;
        border-radius: 16px;
        background: rgba(15, 23, 42, 0.88);
        border: 1px solid rgba(251, 191, 36, 0.35);
    }}
    .rewind-notes-title {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.78rem;
        font-weight: 700;
        color: #FBBF24;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 0.5rem;
    }}
    .rewind-notes-box ul {{
        margin: 0;
        padding-left: 1.25rem;
        color: #E2E8F0;
        line-height: 1.6;
        font-size: 0.95rem;
    }}

    /* Finale Bento Project Card */
    .rewind-finale-card {{
        padding: 1.05rem 1.1rem 0.95rem 1.1rem;
        border-radius: 16px;
        background: rgba(15, 23, 42, 0.78);
        border: 1px solid rgba(255, 255, 255, 0.10);
        border-top: 3px solid var(--card-accent, var(--accent));
        margin-bottom: 0.45rem;
        min-height: 126px;
    }}
    .rewind-finale-meta {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.7rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--card-accent, var(--accent));
        margin-bottom: 0.25rem;
    }}
    .rewind-finale-title {{
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.15rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 0.25rem;
    }}
    .rewind-finale-sub {{
        font-size: 0.85rem;
        color: #94A3B8;
        line-height: 1.4;
    }}

    /* Refine Streamlit Media Elements */
    [data-testid="stVideo"] video,
    [data-testid="stImage"] img {{
        border-radius: 14px !important;
        box-shadow: 0 18px 46px rgba(0, 0, 0, 0.45);
    }}

    /* Subtle Festive Snowfall */
    .snow-container {{
        pointer-events: none;
        position: fixed;
        inset: 0;
        overflow: hidden;
        z-index: 9999;
    }}
    .snowflake {{
        position: absolute;
        top: -10px;
        color: rgba(255, 255, 255, 0.55);
        user-select: none;
        animation-name: snowfall;
        animation-timing-function: linear;
        animation-iteration-count: infinite;
    }}
    @keyframes snowfall {{
        0% {{ transform: translateY(-5vh) translateX(0px); opacity: 0; }}
        10% {{ opacity: 0.65; }}
        90% {{ opacity: 0.55; }}
        100% {{ transform: translateY(105vh) translateX(28px); opacity: 0; }}
    }}

    /* Studio Cards */
    .studio-banner {{
        padding: 1.1rem 1.4rem;
        border-radius: 18px;
        background: linear-gradient(135deg, rgba(255, 75, 110, 0.16), rgba(56, 189, 248, 0.12));
        border: 1px solid rgba(255, 255, 255, 0.12);
        margin-bottom: 1rem;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_html(markup: str) -> None:
    """Render raw HTML directly into the DOM without Markdown parsing."""
    st.html(markup)


def render_snowfall(enabled: bool) -> None:
    if not enabled:
        return
    flakes = [
        (5, 11, 0, 10),
        (14, 15, 2, 13),
        (23, 13, 5, 9),
        (34, 17, 1, 14),
        (46, 12, 4, 11),
        (58, 16, 3, 12),
        (69, 14, 6, 10),
        (79, 18, 2, 15),
        (88, 12, 5, 9),
        (95, 15, 1, 12),
    ]
    spans = "".join(
        f'<span class="snowflake" style="left:{left}%; animation-duration:{dur}s; '
        f'animation-delay:{delay}s; font-size:{size}px;">❄</span>'
        for left, dur, delay, size in flakes
    )
    render_html(f'<div class="snow-container" aria-hidden="true">{spans}</div>')


def render_progress_bar(slides: list[Slide], current_idx: int) -> None:
    segs = []
    for idx, slide in enumerate(slides):
        cls = "active" if idx == current_idx else ("done" if idx < current_idx else "")
        title = html.escape(slide.title)
        segs.append(f'<div class="rewind-progress-seg {cls}" title="{title}"></div>')
    render_html(f'<div class="rewind-progress-wrap">{"".join(segs)}</div>')


def esc(text: str) -> str:
    return html.escape(text or "")
