from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class StatItem:
    value: str
    label: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> StatItem:
        return cls(
            value=str(data.get("value", "")),
            label=str(data.get("label", "")),
        )


@dataclass
class MediaItem:
    filename: str
    kind: str  # "video" | "image" | "audio"
    caption: str = ""
    autoplay: bool = False
    loop: bool = False
    muted: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> MediaItem:
        return cls(
            filename=str(data.get("filename", "")),
            kind=str(data.get("kind", "image")),
            caption=str(data.get("caption", "")),
            autoplay=bool(data.get("autoplay", False)),
            loop=bool(data.get("loop", False)),
            muted=bool(data.get("muted", False)),
        )


@dataclass
class Slide:
    id: str
    kind: str  # "hero" | "stats" | "project" | "finale"
    title: str
    subtitle: str = ""
    description: str = ""
    family_hook: str = ""
    category: str = ""
    number_label: str = ""
    icon: str = "✨"
    accent: str = "#38BDF8"
    accent_secondary: str = "#818CF8"
    enabled: bool = True
    media_layout: str = "stage"  # "stage" | "grid"
    stats: list[StatItem] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    talking_points: list[str] = field(default_factory=list)
    media: list[MediaItem] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Slide:
        return cls(
            id=str(data.get("id", "slide")),
            kind=str(data.get("kind", "project")),
            title=str(data.get("title", "Untitled Slide")),
            subtitle=str(data.get("subtitle", "")),
            description=str(data.get("description", "")),
            family_hook=str(data.get("family_hook", "")),
            category=str(data.get("category", "")),
            number_label=str(data.get("number_label", "")),
            icon=str(data.get("icon", "✨")),
            accent=str(data.get("accent", "#38BDF8")),
            accent_secondary=str(data.get("accent_secondary", "#818CF8")),
            enabled=bool(data.get("enabled", True)),
            media_layout=str(data.get("media_layout", "stage")),
            stats=[StatItem.from_dict(s) for s in data.get("stats", [])],
            tags=[str(t) for t in data.get("tags", [])],
            talking_points=[str(p) for p in data.get("talking_points", [])],
            media=[MediaItem.from_dict(m) for m in data.get("media", [])],
        )


@dataclass
class PresentationConfig:
    title: str = "2026 CODE REWIND"
    presenter_name: str = "Caleb"
    event_label: str = "🎄 Christmas Talent Show • 2026"
    snow_enabled: bool = True
    show_talking_points: bool = False
    slides: list[Slide] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PresentationConfig:
        return cls(
            title=str(data.get("title", "2026 CODE REWIND")),
            presenter_name=str(data.get("presenter_name", "Caleb")),
            event_label=str(data.get("event_label", "🎄 Christmas Talent Show • 2026")),
            snow_enabled=bool(data.get("snow_enabled", True)),
            show_talking_points=bool(data.get("show_talking_points", False)),
            slides=[Slide.from_dict(s) for s in data.get("slides", [])],
        )


ACCENT_PRESETS: dict[str, tuple[str, str]] = {
    "Rewind Rose & Gold": ("#FF4B6E", "#FFB84D"),
    "Emerald Business": ("#10B981", "#38BDF8"),
    "Cyber Cyan": ("#06B6D4", "#6366F1"),
    "Onion Violet": ("#A855F7", "#EC4899"),
    "Warm Amber": ("#F59E0B", "#EF4444"),
    "Engine Magenta": ("#EC4899", "#8B5CF6"),
    "Game Jam Crimson": ("#F43F5E", "#FB923C"),
    "Radar Green": ("#22C55E", "#14B8A6"),
    "Tactical Steel": ("#60A5FA", "#94A3B8"),
    "Command Indigo": ("#6366F1", "#FBBF24"),
}


