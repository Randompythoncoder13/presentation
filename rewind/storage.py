from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Iterable

from rewind.models import MediaItem, PresentationConfig, Slide, create_default_presentation

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_FILE = DATA_DIR / "presentation.json"
MEDIA_ROOT = BASE_DIR / "media"

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"}
VIDEO_EXTS = {".mp4", ".mov", ".webm", ".m4v", ".ogv"}
AUDIO_EXTS = {".mp3", ".wav", ".ogg", ".m4a", ".flac"}
SUPPORTED_EXTS = IMAGE_EXTS | VIDEO_EXTS | AUDIO_EXTS


def classify_media_kind(path: Path) -> str | None:
    ext = path.suffix.lower()
    if ext in VIDEO_EXTS:
        return "video"
    if ext in IMAGE_EXTS:
        return "image"
    if ext in AUDIO_EXTS:
        return "audio"
    return None


def _natural_sort_key(text: str) -> list[int | str]:
    parts = re.split(r"(\d+)", text.lower())
    return [int(p) if p.isdigit() else p for p in parts]


def slugify_slide_id(title: str, existing_ids: Iterable[str]) -> str:
    existing = set(existing_ids)
    clean = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_") or "custom_slide"
    prefix = f"{len(existing):02d}_{clean}"
    candidate = prefix
    counter = 2
    while candidate in existing:
        candidate = f"{prefix}_{counter}"
        counter += 1
    return candidate


def sanitize_filename(name: str) -> str:
    path = Path(name)
    stem = re.sub(r"[^A-Za-z0-9._-]+", "_", path.stem).strip("._-") or "media"
    ext = path.suffix.lower()
    return f"{stem}{ext}"


def slide_media_dir(slide_id: str) -> Path:
    return MEDIA_ROOT / slide_id


def ensure_media_dirs(config: PresentationConfig) -> None:
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
        for slide in config.slides:
            slide_media_dir(slide.id).mkdir(parents=True, exist_ok=True)
    except OSError:
        pass


def sync_slide_media(slide: Slide, create_dirs: bool = False) -> bool:
    """Sync slide.media with files present on disk in media/<slide.id>/."""
    folder = slide_media_dir(slide.id)
    if create_dirs:
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass

    if not folder.exists():
        if slide.media:
            slide.media = []
            return True
        return False

    disk_files = {
        p.name: classify_media_kind(p)
        for p in folder.iterdir()
        if p.is_file() and classify_media_kind(p) is not None
    }

    changed = False
    kept_items: list[MediaItem] = []
    seen_names: set[str] = set()

    for item in slide.media:
        if item.filename in disk_files:
            expected_kind = disk_files[item.filename]
            if expected_kind and item.kind != expected_kind:
                item.kind = expected_kind
                changed = True
            kept_items.append(item)
            seen_names.add(item.filename)
        else:
            changed = True

    new_names = sorted(
        (name for name in disk_files if name not in seen_names),
        key=_natural_sort_key,
    )
    for name in new_names:
        kind = disk_files[name]
        if kind:
            pretty_caption = Path(name).stem.replace("_", " ").replace("-", " ").strip().title()
            kept_items.append(MediaItem(filename=name, kind=kind, caption=pretty_caption))
            changed = True

    slide.media = kept_items
    return changed


def sync_all_media(config: PresentationConfig, create_dirs: bool = False) -> bool:
    if create_dirs:
        ensure_media_dirs(config)
    changed = False
    for slide in config.slides:
        if sync_slide_media(slide, create_dirs=create_dirs):
            changed = True
    return changed


def load_presentation() -> PresentationConfig:
    if DATA_FILE.exists():
        try:
            raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            config = PresentationConfig.from_dict(raw)
        except (json.JSONDecodeError, OSError):
            config = create_default_presentation()
            save_presentation(config)
    else:
        config = create_default_presentation()
        save_presentation(config)

    if sync_all_media(config, create_dirs=False):
        save_presentation(config)
    return config


def save_presentation(config: PresentationConfig) -> None:
    ensure_media_dirs(config)
    try:
        DATA_FILE.write_text(
            json.dumps(config.to_dict(), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    except OSError:
        pass


def reset_presentation_to_default() -> PresentationConfig:
    config = create_default_presentation()
    sync_all_media(config)
    save_presentation(config)
    return config


def save_uploaded_files(slide: Slide, uploaded_files: list) -> list[str]:
    """Save Streamlit UploadedFile objects into media/<slide.id>/ and register them."""
    folder = slide_media_dir(slide.id)
    folder.mkdir(parents=True, exist_ok=True)
    added: list[str] = []
    existing_names = {m.filename for m in slide.media}

    for up in uploaded_files:
        safe_name = sanitize_filename(up.name)
        kind = classify_media_kind(Path(safe_name))
        if kind is None:
            continue

        target = folder / safe_name
        data = up.getvalue()
        if target.exists() and target.read_bytes() != data:
            stem = target.stem
            suffix = target.suffix
            idx = 2
            while (folder / f"{stem}_{idx}{suffix}").exists():
                idx += 1
            safe_name = f"{stem}_{idx}{suffix}"
            target = folder / safe_name

        target.write_bytes(data)

        if safe_name not in existing_names:
            pretty_caption = Path(safe_name).stem.replace("_", " ").replace("-", " ").strip().title()
            slide.media.append(MediaItem(filename=safe_name, kind=kind, caption=pretty_caption))
            existing_names.add(safe_name)
            added.append(safe_name)

    return added


def delete_media_item(slide: Slide, filename: str) -> None:
    target = slide_media_dir(slide.id) / filename
    if target.exists():
        try:
            target.unlink()
        except OSError:
            pass
    slide.media = [m for m in slide.media if m.filename != filename]


def media_file_path(slide_id: str, filename: str) -> Path:
    return slide_media_dir(slide_id) / filename


def media_summary_counts(slide: Slide) -> dict[str, int]:
    counts = {"video": 0, "image": 0, "audio": 0}
    for m in slide.media:
        if m.kind in counts:
            counts[m.kind] += 1
    return counts
