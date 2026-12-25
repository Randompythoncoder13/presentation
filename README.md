# 🎄 2026 Code Rewind — Interactive Presentation Framework

A **Year-in-Review / Rewind** presentation framework built in **Streamlit**, pre-loaded with all 9 projects from `projects.txt`, designed for live presenting and Q&A at your Christmas family talent show.

## Quick Start

Run either:
- **In PyCharm:** hit Run on `main.py`
- **In Terminal:**
  ```powershell
  .venv\Scripts\python.exe -m streamlit run app.py
  ```

## Two Ways to Add Videos, Screenshots & Audio

1. **In-Browser Drag & Drop (Studio Mode):**
   - Press **`E`** (or click **⚙️ Studio**) to open **Presentation Studio**.
   - Select any slide on the left and drag & drop `.mp4`, `.mov`, `.webm`, `.png`, `.jpg`, `.gif`, `.webp`, `.mp3`, or `.wav` files directly into the upload box (supports files up to **1 GB**).
   - Add captions, reorder clips, toggle `Autoplay` / `Loop` / `Muted`, or switch between **Cinema Stage** and **Gallery Grid** layouts.

2. **Windows Explorer Drag & Drop (`media/` Folders):**
   - Drop files straight into any slide's folder inside `media/` (for example `media/06_dead_seconds/` or `media/07_nuclear_option_vws_mod/`).
   - The app automatically detects new files on startup — or click **🔄 Sync media/ Folders** in Studio.

## Live Presentation Controls

The app opens directly in **Presenter Mode** (showing only **← Previous** and **Next →** at the top), ready for the big screen or Streamlit Cloud. Press **`E`** or open the top-left sidebar (`>`) anytime to switch to **Studio Mode** (or visit `?mode=studio`).

| Shortcut / Control | Action |
|---|---|
| **`→`** (Right Arrow) | Next slide |
| **`←`** (Left Arrow) | Previous slide |
| **`N`** | Toggle private presenter talking points |
| **`E`** | Return to Studio Mode for the current slide |
| **`F11`** (browser) | Fullscreen cinema mode for the TV / projector |
| **Top-left sidebar (`>`)** | Collapsed Presenter Controls (Back to Studio, Talking Points, Quick Slide Jump) |
| **Finale Project Wall** | Clickable 3×3 grid of all 9 projects for live audience Q&A |

## File Layout

- `app.py` — Streamlit application entry point
- `main.py` — One-click PyCharm runner
- `data/presentation.json` — Editable deck configuration (auto-saved by Studio)
- `media/<slide_id>/` — Per-slide media folders (videos, screenshots, GIFs, audio)
- `rewind/` — Modular framework code (`models.py`, `storage.py`, `theme.py`, `presenter.py`, `studio.py`)