def create_default_presentation() -> PresentationConfig:
    """Create the pre-populated 2026 Rewind deck from projects.txt."""
    slides = [
        Slide(
            id="00_intro",
            kind="hero",
            number_label="2026",
            category="YEAR IN REVIEW",
            icon="🎄",
            title="2026 CODE REWIND",
            subtitle="9 Projects. 1 Wild Year of Games, Emulators, Encryption & Apps.",
            description=(
                "From paid client tools and custom 16-bit CPUs to dark-web style networking, "
                "published desktop apps, custom game engines, and 3D shooters built from scratch."
            ),
            family_hook="Welcome to my 2026 programming rewind — grab a cookie and ask questions anytime!",
            accent="#FF4B6E",
            accent_secondary="#FBBF24",
            tags=["9 Projects", "Python", "Games & Engines", "Systems", "Open Source"],
            talking_points=[
                "Welcome everyone! My talent is programming, so I put together a highlight reel of the coolest things I built in 2026.",
                "Some of these are games, some are real-world apps people actually use, and a couple are deep technical challenges I did just to see if I could.",
                "Feel free to jump in with questions as we go — and at the end we can jump back to any project you want to see closer!",
            ],
        ),
        Slide(
            id="00_year_in_numbers",
            kind="stats",
            number_label="STATS",
            category="2026 WRAPPED",
            icon="📊",
            title="2026 BY THE NUMBERS",
            subtitle="A snapshot of a whole year spent turning ideas into working software.",
            description=(
                "Spanning commercial automation, low-level hardware emulation, privacy networking, "
                "open-source publishing, game modding, and custom game engine architecture."
            ),
            accent="#38BDF8",
            accent_secondary="#A855F7",
            stats=[
                StatItem("9", "Major Projects Built"),
                StatItem("2,000,000", "CPU Ops / Second in Python"),
                StatItem("500+", "Total App Downloads (Est.)"),
                StatItem("11th / 25", "PyWeek 42 Game Jam Finish"),
            ],
            tags=[
                "Commercial Tooling",
                "Low-Level Systems",
                "Privacy & Crypto",
                "Desktop Apps",
                "Game Engines",
                "3D Graphics",
                "Game Modding",
                "RTS AI",
            ],
            talking_points=[
                "Here is the quick bird's-eye view before we dive into demos and screenshots.",
                "Highlight the variety: paid client work, a published Microsoft Store app, a custom game engine, and low-level computer science experiments.",
            ],
        ),
        Slide(
            id="01_foreclosure_data_tool",
            kind="project",
            number_label="01",
            category="PAID CLIENT SOFTWARE",
            icon="🏢",
            title="Foreclosure-Data Tool",
            subtitle="Automated daily web scraper & filterable business dashboard",
            description=(
                "A Selenium-powered web scraper that gathers foreclosure listings from multiple "
                "websites every single day, then cleans and presents them in an interactive Streamlit "
                "web app for instant filtering and export. Built as a paid tool for a local company."
            ),
            family_hook=(
                "Instead of someone spending hours clicking through websites every morning, "
                "this program gathers everything automatically and hands them a clean spreadsheet."
            ),
            accent="#10B981",
            accent_secondary="#38BDF8",
            stats=[
                StatItem("Daily", "Automated Collection"),
                StatItem("Multi-Site", "Unified Data Feed"),
                StatItem("Paid", "Local Client Product"),
            ],
            tags=["Python", "Selenium", "Streamlit", "Data Automation"],
            talking_points=[
                "Kick off with a real-world business project — someone actually paid me to build this!",
                "Explain how Selenium drives a real browser automatically to collect data from multiple sites.",
                "Fun fact: the presentation you're watching right now is built with Streamlit too!",
            ],
        ),
        Slide(
            id="02_cpu_emulator",
            kind="project",
            number_label="02",
            category="LOW-LEVEL SYSTEMS",
            icon="🖥️",
            title="CPU EMULATOR",
            subtitle="A 16-bit virtual processor with a 32×32 display & custom assembler",
            description=(
                "A 16-bit CPU emulator written in Python featuring a built-in 32×32 pixel screen. "
                "It executes up to 2,000,000 operations per second and can be programmed either "
                "directly in raw hexadecimal or in a custom assembly language compiled down to hex."
            ),
            family_hook=(
                "I built a tiny working computer inside software — complete with its own "
                "screen and its own low-level programming language."
            ),
            accent="#06B6D4",
            accent_secondary="#6366F1",
            stats=[
                StatItem("2,000,000", "Operations / Second"),
                StatItem("16-Bit", "Custom Architecture"),
                StatItem("32 × 32", "Pixel Screen"),
            ],
            tags=["Python", "16-Bit CPU", "Assembly Compiler", "Hexadecimal"],
            talking_points=[
                "Explain what a CPU actually does: millions of tiny math and memory steps per second.",
                "Show how human-readable assembly code compiles down into raw hexadecimal numbers.",
                "Getting 2 million operations per second out of Python took serious optimization.",
            ],
        ),
        Slide(
            id="03_localtor",
            kind="project",
            number_label="03",
            category="PRIVACY & NETWORKING",
            icon="🧅",
            title="LocalTor",
            subtitle="Onion-routed encrypted messaging on your local network",
            description=(
                "A messaging tool that lets devices on a local network exchange encrypted messages "
                "using the Tor Protocol — wrapping each message in multiple layers of encryption "
                "and bouncing it through intermediate nodes so traffic is untraceable."
            ),
            family_hook=(
                "Like sealing a secret note inside three locked envelopes and passing it through "
                "three friends — each friend only knows who to hand it to next, never the full path."
            ),
            accent="#A855F7",
            accent_secondary="#EC4899",
            stats=[
                StatItem("Layered", "Onion Encryption"),
                StatItem("Multi-Hop", "Node Relay Routing"),
                StatItem("Untraceable", "Same Core Idea as Tor"),
            ],
            tags=["Python", "Tor Protocol", "Cryptography", "LAN Networking"],
            talking_points=[
                "Explain 'onion routing' using the nested-envelopes analogy — families love this one.",
                "Mention it implements the same core privacy protocol that powers the Tor network / dark web, built locally to learn how it really works.",
            ],
        ),
        Slide(
            id="04_conlang_dictionary",
            kind="project",
            number_label="04",
            category="OPEN-SOURCE DESKTOP APP",
            icon="📖",
            title="Conlang Dictionary",
            subtitle="Complete desktop suite for inventing & documenting fictional languages",
            description=(
                "A comprehensive open-source desktop application built with PySide6 offering a full "
                "suite of tools for creating, organizing, and documenting constructed languages. "
                "Published on both the Microsoft Store and GitHub."
            ),
            family_hook=(
                "Think J.R.R. Tolkien inventing Elvish — this is a full studio app for language "
                "creators, and hundreds of real people around the world downloaded it!"
            ),
            accent="#F59E0B",
            accent_secondary="#EF4444",
            stats=[
                StatItem("453", "Microsoft Store Downloads"),
                StatItem("9 ★", "GitHub Stars (~50+ DLs)"),
                StatItem("Open Source", "PySide6 Desktop App"),
            ],
            tags=["Python", "PySide6", "Microsoft Store", "Open Source"],
            talking_points=[
                "Explain what a 'conlang' (constructed language) is — like Klingon, Elvish, or Dothraki.",
                "Highlight the milestone of shipping a real desktop app to the Microsoft Store and getting 453+ downloads from strangers online.",
            ],
        ),
        Slide(
            id="05_pyxgame",
            kind="project",
            number_label="05",
            category="GAME ENGINE & FRAMEWORK",
            icon="⚙️",
            title="PyxGame",
            subtitle="Custom Python game framework with a Cython-accelerated physics engine",
            description=(
                "My own game development framework combining a clean Pyxel-inspired wrapper around "
                "Pygame-CE, a Cython-optimized physics engine for C-like speed, and project "
                "scaffolding and management tools to launch new games fast."
            ),
            family_hook=(
                "Instead of just building games, I built my own game-making toolkit from scratch — "
                "and then used it to power two of my biggest games this year."
            ),
            accent="#EC4899",
            accent_secondary="#8B5CF6",
            stats=[
                StatItem("Cython", "High-Speed Physics"),
                StatItem("Pygame-CE", "Pyxel-Style Wrapper"),
                StatItem("v1 → v2", "Powers 2 Full Games"),
            ],
            tags=["Python", "Pygame-CE", "Cython", "Physics Engine", "CLI Tools"],
            talking_points=[
                "Bridge into the gaming chapter of the presentation!",
                "Explain Cython simply: it turns Python physics math into compiled C code so the game runs buttery smooth.",
                "Point out that PyxGame 1.0 powered Dead Seconds and PyxGame 2.0 powered Strategic Air Command.",
            ],
        ),
        Slide(
            id="06_dead_seconds",
            kind="project",
            number_label="06",
            category="PYWEEK 42 GAME JAM",
            icon="🎯",
            title="Dead Seconds",
            subtitle="A 3D shooter built in 7 days with a custom from-scratch 3D renderer",
            description=(
                "A fast-paced 3D shooter created for the PyWeek 42 Game Jam using PyxGame 1.0 and "
                "a completely custom 3D renderer written from scratch. Placed 11th out of 25 final "
                "submissions with a strong 3.6 / 5 overall score."
            ),
            family_hook=(
                "I had just one week to make a 3D game — and I didn't use Unity or Unreal; "
                "I wrote the 3D graphics engine myself!"
            ),
            accent="#F43F5E",
            accent_secondary="#FB923C",
            stats=[
                StatItem("11th / 25", "PyWeek 42 Ranking"),
                StatItem("3.6 / 5", "Community Jam Score"),
                StatItem("From Scratch", "Custom 3D Renderer"),
            ],
            tags=["PyxGame 1.0", "Custom 3D Renderer", "PyWeek 42", "Game Jam"],
            talking_points=[
                "Explain what a Game Jam is: a timed competition where you build a full playable game from scratch in a week.",
                "Highlight writing a custom 3D renderer — turning 3D math coordinates into pixels on screen by hand.",
                "Play gameplay footage and talk about what went into scoring 11th out of 25.",
            ],
        ),
        Slide(
            id="07_nuclear_option_vws_mod",
            kind="project",
            number_label="07",
            category="GAME MODDING & AUDIO",
            icon="✈️",
            title="Nuclear Option VWS Mod",
            subtitle="Real-time cockpit Voice Warning System for combat flight sim",
            description=(
                "A Voice Warning System (VWS) mod for the flight combat game Nuclear Option. "
                "It monitors the battlefield in real time and delivers spoken cockpit callouts for "
                "enemy aircraft positions, nearby threats, incoming missiles, and evasion tactics."
            ),
            family_hook=(
                "Like having an automated co-pilot in a fighter jet telling you where enemy planes "
                "and missiles are coming from — and how to dodge them."
            ),
            accent="#22C55E",
            accent_secondary="#14B8A6",
            stats=[
                StatItem("Real-Time", "Threat Awareness"),
                StatItem("Voice", "Cockpit Callouts"),
                StatItem("Tactical", "Evasion Guidance"),
            ],
            tags=["Game Modding", "Audio Callouts", "Nuclear Option", "Flight Sim"],
            talking_points=[
                "Great spot to play an audio clip or video with sound so the family can hear the cockpit voice warnings!",
                "Explain how modding means hooking into an existing commercial game to add brand-new features.",
            ],
        ),
        Slide(
            id="08_ns_guns",
            kind="project",
            number_label="08",
            category="DESKTOP DESIGN TOOL",
            icon="🔧",
            title="NS Guns",
            subtitle="Component-level sci-fi engineering workbench for geopolitical RP",
            description=(
                "A desktop design utility built with Tkinter for engineering fictional near-future "
                "firearms down to individual components. Created specifically for the Mitteleuropa "
                "NationStates geopolitical roleplay community."
            ),
            family_hook=(
                "A custom digital workshop built for an online world-building community so players "
                "can design consistent sci-fi tech piece by piece."
            ),
            accent="#60A5FA",
            accent_secondary="#94A3B8",
            stats=[
                StatItem("Modular", "Component-Level Design"),
                StatItem("Tkinter", "Native Desktop GUI"),
                StatItem("Community", "Mitteleuropa RP"),
            ],
            tags=["Python", "Tkinter", "Worldbuilding", "NationStates"],
            talking_points=[
                "Briefly explain NationStates: a collaborative geopolitical worldbuilding & roleplay community.",
                "Show how building specialized tools for a niche community makes the whole group's game way cooler.",
            ],
        ),
        Slide(
            id="09_strategic_air_command",
            kind="project",
            number_label="09",
            category="2D REAL-TIME STRATEGY",
            icon="🗺️",
            title="Strategic Air Command",
            subtitle="Air, land & sea RTS with autonomous AI units and a full map editor",
            description=(
                "A 2D Real-Time Strategy game inspired by Nuclear Option and powered by PyxGame 2.0. "
                "Command high-level strategy while AI-controlled air, ground, and naval units battle "
                "for control of the map — complete with a full built-in map editor."
            ),
            family_hook=(
                "Think digital Risk meets fighter jets and warships — you act as the general setting "
                "strategy while smart AI squads fight it out across maps you can design yourself."
            ),
            accent="#6366F1",
            accent_secondary="#FBBF24",
            stats=[
                StatItem("3 Domains", "Air • Ground • Naval"),
                StatItem("AI Units", "Autonomous Combat"),
                StatItem("Map Editor", "Full Built-In Suite"),
            ],
            tags=["PyxGame 2.0", "2D RTS", "Game AI", "Map Editor"],
            talking_points=[
                "Awesome grand-finale project because it brings everything together: PyxGame 2.0, Nuclear Option inspiration, AI systems, and editor tooling!",
                "Demo the battlefield chaos and/or show how fast you can paint a custom scenario in the map editor.",
            ],
        ),
        Slide(
            id="10_finale",
            kind="finale",
            number_label="Q&A",
            category="2026 WRAPPED • LIVE Q&A",
            icon="🚀",
            title="THAT'S A WRAP ON 2026!",
            subtitle="Questions? Pick any project below and we'll jump straight back to it.",
            description=(
                "Thanks for watching my 2026 programming rewind! Click any project card below "
                "to revisit demos, screenshots, or dive deeper into how it works."
            ),
            family_hook="Merry Christmas! Ask me anything — from how code works to what I'm building next in 2027.",
            accent="#FF4B6E",
            accent_secondary="#38BDF8",
            tags=["Ask Me Anything", "Live Demos", "Merry Christmas 2026"],
            talking_points=[
                "Thank everyone and open the floor to questions!",
                "Use the interactive project wall below to jump straight back to any slide someone asks about.",
            ],
        ),
    ]
    return PresentationConfig(slides=slides)
