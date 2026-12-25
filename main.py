"""Entry point for 2026 Code Rewind.

- Run from PyCharm (`python main.py`): launches Streamlit automatically.
- Run via `streamlit run main.py` (including Streamlit Cloud): renders the app directly.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def _running_in_streamlit() -> bool:
    try:
        from streamlit.runtime import exists
        from streamlit.runtime.scriptrunner import get_script_run_ctx

        return bool(exists() or get_script_run_ctx() is not None)
    except Exception:
        return False


def main() -> None:
    if _running_in_streamlit():
        import app

        app.main()
        return

    app_path = Path(__file__).resolve().parent / "app.py"
    cmd = [sys.executable, "-m", "streamlit", "run", str(app_path)]
    raise SystemExit(subprocess.call(cmd))


if __name__ == "__main__":
    main()
